"""Final browser acceptance; synthetic patient and isolated disposable database."""
import sys, tempfile, time
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect
from test_release import server, request

ROOT=Path(__file__).resolve().parents[1]
evidence=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
if evidence:evidence.mkdir(parents=True,exist_ok=True)

with tempfile.TemporaryDirectory(prefix='sintomar-acceptance-') as data, server(ROOT,Path(data)) as (url,_), sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True)
    page=browser.new_page(viewport={'width':1366,'height':768},locale='pt-BR',timezone_id='America/Sao_Paulo',accept_downloads=True)
    page.set_default_timeout(7000)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    def go(path):
        page.goto(url+path); expect(page.locator('h1')).to_be_visible();page.wait_for_timeout(250)
    def shot(name):
        if evidence:page.screenshot(path=str(evidence/(name+'.png')))
    # Deterministic browser responses for public CEP example, nonexistent and offline.
    def cep_response(route):
        if '01001000' in route.request.url:
            route.fulfill(json={'cep':'01001-000','logradouro':'Praça da Sé','bairro':'Sé','localidade':'São Paulo','uf':'SP'})
        elif '99999999' in route.request.url:route.fulfill(json={'erro':True})
        else:route.abort()
    page.route('https://viacep.com.br/**',cep_response)
    go('/pacientes');page.get_by_role('link',name='Novo paciente').click()
    page.get_by_label('Nome completo').fill('Paciente Sintético Aceitação')
    birth=page.get_by_label('Data de nascimento');birth.fill('31022000')
    page.get_by_role('button',name='Salvar paciente').click()
    expect(page.get_by_text('Confira a data de nascimento.',exact=False)).to_be_visible()
    birth.fill('29022000'); expect(birth).to_have_value('29/02/2000')
    page.get_by_text('Contato & Endereço',exact=True).click()
    cep=page.get_by_role('textbox',name='CEP',exact=False); cep.fill('01001000')
    expect(page.get_by_label('Cidade',exact=True)).to_have_value('São Paulo');expect(page.get_by_role('combobox',name='Estado',exact=True)).to_have_value('SP')
    cep.fill('99999999');expect(page.get_by_text('CEP não encontrado.',exact=False)).to_be_visible()
    page.get_by_label('Endereço',exact=True).fill('Endereço fictício manual')
    page.get_by_role('button',name='Salvar paciente').click()
    expect(page.get_by_role('heading',name='Paciente Sintético Aceitação')).to_be_visible()
    patients=request(url,'/api/pacientes');assert len(patients)==1
    patient=patients[0];assert patient['endereco']=='Endereço fictício manual'
    print('Cadastro: data impossível recusada, CEP sucesso/inexistente simulados e persistência manual: OK',flush=True)
    go('/?avaliacao=1');page.get_by_role('button',name='Selecionar paciente').click();page.get_by_text('Paciente Sintético Aceitação',exact=False).last.click()
    page.get_by_placeholder('Buscar sintoma…').fill('dor de cabeça')
    print('SINTOMAS',page.get_by_role('checkbox').all_text_contents()[:15],flush=True)
    page.get_by_role('checkbox',name='Dor de cabeça',exact=True).check()
    page.get_by_text('Sintomas explicitamente negados (0)',exact=True).click()
    denied=page.get_by_label('Adicionar sintoma negado');denied.select_option(label='Náusea')
    page.get_by_text('Registro clínico complementar',exact=True).click()
    page.get_by_label('Intensidade (0–10)',exact=False).fill('3')
    page.get_by_role('button',name='Contexto clínico').click();page.get_by_label('Observações do profissional',exact=True).fill('Registro exclusivamente fictício.')
    page.get_by_role('button',name='Cabeça',exact=True).click()
    print('MAPA INPUTS',page.locator('.bmap-painel').inner_text()[:700],flush=True)
    page.locator('.bmap-escala').get_by_role('button',name='3',exact=True).click()
    page.get_by_role('button',name='Salvar região').click()
    expect(page.get_by_text('1 região(ões)',exact=False)).to_be_visible()
    shot('avaliacao-mapa')
    with page.expect_response(lambda r:'/api/diagnostico/executar' in r.url and r.request.method=='POST') as response:
        page.get_by_role('button',name='Executar diagnóstico').click()
    assert response.value.status==200,response.value.text()
    result=response.value.json(); assert 'dor de cabeça' in result['sintomas_selecionados'];assert 'náusea' in result['sintomas_negados']
    assert result['mapa_corporal'][0]['intensidade']==3 and result['caracterizacao_sintomas'][0]['intensidade']==3
    assert result['contexto_clinico']['observacoes']=='Registro exclusivamente fictício.'
    assert result['resultados'] and result['uso_sintomas'] is not None
    print('Avaliação: sintomas, negado, contexto e região persistidos; resultados não interpretados: OK',flush=True)
    go('/historico/'+result['id']);expect(page.get_by_text('Registro exclusivamente fictício.',exact=True)).to_be_visible();shot('historico-detalhe')
    detail=request(url,'/api/diagnostico/historico/'+result['id']);assert detail['mapa_corporal']==result['mapa_corporal'] and detail['sintomas_negados']==result['sintomas_negados']
    with page.expect_download() as event:page.get_by_role('button',name='Exportar PDF').click()
    assert Path(event.value.path()).read_bytes().startswith(b'%PDF')
    with urlopen(url+'/api/diagnostico/historico/'+result['id']+'/mapa-corporal.png',timeout=10) as png:
        assert png.read(8)==b'\x89PNG\r\n\x1a\n'
    go('/pacientes/'+patient['id'])
    with page.expect_download() as event:page.get_by_role('button',name='Exportar PDF').click()
    assert Path(event.value.path()).read_bytes().startswith(b'%PDF')
    print('PDF individual, PDF da avaliação e imagem PNG do mapa: OK',flush=True)
    print('Histórico: resposta persistida e detalhe renderizado: OK',flush=True)
    # Basic layout checks at desktop, reduced window and narrow width.
    overflows=[]
    for width,height in [(1920,1080),(1366,768),(1093,614),(390,844)]:
        page.set_viewport_size({'width':width,'height':height})
        for theme in ['light','dark','clinic']:
            for path in ['/pacientes','/historico','/biblioteca','/turno','/?avaliacao=1']:
                go(path);page.locator('#theme-toggle').select_option(theme)
                actual=page.evaluate('document.documentElement.scrollWidth')
                if actual>width+1:overflows.append((width,theme,path,actual))
                if width==390 and theme=='dark':shot('movel-'+('avaliacao' if '?' in path else path[1:]))
    print('Overflow telas internas (largura da página):',overflows,flush=True)
    # Basic keyboard access: header control is reachable and focus visibly outlined.
    page.set_viewport_size({'width':1366,'height':768});go('/pacientes')
    page.keyboard.press('Tab'); focused=page.locator(':focus');expect(focused).to_be_visible()
    assert focused.evaluate('el=>getComputedStyle(el).outlineStyle')!='none'
    page.get_by_role('button',name='Recolher menu').focus();page.keyboard.press('Enter')
    expect(page.get_by_role('button',name='Expandir menu')).to_have_attribute('aria-expanded','false')
    page.keyboard.press('Enter');expect(page.get_by_role('button',name='Recolher menu')).to_have_attribute('aria-expanded','true')
    print('Foco de teclado e controle de navegação: OK',flush=True)
    print('Exceções JavaScript:',errors,flush=True)
    assert not errors
    assert not overflows
    browser.close()
