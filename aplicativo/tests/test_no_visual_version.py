"""The distribution number stays in code/API, not in the visual interface."""
import sys,tempfile,re
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server,request
ROOT=Path(__file__).resolve().parents[1];ev=Path(sys.argv[1]).resolve();ev.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-no-version-') as tmp,server(ROOT,Path(tmp)) as (url,_),sync_playwright() as pw:
    p=request(url,'/api/pacientes',{'nome':'Paciente Fictício Interface'});a=request(url,'/api/diagnostico/executar',{'paciente_id':p['id'],'temperatura_c':36.5})
    status=request(url,'/api/management/status');assert status['versao']=='30.0.8' and status['revisao_banco']=='250000000002'
    browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    pattern=re.compile(r'\b(?:V(?:23|30)(?:\.\d+)*|30\.0\.8|Motor 19|250000000002)\b',re.I)
    routes=['/','/?avaliacao=1','/pacientes','/pacientes/'+p['id'],'/historico','/historico/'+a['id'],'/biblioteca','/estatisticas','/turno','/sentinel','/management','/insight','/guia.html','/tutorial.html']
    for route in routes:
        page.goto(url+route);expect(page.locator('h1')).to_be_visible();page.wait_for_timeout(100);assert not pattern.search(page.locator('body').inner_text()),route
    page.goto(url+'/management');expect(page.get_by_text('Modo de funcionamento',exact=True)).to_be_visible();page.get_by_role('button',name='Ajuda e sobre').click();expect(page.get_by_role('heading',name='Sintomar · Sobre o sistema')).to_be_visible();assert not pattern.search(page.locator('dialog[open]').inner_text());page.keyboard.press('Escape');page.screenshot(path=str(ev/'gestao-sem-versao.png'),full_page=False)
    page.goto(url+'/tutorial.html');expect(page.locator('.t305-brand')).to_have_text('SintomarAcademia');assert not errors,errors;browser.close()
    print('14 telas e Ajuda sem número de release ou revisão visual; API preserva identificação técnica: OK')
