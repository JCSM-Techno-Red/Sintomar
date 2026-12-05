"""End-to-end browser tests with synthetic data and simulated ViaCEP outage.

Requires Playwright and Edge. Optional argument: directory for screenshot evidence.
"""
import os, sys, tempfile, subprocess, time, threading
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect

root=Path(__file__).resolve().parents[1]
evidence=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
if evidence: evidence.mkdir(parents=True,exist_ok=True)

with tempfile.TemporaryDirectory(prefix='sintomar-ui-') as data:
    env={**os.environ,'SINTOMAR_INFORMAR_PORTA':'1','SINTOMAR_INSTANCIA':'ui-test','BACKUP_SCHEDULER_ENABLED':'false'}
    p=subprocess.Popen([sys.executable,'-B',str(root/'iniciar.py'),'--dados',data,'--sem-navegador'],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    try:
        port=int(p.stdout.readline().strip()); url=f'http://127.0.0.1:{port}'
        threading.Thread(target=lambda: list(p.stdout),daemon=True).start()
        for _ in range(100):
            try:
                with urlopen(url+'/api/health',timeout=.5): break
            except OSError: time.sleep(.2)
        else: raise RuntimeError('Servidor não iniciou')
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',headless=True)
            page=browser.new_page(viewport={'width':1366,'height':768},locale='pt-BR',timezone_id='America/Sao_Paulo',accept_downloads=True)
            errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
            responses=[]; page.on('response',lambda r: responses.append((r.request.method,r.url,r.status)) if '/api/' in r.url else None)
            page.route('https://viacep.com.br/**',lambda route:route.abort())
            def go(path):
                page.goto(url+path); expect(page.locator('h1')).to_be_visible(); page.wait_for_timeout(350)
            def shot(name):
                if evidence:
                    page.wait_for_timeout(250)
                    page.screenshot(path=str(evidence/(name+'.png')),full_page=False)
            def contrast(locator):
                return locator.evaluate('''el=>{const rgb=x=>x.match(/[\\d.]+/g).slice(0,3).map(Number);const lum=x=>rgb(x).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);let s=getComputedStyle(el), bg=s.backgroundColor, node=el;while(bg==='rgba(0, 0, 0, 0)'&&node.parentElement){node=node.parentElement;bg=getComputedStyle(node).backgroundColor}const a=lum(s.color),b=lum(bg);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)}''')
            overflow=[]
            for size in [(1366,768),(1920,1080),(390,844)]:
                page.set_viewport_size({'width':size[0],'height':size[1]})
                for theme in ['light','dark','clinic']:
                    go('/'); page.locator('#theme-toggle').select_option(theme)
                    expect(page.locator('html')).to_have_attribute('data-theme',theme)
                    page.reload(); expect(page.locator('html')).to_have_attribute('data-theme',theme)
                    assert contrast(page.locator('.top nav a.cta'))>=4.5
                    width=page.evaluate('document.documentElement.scrollWidth')
                    if width>size[0]+1: overflow.append((size,theme,width))
                    if size==(1366,768):shot('inicio-'+theme)
            print('Temas e persistência na tela inicial: OK; overflow:',overflow,flush=True)
            page.set_viewport_size({'width':1366,'height':768}); go('/pacientes'); page.locator('#theme-toggle').select_option('light')
            page.get_by_role('link',name='Novo paciente').click(); expect(page.get_by_role('heading',name='Novo paciente')).to_be_visible()
            page.get_by_label('Nome completo').fill('Paciente Fictício UI')
            birth=page.get_by_label('Data de nascimento'); birth.fill('29022000'); expect(birth).to_have_value('29/02/2000')
            expect(page.get_by_text('Idade:',exact=False)).to_be_visible()
            page.get_by_text('Contato & Endereço',exact=True).click()
            print('Contato: ',page.locator('input').evaluate_all('(els)=>els.map(x=>({type:x.type,label:x.labels?.[0]?.innerText}))'),flush=True)
            phone=page.get_by_label('Telefone',exact=True); phone.fill('11987654321'); expect(phone).to_have_value('(11) 98765-4321')
            cep=page.get_by_role('textbox',name='CEP',exact=False); cep.fill('12345678'); expect(cep).to_have_value('12345-678')
            expect(page.get_by_text('Consulta indisponível.',exact=False)).to_be_visible(timeout=10000)
            page.get_by_label('Endereço',exact=True).fill('Rua Fictícia')
            shot('cadastro-contato')
            page.get_by_role('button',name='Salvar paciente').click()
            expect(page.get_by_role('heading',name='Paciente Fictício UI')).to_be_visible(timeout=10000)
            assert any(method=='POST' and '/pacientes' in u and status==201 for method,u,status in responses),responses
            print('Cadastro, máscaras e CEP offline/manual: OK',flush=True)
            go('/?avaliacao=1'); page.get_by_role('button',name='Selecionar paciente').click(); print('SELECT',page.locator('body').inner_text()[:900],flush=True)
            page.get_by_text('Paciente Fictício UI',exact=False).last.click()
            print('MED INPUTS',page.locator('input').evaluate_all('(els)=>els.filter(x=>x.type==="number").map(x=>({type:x.type,label:x.labels?.[0]?.innerText,disabled:x.disabled}))'),flush=True)
            page.get_by_label('Peso (kg)').fill('70'); page.get_by_label('Altura (cm)').fill('175')
            expect(page.locator('output')).to_contain_text('22,86')
            page.get_by_label('Temperatura corporal atual').fill('36.5'); page.get_by_label('Glicemia (mg/dL)').fill('95')
            page.get_by_label('Contexto',exact=True).select_option('Jejum')
            page.get_by_label('Tipo de medição',exact=True).select_option('Capilar')
            page.get_by_role('button',name='Costas').click(); page.get_by_role('button',name='Frente').click()
            shot('avaliacao-claro'); page.locator('#theme-toggle').select_option('dark'); shot('avaliacao-escuro')
            page.wait_for_timeout(250)  # CSS transition completes even without screenshot evidence.
            contrast_map=contrast(page.get_by_role('button',name='Costas',exact=True))
            print('Contraste controle Costas:',round(contrast_map,2),flush=True)
            assert contrast_map>=4.5
            print('EXEC BUTTONS',page.get_by_role('button').all_text_contents()[-20:],flush=True)
            page.get_by_role('button',name='Salvar medidas',exact=True).click()
            page.wait_for_timeout(1100)
            assert any(method=='POST' and '/diagnostico/executar' in u and status==200 for method,u,status in responses),responses
            go('/historico'); expect(page.get_by_text('Paciente Fictício UI',exact=False).first).to_be_visible(); shot('historico-escuro')
            print('Avaliação, IMC e persistência visual no histórico: OK',flush=True)
            go('/biblioteca'); expect(page.get_by_text('29 de 29 condições')).to_be_visible()
            page.get_by_label('Buscar na biblioteca').fill('Tétano'); expect(page.get_by_text('1 de 29 condições')).to_be_visible(); shot('biblioteca-escuro')
            go('/turno'); page.get_by_role('button',name='Gerar resumo').click(); expect(page.get_by_text('Pacientes distintos')).to_be_visible()
            for fmt in ['PDF','CSV']:
                with page.expect_download() as event: page.get_by_role('button',name='Baixar '+fmt).click()
                content=Path(event.value.path()).read_bytes(); assert len(content)>100
                assert b'Paciente Fict' not in content
                if fmt=='PDF': assert content.startswith(b'%PDF')
            print('Biblioteca, relatório, PDF e CSV: OK',flush=True)
            print('Erros JavaScript:',errors,flush=True)
            assert not errors
            assert not overflow
            browser.close()
    finally:
        p.stdin.close()
        try:p.wait(timeout=10)
        except subprocess.TimeoutExpired:p.kill();p.wait()
