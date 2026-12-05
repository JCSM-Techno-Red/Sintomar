"""Local navigation and visual preferences; no patient data."""
import sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server

ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-experience-') as tmp,server(ROOT,Path(tmp)) as (url,_),sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});page.set_default_timeout(8000)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/');page.keyboard.press('Tab');expect(page.get_by_role('link',name='Ir ao conteúdo principal')).to_be_focused();page.keyboard.press('Enter');expect(page.locator('main')).to_be_focused();page.get_by_role('button',name='Acessibilidade').click();dialog=page.get_by_role('dialog',name='Acessibilidade e atalhos');expect(dialog).to_be_visible()
    search=dialog.get_by_role('searchbox',name='Buscar área');search.fill('historico');expect(dialog.get_by_role('link',name='Histórico')).to_be_visible();expect(dialog.locator('#x28-links li')).to_have_count(1)
    search.fill('xyz');expect(dialog.get_by_text('0 área(s) encontrada(s).')).to_be_visible();search.fill('Gestão');dialog.get_by_role('link',name='Gestão local').click();expect(page.get_by_role('heading',name='Gestão local')).to_be_visible()
    page.keyboard.press('Control+Alt+h');expect(dialog).to_be_visible();dialog.locator('#x28-size').select_option('extra');dialog.locator('#x28-contrast').check();assert page.locator('html').get_attribute('data-text-size')=='extra';assert page.evaluate('getComputedStyle(document.body).zoom')=='1.2'
    page.keyboard.press('Escape');expect(dialog).not_to_be_visible();expect(page.get_by_role('button',name='Acessibilidade')).to_be_focused();page.reload();assert page.locator('html').get_attribute('data-high-contrast')=='true' and page.locator('html').get_attribute('data-text-size')=='extra'
    page.screenshot(path=str(evidence/'ampliado-contraste.png'),full_page=True)
    page.get_by_label('Tema',exact=True).select_option('dark');page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Acessibilidade').click();expect(dialog).to_be_visible();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');page.screenshot(path=str(evidence/'painel-mobile.png'),full_page=True)
    dialog.get_by_role('button',name='Restaurar preferências').click();assert page.locator('html').get_attribute('data-text-size')=='normal';assert page.locator('html').get_attribute('data-high-contrast')=='false';assert not errors,errors;browser.close()
    print('Acessibilidade: busca estática, atalhos, foco, zoom, contraste, persistência, reset e mobile: OK')
