"""Model selector uses the view selector's button style; no saved patient changes."""
import sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server,request
ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-model-buttons-') as tmp,server(ROOT,Path(tmp)) as (url,_),sync_playwright() as pw:
    request(url,'/api/pacientes',{'nome':'Paciente Fictício Modelo'})
    browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/?avaliacao=1')
    page.get_by_role('button',name='Selecionar paciente').click();page.get_by_text('Paciente Fictício Modelo',exact=False).last.click()
    model=page.get_by_role('group',name='Modelo corporal');view=page.get_by_role('group',name='Vista do mapa corporal');body=page.locator('.bmap-svg image')
    masc=model.get_by_role('button',name='Masculino');fem=model.get_by_role('button',name='Feminino');front=view.get_by_role('button',name='Frente');back=view.get_by_role('button',name='Costas')
    expect(masc).to_have_attribute('aria-pressed','true');expect(front).to_have_attribute('aria-pressed','true');expect(body).to_have_attribute('href',__import__('re').compile('masculino-frente'))
    page.get_by_role('button',name='Cabeça',exact=True).click();page.get_by_role('button',name='Salvar região').click();expect(page.get_by_text('1 região(ões)',exact=False)).to_be_visible()
    for gender,side,button_model,button_view in [('feminino','frente',fem,front),('feminino','costas',fem,back),('masculino','costas',masc,back),('masculino','frente',masc,front)]:
        button_model.click();button_view.click();expect(button_model).to_have_attribute('aria-pressed','true');expect(button_view).to_have_attribute('aria-pressed','true');expect(body).to_have_attribute('href',__import__('re').compile(gender+'-'+side));page.wait_for_timeout(200);assert button_model.evaluate('(el)=>getComputedStyle(el).backgroundColor')==button_view.evaluate('(el)=>getComputedStyle(el).backgroundColor')
        expect(page.get_by_text('1 região(ões)',exact=False)).to_be_visible()
    page.locator('.dash-mapa-corporal').screenshot(path=str(evidence/'modelo-corporal-botoes.png'))
    page.get_by_label('Tema',exact=True).select_option('dark');page.set_viewport_size({'width':390,'height':844});fem.focus();page.keyboard.press('Enter');expect(fem).to_have_attribute('aria-pressed','true');expect(body).to_have_attribute('href',__import__('re').compile('feminino-frente'));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');page.locator('.dash-mapa-corporal').screenshot(path=str(evidence/'modelo-corporal-mobile-escuro.png'))
    assert not errors,errors;assert request(url,'/api/diagnostico/historico')==[];browser.close()
    print('Quatro combinações do mapa, estilo idêntico, aria-pressed, teclado/móvel, marcação preservada e sem gravação: OK')
