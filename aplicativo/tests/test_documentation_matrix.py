"""Final UI acceptance for documentary panels; no clinical interpretation."""
import sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1]
evidence=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
if evidence:evidence.mkdir(parents=True,exist_ok=True)

with tempfile.TemporaryDirectory(prefix='sintomar-v24-matrix-') as folder,server(ROOT,Path(folder)) as (url,_),sync_playwright() as pw:
    patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício Aceite V24'});pid=patient['id']
    record=request(url,'/api/diagnostico/executar',{'paciente_id':pid,'sintomas':['dor de cabeça'],'temperatura_c':36.5})
    original=request(url,'/api/diagnostico/historico/'+record['id'])
    browser=pw.chromium.launch(channel='msedge',headless=True)
    page=browser.new_page(locale='pt-BR',timezone_id='America/Sao_Paulo');page.set_default_timeout(8000)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    def open_doc(details,label):
        trigger=details.get_by_text(label,exact=True);trigger.focus();page.keyboard.press('Enter');expect(details).to_have_attribute('open','')
    for w,h in [(1920,1080),(1366,768),(1093,614),(390,844)]:
        page.set_viewport_size({'width':w,'height':h})
        for theme in ['light','dark','clinic']:
            page.goto(url+'/historico/'+record['id']);page.locator('#theme-toggle').select_option(theme)
            provenance=page.locator('.i24-provenance:not(.i24-record)');open_doc(provenance,'Rastreabilidade do registro')
            expect(provenance.get_by_text('Formato do registro',exact=True)).to_be_visible()
            doc=page.locator('.i24-record');open_doc(doc,'Informações documentais registradas');expect(doc.get_by_text('Medidas registradas',exact=True)).to_be_visible()
            assert page.evaluate('document.documentElement.scrollWidth')<=w+1,(w,theme,'registro')
            if evidence and w==1366:doc.scroll_into_view_if_needed();page.screenshot(path=str(evidence/f'registro-{theme}.png'))
            page.goto(url+'/biblioteca');expect(page.locator('html')).to_have_attribute('data-theme',theme)
            lib=page.locator('.i24-library');open_doc(lib,'Documentação e origem dos acervos');expect(lib.get_by_role('heading',name='Biblioteca documental')).to_be_visible()
            assert page.evaluate('document.documentElement.scrollWidth')<=w+1,(w,theme,'biblioteca')
            if evidence and w==1366:lib.scroll_into_view_if_needed();page.screenshot(path=str(evidence/f'biblioteca-{theme}.png'))
    assert not errors,errors
    assert request(url,'/api/diagnostico/historico/'+record['id'])==original
    print('24 combinações de documentação (2 telas, 3 temas, 4 resoluções), 36 aberturas por teclado, sem overflow ou exceções; registro inalterado: OK')
    browser.close()
