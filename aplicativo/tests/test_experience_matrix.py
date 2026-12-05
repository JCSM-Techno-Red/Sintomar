"""Responsive matrix for visual preferences in an empty synthetic instance."""
import tempfile,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server
ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-exp-matrix-') as tmp,server(ROOT,Path(tmp)) as (url,_),sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page();page.set_default_timeout(8000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));over=[]
    page.goto(url+'/management');page.evaluate("localStorage.setItem('sintomar.textSize','extra');localStorage.setItem('sintomar.highContrast','true')")
    count=0
    for width in (1366,768,390):
        page.set_viewport_size({'width':width,'height':844})
        for theme in ('light','dark','clinic'):
            page.evaluate('(theme)=>localStorage.setItem("sintomar.theme",theme)',theme)
            for route in ('/','/pacientes','/historico','/sentinel','/management','/insight','/?avaliacao=1'):
                page.goto(url+route);expect(page.get_by_role('button',name='Acessibilidade')).to_be_visible();page.wait_for_timeout(100)
                actual=page.evaluate('document.documentElement.scrollWidth');count+=1
                if actual>width+1:over.append((width,theme,route,actual))
                if width==390 and theme=='dark' and route in ('/','/insight'):page.screenshot(path=str(evidence/('landing.png' if route=='/' else 'insight.png')),full_page=True)
    print('Combinações verificadas:',count,'Overflow:',over,'Erros:',errors,flush=True)
    assert not over and not errors
    browser.close()
