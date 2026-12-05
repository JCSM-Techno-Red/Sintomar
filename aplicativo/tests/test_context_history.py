"""RC2 documentary history acceptance on disposable synthetic data only."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import HTTPError
import tempfile, sys
from playwright.sync_api import sync_playwright, expect
from test_release import server, request

ROOT=Path(__file__).resolve().parents[1]
evidence=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
if evidence:evidence.mkdir(parents=True,exist_ok=True)

def path(pid,**params):return '/api/diagnostico/continuidade/'+pid+'/contexto'+('?' + urlencode(params) if params else '')

with tempfile.TemporaryDirectory(prefix='sintomar-v23rc2-') as folder,server(ROOT,Path(folder)) as (url,_):
    patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício Contexto','data_nascimento':'01/01/2000'});pid=patient['id']
    other=request(url,'/api/pacientes',{'nome':'Outro Paciente Fictício'})
    def save(context=None,paciente=pid):
        return request(url,'/api/diagnostico/executar',{'paciente_id':paciente,'temperatura_c':36.5,'contexto_clinico':context})
    a=save({'alergias':'Relato fictício A','medicamentos_em_uso':'Medicamento fictício A','condicoes_preexistentes':'Antecedente fictício pessoal','historico_familiar':'Antecedente fictício familiar','cirurgias_anteriores':'Cirurgia fictícia','historico_lesoes':'Lesão fictícia','exposicoes':'Exposição fictícia','habitos':'Hábito fictício','observacoes':'Anotação fictícia A.\nSegunda linha.'})
    b=save({'alergias':'Não relatou nesta avaliação fictícia','observacoes':'Anotação fictícia B'})
    c=save({'alergias':'   '})
    save({'alergias':'Relato de outro cadastro'},paciente=other['id'])
    original=request(url,'/api/diagnostico/historico/'+a['id'])
    all_data=request(url,path(pid));assert all_data['total_avaliacoes']==3 and all_data['avaliadas']==3 and all_data['total_com_registro']==2
    assert [item['avaliacao_id'] for item in all_data['itens']]==[b['id'],a['id']]
    fields={field['campo']:field['texto'] for field in all_data['itens'][1]['campos']}
    assert fields==original['contexto_clinico'] and fields['observacoes']=='Anotação fictícia A.\nSegunda linha.'
    for cat,expected in [('alergias',2),('medicamentos',1),('antecedentes',1),('exposicoes_habitos',1),('anotacoes',2)]:
        result=request(url,path(pid,categoria=cat));assert result['total_com_registro']==expected
    allergies=request(url,path(pid,categoria='alergias'))
    assert [i['campos'][0]['texto'] for i in allergies['itens']]==['Não relatou nesta avaliação fictícia','Relato fictício A']
    assert c['id'] not in [i['avaliacao_id'] for i in allergies['itens']]
    recorte=request(url,path(pid,categoria='alergias',inicio=a['data_hora'],fim=b['data_hora']))
    assert recorte['total_avaliacoes']==1 and recorte['itens'][0]['avaliacao_id']==a['id']
    assert request(url,path(other['id']))['total_com_registro']==1
    assert request(url,'/api/diagnostico/historico/'+a['id'])==original
    future=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat();assert request(url,path(pid,inicio=future))['total_avaliacoes']==0
    for params in [{'categoria':'invalida'},{'inicio':future,'fim':future},{'pagina':0}]:
        try:request(url,path(pid,**params));raise AssertionError('esperava validação')
        except HTTPError as exc:assert exc.code==422
    print('API: 9 campos preservados, ordem, categorias, dado ausente, negação explícita, isolamento documental e fonte original: OK',flush=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True)
        page=browser.new_page(viewport={'width':1366,'height':768},locale='pt-BR',timezone_id='America/Sao_Paulo');page.set_default_timeout(8000)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/?avaliacao=1');page.get_by_role('button',name='Selecionar paciente').click();page.get_by_text('Paciente Fictício Contexto',exact=False).last.click()
        page.get_by_label('Temperatura corporal atual').fill('36.5');page.get_by_text('Registro clínico complementar',exact=True).click()
        page.get_by_role('button',name='Contexto clínico').click()
        page.get_by_label('Alergias conhecidas').fill('Relato fictício C via interface')
        page.get_by_label('Medicamentos em uso').fill('Medicamento fictício C via interface')
        page.get_by_label('Observações do profissional').fill('Anotação fictícia C via interface')
        with page.expect_response(lambda r:'/api/diagnostico/executar' in r.url and r.request.method=='POST') as event:page.get_by_role('button',name='Salvar medidas').click()
        assert event.value.status==200,event.value.text();d=event.value.json()
        page.goto(url+'/pacientes/'+pid);page.get_by_role('tab',name='Contexto clínico').click();region=page.get_by_role('region',name='Histórico do contexto clínico')
        expect(region.get_by_text('3 avaliação(ões) com registro na categoria',exact=False)).to_be_visible()
        category=region.get_by_label('Categoria do contexto')
        category.select_option('alergias');expect(region.get_by_text('Relato fictício A',exact=True)).to_be_visible();expect(region.get_by_text('Relato fictício C via interface',exact=True)).to_be_visible()
        expect(region.get_by_text('Não relatou nesta avaliação fictícia',exact=True)).to_be_visible()
        if evidence:
            region.get_by_role('heading',name='Histórico do contexto clínico').scroll_into_view_if_needed();page.screenshot(path=str(evidence/'alergias-claro.png'))
            page.locator('#theme-toggle').select_option('dark');page.wait_for_timeout(250);page.screenshot(path=str(evidence/'alergias-escuro.png'))
        category.select_option('medicamentos');expect(region.get_by_text('Medicamento fictício C via interface',exact=True)).to_be_visible();expect(region.get_by_text('Relato fictício A',exact=True)).to_have_count(0)
        category.select_option('antecedentes');expect(region.get_by_text('Antecedente fictício familiar',exact=True)).to_be_visible()
        category.select_option('anotacoes');expect(region.get_by_text('Anotação fictícia C via interface',exact=True)).to_be_visible()
        if evidence:region.get_by_role('heading',name='Histórico do contexto clínico').scroll_into_view_if_needed();page.screenshot(path=str(evidence/'anotacoes-escuro.png'))
        region.get_by_label('Data inicial do contexto').fill('2999-01-01');expect(region.get_by_text('Nenhuma declaração registrada',exact=False)).to_be_visible()
        region.get_by_label('Data final do contexto').fill('2000-01-01');expect(region.get_by_role('alert')).to_be_visible()
        region.get_by_role('button',name='Limpar filtros do contexto').click();expect(region.get_by_text('3 avaliação(ões) com registro na categoria',exact=False)).to_be_visible()
        page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(250);assert page.evaluate('document.documentElement.scrollWidth')<=391
        if evidence:region.get_by_role('heading',name='Histórico do contexto clínico').scroll_into_view_if_needed();page.screenshot(path=str(evidence/'contexto-movel.png'))
        link=region.get_by_role('link',name='Abrir avaliação de origem').first;assert link.get_attribute('href')=='/historico/'+d['id'];link.click()
        expect(page.get_by_text('Anotação fictícia C via interface',exact=True)).to_be_visible()
        assert not errors,errors
        browser.close()
    for i in range(19):save({'observacoes':f'Anotação fictícia extra {i}'})
    first=request(url,path(pid,categoria='anotacoes',pagina=1,limite=20));second=request(url,path(pid,categoria='anotacoes',pagina=2,limite=20))
    assert first['total_com_registro']==22 and len(first['itens'])==20 and len(second['itens'])==2
    assert not {i['avaliacao_id'] for i in first['itens']}&{i['avaliacao_id'] for i in second['itens']}
    print('Browser: registro pela avaliação, histórico, categorias, data, tema escuro/móvel, link de origem, sem exceções; paginação 20 + 2: OK',flush=True)
