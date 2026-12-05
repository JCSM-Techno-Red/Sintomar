"""Layout and basic keyboard acceptance for the five patient tabs."""
import sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1]
evidence=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
if evidence:evidence.mkdir(parents=True,exist_ok=True)

with tempfile.TemporaryDirectory(prefix='sintomar-v23-matrix-') as folder,server(ROOT,Path(folder)) as (url,_),sync_playwright() as pw:
    patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício Aceite V23','data_nascimento':'01/01/2000'});pid=patient['id']
    request(url,'/api/diagnostico/executar',{'paciente_id':pid,'temperatura_c':36.5,'peso_kg':70,'altura_cm':175,'contexto_clinico':{'observacoes':'Informação fictícia de teste.'}})
    browser=pw.chromium.launch(channel='msedge',headless=True)
    page=browser.new_page(locale='pt-BR',timezone_id='America/Sao_Paulo');page.set_default_timeout(8000)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/pacientes/'+pid);tabs=page.get_by_role('tablist',name='Seções da ficha do paciente')
    expect(tabs.get_by_role('tab')).to_have_count(5)
    def contrast(locator):
        return locator.evaluate('''el=>{const rgb=x=>x.match(/[\\d.]+/g).slice(0,3).map(Number);const lum=x=>rgb(x).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);const s=getComputedStyle(el),a=lum(s.color),b=lum(s.backgroundColor);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)}''')
    names=['Atendimentos','Medidas','Contexto clínico','Cadastro','Exportação'];minimum=100
    for w,h in [(1920,1080),(1366,768),(1093,614),(390,844)]:
        page.set_viewport_size({'width':w,'height':h})
        for theme in ['light','dark','clinic']:
            page.locator('#theme-toggle').select_option(theme);expect(page.locator('html')).to_have_attribute('data-theme',theme)
            for name in names:
                tab=tabs.get_by_role('tab',name=name);tab.click();expect(tab).to_have_attribute('aria-selected','true');expect(page.get_by_role('tabpanel')).to_have_count(1)
                page.wait_for_timeout(100)
                assert page.evaluate('document.documentElement.scrollWidth')<=w+1,(w,theme,name)
                result=contrast(tab);minimum=min(minimum,result);assert result>=4.5,(theme,name,result)
                if evidence and w==1366 and name=='Atendimentos':page.screenshot(path=str(evidence/('abas-'+theme+'.png')))
            first=tabs.get_by_role('tab',name='Atendimentos');first.focus();page.keyboard.press('End');expect(tabs.get_by_role('tab',name='Exportação')).to_have_attribute('aria-selected','true')
            page.keyboard.press('Home');expect(first).to_have_attribute('aria-selected','true');assert page.locator(':focus').evaluate('el=>getComputedStyle(el).outlineStyle')!='none'
    assert not errors,errors
    print(f'60 combinações de abas, temas e resoluções; 12 verificações de teclado; contraste mínimo {minimum:.2f}:1; sem overflow ou exceções JS.')
    browser.close()
