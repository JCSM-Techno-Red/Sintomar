"""Verify RC1 migration, atomic event history and turn links on disposable data."""
import contextlib,json,sqlite3,sys,tempfile,shutil
from pathlib import Path
from urllib.request import Request,urlopen
from playwright.sync_api import sync_playwright,expect
from test_release import server,request,sha

ROOT=Path(__file__).resolve().parents[1]
previous=Path(sys.argv[1]).resolve();evidence=Path(sys.argv[2]).resolve();evidence.mkdir(parents=True,exist_ok=True)

def write(url,path,data,method):
    with urlopen(Request(url+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'},method=method),timeout=10) as response:return json.load(response)

with tempfile.TemporaryDirectory(prefix='sintomar-rc2-') as tmp:
    old=Path(tmp)/'rc1';old.mkdir();new=Path(tmp)/'rc2'
    with server(previous,old) as (url,_):
        patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício RC2','data_nascimento':'01/01/2000'})
        assessment=request(url,'/api/diagnostico/executar',{'paciente_id':patient['id'],'temperatura_c':36.5});aid=assessment['id']
        marker=request(url,'/api/sentinel',{'avaliacao_id':aid,'categoria':'medidas','observacao':'Nota fictícia RC2'});ident=marker['id'];path='/api/sentinel/'+ident
        write(url,path,{'estado':'revisado'},'PATCH');original=request(url,'/api/diagnostico/historico/'+aid)
    hashes=(sha(old/'sintomar.db'),sha(old/'chave.key'));shutil.copytree(old,new)
    with server(ROOT,new) as (url,_):
        events=request(url,path+'/eventos');assert len(events)==1 and events[0]['acao']=='importacao' and events[0]['estado']=='revisado' and events[0]['turno_id'] is None
        turn=request(url,'/api/turno/abrir',{})['id']
        write(url,path,{'estado':'resolvido'},'PATCH');write(url,path,{'estado':'pendente'},'PATCH')
        mark2=request(url,'/api/sentinel',{'avaliacao_id':aid,'categoria':'documentacao'})
        write(url,'/api/turno/registros/'+str(turn)+'/encerrar',{'pendencias':'Nota fictícia de turno'},'PUT')
        write(url,path,{'estado':'revisado'},'PATCH')
        ev=request(url,path+'/eventos');assert [(e['acao'],e['anterior'],e['estado'],e['turno_id']) for e in ev]==[('transicao','pendente','revisado',None),('transicao','resolvido','pendente',turn),('transicao','revisado','resolvido',turn),('importacao',None,'revisado',None)]
        assert request(url,'/api/sentinel/'+mark2['id']+'/eventos')[0]['turno_id']==turn
        listing=request(url,'/api/sentinel?turno_id='+str(turn));assert listing['total']==2
        assert request(url,'/api/sentinel?turno_id=999999')['total']==0
        turns=request(url,'/api/sentinel/turnos');assert turns[0]['id']==turn and 'pendencias' not in turns[0]
        assert request(url,'/api/diagnostico/historico/'+aid)==original
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});page.set_default_timeout(8000)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url+'/sentinel?turno_id='+str(turn));expect(page.get_by_label('Turno com evento')).to_have_value(str(turn))
            card=page.locator('article').filter(has_text='Medições');card.get_by_role('button',name='Ver histórico').click()
            expect(card.get_by_text('Estado importado',exact=False)).to_be_visible();expect(card.get_by_text('Mudança de estado',exact=False)).to_have_count(3)
            page.screenshot(path=str(evidence/'historico-turno.png'),full_page=True)
            page.goto(url+'/turno');expect(page.get_by_role('heading',name='Gestão de turnos')).to_be_visible()
            page.locator('details').filter(has_text='Nota fictícia de turno').locator('summary').click()
            page.get_by_role('link',name='Marcações com evento neste turno').click();expect(page.get_by_label('Turno com evento')).to_have_value(str(turn))
            assert not errors,errors;browser.close()
    assert hashes==(sha(old/'sintomar.db'),sha(old/'chave.key'))
    with contextlib.closing(sqlite3.connect(new/'sintomar.db')) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert db.execute('SELECT count(*) FROM eventos_revisao').fetchone()[0]==5
    print('Migração RC1, histórico sem reconstrução fictícia, eventos com/sem turno, filtros e navegação: OK')
