"""Complete all tutorial exercises and practical simulations, normal mode, isolated data."""
import tempfile,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-tutorial-') as tmp,server(ROOT,Path(tmp)) as (url,_),sync_playwright() as pw:
    patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício Teste Tutorial'})
    browser=pw.chromium.launch(channel='msedge',headless=True);context=browser.new_context(viewport={'width':1366,'height':768});page=context.new_page();page.goto(url+'/pacientes')
    with page.expect_popup() as pop:page.get_by_role('link',name='Tutorial interativo',exact=True).click()
    t=pop.value;t.wait_for_load_state();t.set_default_timeout(8000);errors=[];requests=[];t.on('pageerror',lambda e:errors.append(str(e)));t.on('request',lambda r:requests.append(r.url))
    expect(t.get_by_role('heading',name='Tutorial interativo')).to_be_visible();expect(t.locator('#t305-summary')).to_have_text('0 de 42 exercícios concluídos')
    t.locator('#t305-check').click();expect(t.locator('#t305-feedback')).to_contain_text('Ainda não');expect(t.locator('#t305-next')).to_be_disabled();t.locator('#t305-hint').click();expect(t.locator('#t305-feedback')).to_contain_text('Dica:')
    lessons=t.evaluate("async()=>{const m=await import('/assets/tutorial305-data.js');return m.lessons}")
    assert len(lessons)==14 and sum(len(x['steps']) for x in lessons)==42
    for lesson in lessons:
        for step in lesson['steps']:
            expect(t.locator('#t305-exercise-title')).to_have_text(step['title'])
            for i,f in enumerate(step['fields']):
                input=t.locator(f'#t305-input-{i}')
                if f['type']=='select':input.select_option(f['expected'])
                elif f['type']=='check':input.check()
                else:input.fill(f['expected'])
            t.locator('#t305-check').click();expect(t.locator('#t305-feedback')).to_contain_text('Correto!');expect(t.locator('#t305-next')).to_be_enabled();t.locator('#t305-next').click()
    expect(t.get_by_role('heading',name='Trilha concluída!')).to_be_visible();expect(t.locator('#t305-summary')).to_have_text('42 de 42 exercícios concluídos')
    t.reload();expect(t.locator('#t305-summary')).to_have_text('42 de 42 exercícios concluídos');stored=t.evaluate("JSON.parse(localStorage.getItem('sintomar.tutorial.v305'))");assert set(stored)=={'done','lesson','step'} and len(stored['done'])==42
    def choose(name):t.locator('#t305-lessons').get_by_role('button',name=name,exact=False).click()
    def lab():return t.locator('#t305-lab')
    choose('Conhecendo a área');lab().get_by_label('Modo fictício').select_option('Tutorial');expect(lab().get_by_text('Tutorial: exercícios',exact=False)).to_be_visible()
    choose('Temas, teclado');lab().get_by_label('Tema da amostra').select_option('Escuro');expect(lab().get_by_text('Amostra de interface: Escuro')).to_be_visible()
    choose('Cadastro e consulta');lab().get_by_role('button',name='Novo cadastro fictício').click();lab().get_by_role('button',name='Abrir ficha').click();expect(lab().get_by_text('Ficha: Paciente Treino A',exact=False)).to_be_visible()
    lab().get_by_label('Pesquisar por nome').select_option('Nenhum resultado');expect(lab().get_by_text('Nenhum cadastro encontrado',exact=False)).to_be_visible()
    choose('Início de uma avaliação');lab().get_by_label('Paciente',exact=True).select_option('Paciente Treino A');lab().get_by_label('Medições informadas').check();lab().get_by_role('button',name='Salvar registro fictício').click();expect(lab().get_by_text('Registro de treino associado',exact=False)).to_be_visible()
    choose('Sintomas declarados');lab().get_by_label('Região ilustrativa').select_option('Frente — região A');lab().get_by_label('Declaração').select_option('Negado');expect(lab().get_by_text('Declaração: Negado',exact=False)).to_be_visible()
    choose('Biblioteca e referências');lab().get_by_label('Acervo').select_option('Base do motor');lab().get_by_label('Filtro fictício').select_option('Documento A');expect(lab().get_by_text('Acervo: Base do motor · Filtro: Documento A',exact=False)).to_be_visible()
    choose('Histórico e acompanhamento');lab().get_by_role('button',name='Comparar registros').click();expect(lab().get_by_text('Registros comparados',exact=False)).to_be_visible()
    choose('Central de revisão');expect(lab().get_by_role('button',name='Resolver',exact=True)).to_be_disabled();lab().get_by_role('button',name='Adicionar marcação').click();lab().get_by_role('button',name='Marcar revisada').click();lab().get_by_role('button',name='Resolver',exact=True).click();expect(lab().get_by_text('Estado: Resolvida')).to_be_visible();lab().get_by_role('button',name='Reabrir').click();expect(lab().get_by_text('Estado: Pendente')).to_be_visible()
    t.screenshot(path=str(evidence/'tutorial-revisao.png'),full_page=True)
    choose('Gestão do turno');lab().get_by_role('button',name='Abrir turno').click();lab().get_by_role('button',name='Salvar pendência de treino').click();lab().get_by_role('button',name='Encerrar turno').click();expect(lab().get_by_text('Turno: Encerrado',exact=False)).to_be_visible()
    choose('Estatísticas e atividade');lab().get_by_label('Período').select_option('90 dias');lab().get_by_role('button',name='Dias seguintes').click();expect(lab().get_by_text('Página 2 de 6')).to_be_visible();lab().get_by_label('Confirmo exportação fictícia').check();lab().get_by_role('button',name='Prévia CSV').click();expect(lab().get_by_text('CSV fictício:',exact=False)).to_be_visible()
    choose('Gestão local, integridade');lab().get_by_role('button',name='Verificar integridade').click();lab().get_by_role('button',name='Preparar cópia nova').click();lab().get_by_role('button',name='Conferir recuperação').click();expect(lab().get_by_text('origem preservada',exact=False)).to_be_visible()
    with t.expect_popup() as guided:t.get_by_role('link',name='Visita guiada à tela real',exact=False).click()
    live=guided.value;panel=live.get_by_role('region',name='Visita guiada da tela');expect(panel).to_be_visible();expect(panel.get_by_role('heading',name='Instalação')).to_be_visible();expect(live.locator('.t305-tour-target')).to_have_count(1);panel.get_by_role('button',name='Mostrar controle').click();live.screenshot(path=str(evidence/'tutorial-visita-real.png'),full_page=False);panel.get_by_role('button',name='Próximo').click();expect(panel.get_by_role('heading',name='Atualizar consulta')).to_be_visible();live.keyboard.press('Escape');expect(panel).to_have_count(0);expect(live.locator('.t305-tour-target')).to_have_count(0);live.close()
    t.set_viewport_size({'width':390,'height':844});t.get_by_label('Tema',exact=True).select_option('dark');assert t.evaluate('document.documentElement.scrollWidth <= innerWidth+1');t.screenshot(path=str(evidence/'tutorial-mobile.png'),full_page=True)
    t.evaluate("localStorage.setItem('sintomar.textSize','extra');localStorage.setItem('sintomar.highContrast','true')");t.reload();expect(t.locator('#t305-summary')).to_have_text('42 de 42 exercícios concluídos');assert t.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    t.on('dialog',lambda d:d.accept());t.locator('#t305-reset').click();expect(t.locator('#t305-summary')).to_have_text('0 de 42 exercícios concluídos');assert not errors,errors;assert not any('/api/' in u for u in requests),requests
    assert len(request(url,'/api/pacientes'))==1 and request(url,'/api/pacientes')[0]['id']==patient['id'];assert request(url,'/api/diagnostico/historico')==[] and request(url,'/api/sentinel')['total']==0
    browser.close()
print('Tutorial normal: 42 exercícios, dicas, erros, progresso/reset, 11 bancadas, visita real, mobile/ampliação, sem API e dados originais preservados: OK')
