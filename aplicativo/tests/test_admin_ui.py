"""Administrative navigation icons and responsive layout; disposable fictitious data."""
import sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server,request
ROOT=Path(__file__).resolve().parents[1];ev=Path(sys.argv[1]).resolve();ev.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-admin-ui-') as tmp,server(ROOT,Path(tmp)) as (url,_),sync_playwright() as pw:
    patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício Aparência'});assessment=request(url,'/api/diagnostico/executar',{'paciente_id':patient['id'],'temperatura_c':36.5});request(url,'/api/sentinel',{'avaliacao_id':assessment['id'],'categoria':'documentacao','observacao':'Exemplo fictício para visualização'})
    browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/sentinel')
    nav=page.locator('.app-nav');expect(nav.get_by_text('Gestão e acompanhamento')).to_be_visible()
    items=[('/sentinel','Central de revisão','review'),('/management','Gestão local','management'),('/insight','Atividade de registros','insight')]
    icons=[]
    for _,name,icon in items:
        link=nav.get_by_role('link',name=name);expect(link.locator('svg')).to_have_attribute('data-admin-icon',icon);icons.append(link.locator('svg').inner_html())
    assert len(set(icons))==3
    count=0
    for width in (1366,768,390):
        page.set_viewport_size({'width':width,'height':844})
        for theme in ('light','dark','clinic'):
            for path,name,icon in items:
                page.goto(url+path);page.get_by_label('Tema',exact=True).select_option(theme);expect(page.get_by_role('heading',name=name,exact=True)).to_be_visible();expect(page.locator('.a307-header svg')).to_have_attribute('data-admin-icon',icon);expect(page.locator('.app-nav').get_by_role('link',name=name)).to_have_class(__import__('re').compile('is-active'))
                page.wait_for_timeout(150);actual=page.evaluate('document.documentElement.scrollWidth');assert actual<=width+1,(width,theme,name,actual);count+=1
                if width==1366 and theme=='light':page.screenshot(path=str(ev/f'admin-{icon}.png'),full_page=False)
                if width==390 and theme=='dark':page.screenshot(path=str(ev/f'admin-{icon}-mobile.png'),full_page=False)
    assert not errors,errors;browser.close()
    print(f'3 ícones distintos, grupo administrativo e {count} combinações de tema/largura/tela sem overflow: OK')
