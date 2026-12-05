"""Upgrade a disposable old-schema fixture in a separate copied directory."""
import sys,tempfile,subprocess,os,sqlite3,contextlib,shutil
from pathlib import Path
from test_release import server,request,sha

ROOT=Path(__file__).resolve().parents[1]
def prepare(source,dest,ok=True):
    p=subprocess.run([sys.executable,'-B',str(ROOT/'preparar_atualizacao.py'),'--origem',str(source),'--destino',str(dest)],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=30)
    assert (p.returncode==0)==ok,p.stdout+p.stderr

with tempfile.TemporaryDirectory(prefix='sintomar-update-') as tmp:
    tmp=Path(tmp);source=tmp/'v28';source.mkdir();dest=tmp/'nova'
    with server(ROOT,source) as (url,_):
        p=request(url,'/api/pacientes',{'nome':'Paciente Fictício Atualização','data_nascimento':'01/01/2000'});a=request(url,'/api/diagnostico/executar',{'paciente_id':p['id'],'temperatura_c':36.5})
    env={**os.environ,'DATABASE_URL':'sqlite:///'+(source/'sintomar.db').as_posix(),'ENCRYPTION_KEY':(source/'chave.key').read_text(encoding='ascii').strip(),'BACKUP_DIR':str(source/'backups')}
    subprocess.run([sys.executable,'-B','-m','alembic','downgrade','200000000001'],cwd=ROOT/'backend',env=env,check=True,capture_output=True,timeout=30)
    hashes=(sha(source/'sintomar.db'),sha(source/'chave.key'));prepare(source,dest);prepare(source,dest,False);prepare(source,source/'interna',False)
    with server(ROOT,dest) as (url,_):
        assert request(url,'/api/pacientes/'+p['id'])['nome']==p['nome'];assert request(url,'/api/diagnostico/historico/'+a['id'])['temperatura_c']==a['temperatura_c']
    with contextlib.closing(sqlite3.connect(dest/'sintomar.db')) as db:assert db.execute('SELECT version_num FROM alembic_version').fetchone()[0]=='250000000002'
    snapshots=list((dest/'backups').glob('antes-atualizacao-*.db'));assert len(snapshots)==1
    with contextlib.closing(sqlite3.connect(snapshots[0])) as db:assert db.execute('SELECT version_num FROM alembic_version').fetchone()[0]=='200000000001' and db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert hashes==(sha(source/'sintomar.db'),sha(source/'chave.key'))
    unknown=tmp/'desconhecida';shutil.copytree(source,unknown)
    with contextlib.closing(sqlite3.connect(unknown/'sintomar.db')) as db:db.execute("UPDATE alembic_version SET version_num='unknown'");db.commit()
    prepare(unknown,tmp/'recusada',False);assert not (tmp/'recusada').exists()
    print('Atualização preparada: migração em cópia, backup de revisão anterior, origem intacta, destino existente/interno e revisão desconhecida recusados: OK')
