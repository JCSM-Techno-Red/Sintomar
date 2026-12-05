"""Visit guide controls across every main route using fictitious data only."""
import tempfile,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server
ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-tours-') as tmp,server(ROOT,Path(tmp)) as (url,_),sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});page.set_default_timeout(8000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    routes=[('/?tutorial=1','Início do Sintomar'),('/?avaliacao=1&tutorial=1','Seleção do cadastro'),('/pacientes?tutorial=1','Novo cadastro'),('/pacientes/novo?tutorial=1','Campos de identificação'),('/historico?tutorial=1','Filtros de histórico'),('/biblioteca?tutorial=1','Selecionar acervo'),('/estatisticas?tutorial=1','Indicadores existentes'),('/sentinel?tutorial=1','Filtrar marcações'),('/turno?tutorial=1','Gestão de turno'),('/management?tutorial=1','Instalação'),('/insight?tutorial=1','Período')]
    highlighted=0;missing=0
    for route,title in routes:
        page.goto(url+route);panel=page.get_by_role('region',name='Visita guiada da tela');expect(panel.get_by_role('heading',name=title)).to_be_visible()
        while panel.count():
            note=panel.locator('#t305-tour-note');expect(note).not_to_have_text('Localizando controle…')
            if page.locator('.t305-tour-target').count():highlighted+=1
            else:missing+=1;expect(note).to_contain_text('não está visível')
            panel.locator('#t305-tour-next').click()
        assert page.locator('.t305-tour-target').count()==0
    page.set_viewport_size({'width':390,'height':844});page.goto(url+'/sentinel?tutorial=1');expect(page.get_by_role('region',name='Visita guiada da tela')).to_be_visible();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');page.screenshot(path=str(evidence/'visita-mobile.png'),full_page=False)
    assert not errors,errors;browser.close()
    print(f'{len(routes)} rotas; {highlighted} controles realçados, {missing} estados indisponíveis tratados, fechamento e mobile: OK')
