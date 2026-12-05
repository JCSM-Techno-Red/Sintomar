"""Aggregate audit query does not distribute audit identifiers or details."""
import contextlib,tempfile,sqlite3,sys,json
from datetime import datetime,timedelta,timezone
from pathlib import Path
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-management-audit-') as folder,server(ROOT,Path(folder)) as (url,_):
    def stamp(days):return (datetime.now(timezone.utc)-timedelta(days=days)).replace(tzinfo=None).isoformat(' ')
    with contextlib.closing(sqlite3.connect(Path(folder)/'sintomar.db')) as db:
        for i,(owner,when,success) in enumerate([('sintomar-local',1,1),('sintomar-local',2,0),('sintomar-local',15,0),('sintomar-local',100,1),(None,1,0)]):
            db.execute('INSERT INTO auditoria_acessos (id,usuario_id,paciente_nome,acao,endpoint,metodo_http,sucesso,detalhe,criado_em) VALUES (?,?,?,?,?,?,?,?,?)',(f'ficticio-{i}',owner,'Paciente Fictício Excluído do Resumo','acao ficticia','endpoint-interno','GET',success,'detalhe fictício',stamp(when)))
        db.execute('INSERT INTO registros_backup (id,tipo,nome_arquivo,caminho,sucesso,integridade_verificada,criado_em) VALUES (?,?,?,?,?,?,?)',('ficticio','manual','arquivo-ficticio','caminho-ficticio',0,0,stamp(3)));db.commit()
    for dias,expected in [(7,(2,1)),(30,(3,2)),(90,(3,2))]:
        d=request(url,f'/api/management/auditoria-resumo?dias={dias}');assert (d['operacoes_registradas'],d['operacoes_sem_sucesso'])==expected and d['backups_registrados']==d['backups_sem_sucesso']==1
        assert set(d)=={'dias','inicio','fim','operacoes_registradas','operacoes_sem_sucesso','backups_registrados','backups_sem_sucesso'}
    try:request(url,'/api/management/auditoria-resumo?dias=1000');raise AssertionError('invalid period accepted')
    except HTTPError as e:assert e.code==422
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/management');panel=page.locator('section').filter(has=page.get_by_role('heading',name='Atividade administrativa registrada')).last
        expect(panel.get_by_text('Operações sem sucesso',exact=True)).to_be_visible();page.get_by_label('Período da auditoria').select_option('7')
        expect(panel.locator('dd')).to_have_text(['2','1','1','1']);page.screenshot(path=str(evidence/'resumo-auditoria.png'),full_page=True)
        assert not errors;browser.close()
    print('Auditoria agregada: 7/30/90 dias, isolamento do perfil, falhas registradas, minimização e UI: OK')
