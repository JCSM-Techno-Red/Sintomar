"""Cursor pagination of administrative review history using disposable data."""
import sys,tempfile,json
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
def set_state(url,path,state):
    with urlopen(Request(url+path,data=json.dumps({'estado':state}).encode(),headers={'Content-Type':'application/json'},method='PATCH'),timeout=10) as r:return json.load(r)

with tempfile.TemporaryDirectory(prefix='sintomar-review-pages-') as tmp,server(ROOT,Path(tmp)) as (url,_):
    p=request(url,'/api/pacientes',{'nome':'Paciente Fictício Paginação','data_nascimento':'01/01/2000'})
    a=request(url,'/api/diagnostico/executar',{'paciente_id':p['id'],'temperatura_c':36.5})
    marker=request(url,'/api/sentinel',{'avaliacao_id':a['id'],'categoria':'outro'});path='/api/sentinel/'+marker['id'];history=path+'/eventos'
    for _ in range(14):
        for state in ('revisado','resolvido','pendente'):set_state(url,path,state)
    all_events=request(url,history);assert len(all_events)==43
    first=request(url,history+'?limite=20');second=request(url,history+'?limite=20&antes_de='+str(first[-1]['id']));third=request(url,history+'?limite=20&antes_de='+str(second[-1]['id']))
    assert len(first)==len(second)==20 and len(third)==3 and first+second+third==all_events
    for q in ('limite=0','limite=101','antes_de=0'):
        try:request(url,history+'?'+q);raise AssertionError('invalid page accepted')
        except HTTPError as e:assert e.code==422
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});page.set_default_timeout(8000)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/sentinel');page.get_by_role('button',name='Ver histórico').click();panel=page.locator('.s25-history')
        expect(panel.locator('li')).to_have_count(20);page.get_by_role('button',name='Eventos anteriores').click();expect(panel.get_by_text('Página 2')).to_be_visible();expect(panel.locator('li')).to_have_count(20)
        page.get_by_role('button',name='Eventos anteriores').click();expect(panel.locator('li')).to_have_count(3);expect(panel.get_by_role('button',name='Eventos anteriores')).to_be_disabled();expect(panel.get_by_text('Criação',exact=False)).to_be_visible()
        page.screenshot(path=str(evidence/'historico-pagina-3.png'),full_page=True);page.get_by_role('button',name='Eventos mais recentes').click();expect(panel.locator('li')).to_have_count(20)
        assert not errors,errors;browser.close()
    print('43 eventos, 3 páginas sem duplicação, limites validados e navegação Edge: OK')
