"""Compare a synthetic V25 RC1 installation with V25 RC2, never production data.

Usage: python -B tests/test_release.py <path to extracted V25 RC1 aplicativo>
"""
import contextlib, hashlib, json, os, shutil, sqlite3, statistics, subprocess, sys, tempfile, threading, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]

@contextlib.contextmanager
def server(app, data):
    env={**os.environ,'SINTOMAR_INFORMAR_PORTA':'1','SINTOMAR_INSTANCIA':'release-test','BACKUP_SCHEDULER_ENABLED':'false'}
    start=time.perf_counter()
    p=subprocess.Popen([sys.executable,'-B',str(app/'iniciar.py'),'--dados',str(data),'--sem-navegador'],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    logs=[]
    try:
        port=int(p.stdout.readline().strip())
        def drain():
            for line in p.stdout: logs.append(line)
        threading.Thread(target=drain,daemon=True).start()
        url=f'http://127.0.0.1:{port}'
        for _ in range(100):
            if p.poll() is not None: raise RuntimeError('Servidor encerrou: '+''.join(logs[-15:]))
            try:
                with urlopen(url+'/api/health',timeout=.5): break
            except OSError: time.sleep(.2)
        else: raise RuntimeError('Servidor não iniciou')
        yield url, time.perf_counter()-start
    finally:
        p.stdin.close()
        try:p.wait(timeout=10)
        except subprocess.TimeoutExpired:p.kill();p.wait()

def request(url,path,data=None):
    req=Request(url+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
    with urlopen(req,timeout=10) as r: return json.load(r)

def measure(url,path):
    times=[]
    for _ in range(12):
        start=time.perf_counter(); value=request(url,path); times.append((time.perf_counter()-start)*1000)
    return round(statistics.median(times),1), round(max(times),1), len(value) if isinstance(value,list) else None

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    v21=Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(prefix='sintomar-release-') as tmp:
        tmp=Path(tmp); original=tmp/'v21'; copied=tmp/'v22'; original.mkdir()
        with server(v21,original) as (url,start21):
            for i in range(100):
                p=request(url,'/api/pacientes',{'nome':f'Paciente Sintético {i:03}','data_nascimento':'29/02/2000','telefone':'(11) 91234-5678','cep':'12345-678'})
                if i==0:
                    patient=p
                    diag=request(url,'/api/diagnostico/executar',{'paciente_id':p['id'],'peso_kg':70,'altura_cm':175,'contexto_clinico':{'alergias':'Declaração fictícia RC1','observacoes':'Anotação fictícia RC1'},'glicemia':{'valor':95,'contexto':'Jejum','tipo':'Capilar','horario':'2026-11-30T09:00:00-03:00'}})
            old={path:measure(url,path) for path in ('/api/pacientes','/api/pacientes?'+urlencode({'busca':'Sintético 050'}),'/api/diagnostico/historico','/api/biblioteca')}
        original_hash=sha(original/'sintomar.db'); original_key=sha(original/'chave.key')
        shutil.copytree(original,copied)
        with server(ROOT,copied) as (url,start22):
            with urlopen(url+'/api/health') as response:
                assert response.headers.get('Cache-Control')=='no-store'
            patients=request(url,'/api/pacientes'); assert len(patients)==100
            got=request(url,'/api/pacientes/'+patient['id']); assert got['telefone']==patient['telefone'] and got['nome']==patient['nome']
            got_diag=request(url,'/api/diagnostico/historico/'+diag['id']); assert got_diag['glicemia']==diag['glicemia'] and got_diag['antropometria']==diag['antropometria']
            context=request(url,'/api/diagnostico/continuidade/'+patient['id']+'/contexto')
            assert context['total_com_registro']==1 and context['itens'][0]['avaliacao_id']==diag['id']
            assert {f['campo']:f['texto'] for f in context['itens'][0]['campos']}=={'alergias':'Declaração fictícia RC1','observacoes':'Anotação fictícia RC1'}
            with urlopen(url+'/api/pacientes/'+patient['id']+'/prontuario/pdf?confirmacao=true&incluir_contexto=true') as pdf:
                assert pdf.headers.get('Cache-Control')=='no-store' and pdf.read(4)==b'%PDF'
            new={path:measure(url,path) for path in old}
        assert sha(original/'sintomar.db')==original_hash and sha(original/'chave.key')==original_key
        with contextlib.closing(sqlite3.connect(copied/'sintomar.db')) as db:
            assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            rev=db.execute('SELECT version_num FROM alembic_version').fetchone()[0]
        assert rev=='250000000002'
        snapshots=list((copied/'backups').glob('antes-atualizacao-*.db')); assert len(snapshots)==1
        with contextlib.closing(sqlite3.connect(snapshots[0])) as db:
            assert db.execute('SELECT version_num FROM alembic_version').fetchone()[0]=='250000000001'
            assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        print('Cópia V25 RC1 -> V25 RC2: 100 cadastros, medição, contexto, exportação longitudinal, backup íntegro, original preservado; revisão',rev)
        # Exercise the real migration path in another disposable copy only.
        legacy=tmp/'legacy'; shutil.copytree(original,legacy)
        migration_env={**os.environ,'DATABASE_URL':'sqlite:///'+(legacy/'sintomar.db').as_posix(),
                       'ENCRYPTION_KEY':(legacy/'chave.key').read_text(encoding='ascii').strip(),
                       'BACKUP_DIR':str(legacy/'backups')}
        subprocess.run([sys.executable,'-B','-m','alembic','downgrade','150000000001'],cwd=v21/'backend',env=migration_env,check=True,capture_output=True,timeout=30)
        with server(ROOT,legacy) as (url,_):
            assert len(request(url,'/api/pacientes'))==100
            assert request(url,'/api/diagnostico/historico/'+diag['id'])['glicemia']==diag['glicemia']
        with contextlib.closing(sqlite3.connect(legacy/'sintomar.db')) as db:
            assert db.execute('SELECT version_num FROM alembic_version').fetchone()[0]==rev
        snapshots=list((legacy/'backups').glob('antes-atualizacao-*.db')); assert len(snapshots)==1
        with contextlib.closing(sqlite3.connect(snapshots[0])) as db:
            assert db.execute('SELECT version_num FROM alembic_version').fetchone()[0]=='150000000001'
            assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        print('Migração sintética 150000000001 ->',rev,'com backup automático íntegro: OK')
        from cryptography.fernet import Fernet
        for kind in ('sem-chave','chave-incorreta','chave-invalida'):
            fixture=tmp/kind; fixture.mkdir(); shutil.copy2(copied/'sintomar.db',fixture/'sintomar.db')
            if kind=='chave-incorreta':(fixture/'chave.key').write_bytes(Fernet.generate_key())
            if kind=='chave-invalida':(fixture/'chave.key').write_text('invalida',encoding='ascii')
            before=sha(fixture/'sintomar.db')
            env={**os.environ,'SINTOMAR_INSTANCIA':'key-test','PYTHONIOENCODING':'utf-8'}
            run=subprocess.run([sys.executable,'-B',str(ROOT/'iniciar.py'),'--dados',str(fixture),'--sem-navegador'],env=env,stdin=subprocess.DEVNULL,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=15)
            assert run.returncode!=0 and 'chave.key' in run.stderr,kind
            assert sha(fixture/'sintomar.db')==before
        print('Chave ausente, incorreta ou inválida: abertura interrompida, bancos fictícios intactos; no-store OK')
        print('Inicialização V25 RC1/V25 RC2 (s):',round(start21,2),round(start22,2))
        print('Rotas (mediana ms, máximo ms, registros):')
        for path in old: print(path, 'V25 RC1',old[path], 'V25 RC2',new[path])

if __name__=='__main__':main()
