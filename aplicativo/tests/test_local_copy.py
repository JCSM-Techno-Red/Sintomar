"""CLI backup/restore never touches an installed instance; synthetic fixtures only."""
import sys,tempfile,subprocess,shutil
from pathlib import Path
from cryptography.fernet import Fernet
from test_release import server,request,sha

ROOT=Path(__file__).resolve().parents[1]
def run(acao,source,dest,key=None,ok=True):
    args=[sys.executable,'-B',str(ROOT/'copia_local.py'),acao,'--origem',str(source),'--destino',str(dest)]
    if key:args+=['--chave',str(key)]
    r=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=30)
    assert (r.returncode==0)==ok,r.stdout+r.stderr

with tempfile.TemporaryDirectory(prefix='sintomar-copy-') as tmp:
    tmp=Path(tmp);source=tmp/'original';source.mkdir();backup=tmp/'backup';restored=tmp/'recovered'
    with server(ROOT,source) as (url,_):
        p=request(url,'/api/pacientes',{'nome':'Paciente Fictício Backup','data_nascimento':'01/01/2000','observacoes':'Anotação fictícia de recuperação'})
        a=request(url,'/api/diagnostico/executar',{'paciente_id':p['id'],'temperatura_c':36.5})
        m=request(url,'/api/sentinel',{'avaliacao_id':a['id'],'categoria':'documentacao','observacao':'Nota fictícia'})
    hashes=sha(source/'sintomar.db'),sha(source/'chave.key')
    run('backup',source,backup);assert sorted(x.name for x in backup.iterdir())==['manifesto.json','sintomar.db']
    assert hashes==(sha(source/'sintomar.db'),sha(source/'chave.key'))
    backuphash=sha(backup/'sintomar.db');run('backup',source,backup,ok=False);assert sha(backup/'sintomar.db')==backuphash
    run('backup',source,source/'inside',ok=False);assert not (source/'inside').exists()
    wrong=tmp/'wrong.key';wrong.write_bytes(Fernet.generate_key())
    run('recuperar',backup,tmp/'wrong',wrong,ok=False);assert not (tmp/'wrong').exists()
    run('recuperar',backup,tmp/'nokey',ok=False);assert not (tmp/'nokey').exists()
    damaged=tmp/'damaged';shutil.copytree(backup,damaged);(damaged/'sintomar.db').write_bytes(b'ficticio danificado')
    run('recuperar',damaged,tmp/'invalid',source/'chave.key',ok=False);assert not (tmp/'invalid').exists()
    run('recuperar',backup,restored,source/'chave.key');assert sha(backup/'sintomar.db')==backuphash
    with server(ROOT,restored) as (url,_):
        assert request(url,'/api/pacientes/'+p['id'])['observacoes']==p['observacoes']
        assert request(url,'/api/sentinel')['itens'][0]['observacao']==m['observacao']
        assert request(url,'/api/sentinel/'+m['id']+'/eventos')[0]['acao']=='criacao'
        assert request(url,'/api/management/integridade')['resultado']=='ok'
    assert hashes==(sha(source/'sintomar.db'),sha(source/'chave.key'))
    print('Cópia manual e recuperação isolada: integridade, manifesto, chave separada, rejeição de destino existente, chave errada, ausência de chave e arquivo danificado; original preservado: OK')
