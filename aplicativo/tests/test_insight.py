"""Activity dashboard, synthetic data only."""
import sys,tempfile,sqlite3,contextlib
from pathlib import Path
from datetime import datetime,timedelta,timezone
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-insight-') as folder,server(ROOT,Path(folder)) as (url,_):
    empty=request(url,'/api/insight/atividade?dias=7');assert empty['total_avaliacoes']==empty['total_marcacoes_criadas']==0 and len(empty['dias_atividade'])==7
    p=request(url,'/api/pacientes',{'nome':'Paciente Fictício Insight','data_nascimento':'01/01/2000'})
    a=request(url,'/api/diagnostico/executar',{'paciente_id':p['id'],'temperatura_c':36.5});b=request(url,'/api/diagnostico/executar',{'paciente_id':p['id'],'temperatura_c':36.5})
    m=request(url,'/api/sentinel',{'avaliacao_id':a['id'],'categoria':'documentacao'});old=(datetime.now(timezone.utc)-timedelta(days=10)).replace(tzinfo=None).isoformat(' ')
    with contextlib.closing(sqlite3.connect(Path(folder)/'sintomar.db')) as db:
        db.execute('UPDATE diagnosticos SET data_hora=? WHERE id=?',(old,b['id']));db.commit()
    for days,total in ((7,1),(30,2),(90,2)):
        d=request(url,f'/api/insight/atividade?dias={days}');assert d['total_avaliacoes']==total and d['total_marcacoes_criadas']==1 and len(d['dias_atividade'])==days
        assert sum(r['avaliacoes'] for r in d['dias_atividade'])==total and sum(r['marcacoes_criadas'] for r in d['dias_atividade'])==1
        assert all(set(r)=={'data','avaliacoes','marcacoes_criadas'} for r in d['dias_atividade'])
    try:request(url,'/api/insight/atividade?dias=999');raise AssertionError('invalid period')
    except HTTPError as e:assert e.code==422
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/insight');expect(page.get_by_role('heading',name='Atividade de registros')).to_be_visible();page.get_by_label('Período',exact=True).select_option('7');expect(page.locator('.i27-day')).to_have_count(7);expect(page.locator('dd')).to_have_text(['1','1']);page.screenshot(path=str(evidence/'atividade.png'),full_page=True)
        page.get_by_label('Tema',exact=True).select_option('dark');page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.screenshot(path=str(evidence/'atividade-mobile.png'),full_page=True)
        page.set_viewport_size({'width':1366,'height':768});page.get_by_label('Período',exact=True).select_option('90');expect(page.locator('.i27-day')).to_have_count(15);seen=[]
        for i in range(6):
            expect(page.get_by_text(f'Página {i+1} de 6',exact=False)).to_be_visible();seen.extend(page.get_by_role('listitem').locator('strong').all_text_contents())
            if i<5:page.get_by_role('button',name='Dias seguintes').click()
        assert len(seen)==len(set(seen))==90;expect(page.get_by_role('button',name='Dias seguintes')).to_be_disabled()
        page.get_by_role('button',name='Dias anteriores').focus();page.keyboard.press('Enter');expect(page.get_by_text('Página 5 de 6',exact=False)).to_be_visible();page.screenshot(path=str(evidence/'atividade-paginada.png'),full_page=True)
        assert not errors;browser.close()
    print('Painel: períodos, zeros, contagens coerentes, ausência de identificadores, limites, Edge e mobile: OK')
