"""Manual reachable from static navigation, demo only."""
import tempfile,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server
ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-guide-') as tmp,server(ROOT,Path(tmp)) as (url,_),sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/');page.get_by_role('button',name='Acessibilidade').click();page.get_by_role('searchbox',name='Buscar área').fill('guia');page.get_by_role('link',name='Guia da demonstração').click();expect(page.get_by_role('heading',name='Guia da demonstração Sintomar V30')).to_be_visible();expect(page.get_by_text('Somente dados fictícios.',exact=False)).to_be_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');page.screenshot(path=str(evidence/'guia.png'),full_page=True)
    page.get_by_role('link',name='Gestão local').click();expect(page.get_by_role('heading',name='Gestão local')).to_be_visible();assert not errors;browser.close()
    print('Guia fictício: busca, aviso, navegação, mobile e sem erros JS: OK')
