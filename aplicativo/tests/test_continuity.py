"""V23 API and browser acceptance using only disposable synthetic records."""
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

def endpoint(pid, path='', **params):
    return '/api/diagnostico/continuidade/'+pid+path+('?' + urlencode(params) if params else '')

with tempfile.TemporaryDirectory(prefix='sintomar-v23-') as data,server(ROOT,Path(data)) as (url,_):
    patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício Continuidade','data_nascimento':'01/01/2000'})
    other=request(url,'/api/pacientes',{'nome':'Outro Cadastro Fictício'});pid=patient['id']
    empty=request(url,endpoint(other['id']));assert empty['total']==0 and empty['itens']==[] and empty['recorrentes']==[]
    def evaluate(**fields):return request(url,'/api/diagnostico/executar',{'paciente_id':pid,**fields})
    a=evaluate(sintomas=['dor de cabeça'],peso_kg=70,altura_cm=175,temperatura_c=36.5,glicemia={'valor':95,'contexto':'Jejum','tipo':'Capilar','horario':'2026-11-30T09:00:00-03:00'})
    b=evaluate(sintomas=['dor de cabeça','náusea'],peso_kg=71,altura_cm=175,temperatura_c=36.6,glicemia={'valor':101,'contexto':'Casual','tipo':'Capilar','horario':'2026-11-30T11:00:00-03:00'})
    c=evaluate(temperatura_c=36.4,sintomas_negados=['dor de cabeça'])
    original=request(url,'/api/diagnostico/historico/'+a['id'])
    result=request(url,endpoint(pid));assert result['total']==3 and [r['id'] for r in result['itens']]==[c['id'],b['id'],a['id']]
    assert result['recorrentes']==[{'nome':'dor de cabeça','presentes':2,'negados':1}]
    assert result['amostra_recorrencia']==3
    compare=request(url,endpoint(pid,'/comparacao',primeira=a['id'],segunda=b['id']))
    assert compare['primeira']['antropometria']['imc']==22.86 and compare['segunda']['glicemia']['contexto']=='Casual'
    assert compare['primeira']['glicemia']['contexto']=='Jejum'
    missing=request(url,endpoint(pid,'/comparacao',primeira=c['id'],segunda=a['id']))
    assert missing['primeira']['antropometria'] is None and missing['primeira']['glicemia'] is None
    assert missing['primeira']['sintomas_negados']==['dor de cabeça']
    assert request(url,'/api/diagnostico/historico/'+a['id'])==original
    assert request(url,endpoint(other['id']))['total']==0
    for params,code in [({'primeira':a['id'],'segunda':a['id']},422),({'primeira':a['id'],'segunda':'registro-inexistente'},404)]:
        try:request(url,endpoint(pid,'/comparacao',**params));raise AssertionError('esperava erro de validação')
        except HTTPError as exc:assert exc.code==code
    start=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat()
    assert request(url,endpoint(pid,inicio=start))['total']==0
    try:request(url,endpoint(pid,inicio=start,fim=start));raise AssertionError('esperava erro de período')
    except HTTPError as exc:assert exc.code==422
    print('API: isolamento documental, ordenação, recorrência 2 presentes/1 negado, comparação, filtros e histórico imutável: OK',flush=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True)
        page=browser.new_page(viewport={'width':1366,'height':768},locale='pt-BR',timezone_id='America/Sao_Paulo');page.set_default_timeout(8000)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/pacientes/'+pid)
        section=page.get_by_role('region',name='Acompanhamento longitudinal')
        expect(section.get_by_text('3 avaliação(ões) no período')).to_be_visible()
        expect(section.get_by_role('heading',name='Linha do tempo de atendimentos')).to_be_visible()
        expect(section.get_by_role('row').filter(has_text='Dor de cabeça')).to_contain_text('2')
        choices=section.get_by_role('checkbox');expect(choices).to_have_count(3)
        choices.nth(1).check();choices.nth(2).check()
        expect(section.get_by_text('2 de 2 avaliações selecionadas')).to_be_visible();expect(choices.nth(0)).to_be_disabled()
        section.get_by_role('button',name='Comparar avaliações').click()
        comp=section.get_by_role('region',name='Comparação de avaliações');expect(comp).to_be_visible()
        expect(comp.get_by_role('row').filter(has_text='Contexto de glicemia')).to_contain_text('Jejum')
        expect(comp.get_by_role('row').filter(has_text='Contexto de glicemia')).to_contain_text('Casual')
        if evidence:
            comp.scroll_into_view_if_needed();page.screenshot(path=str(evidence/'comparacao-claro.png'))
            page.locator('#theme-toggle').select_option('dark');page.wait_for_timeout(150);page.screenshot(path=str(evidence/'comparacao-escuro.png'))
            section.get_by_role('heading',name='Linha do tempo de atendimentos').scroll_into_view_if_needed();page.screenshot(path=str(evidence/'linha-do-tempo.png'))
        section.get_by_label('Data inicial',exact=True).fill('2999-01-01');expect(section.get_by_text('Nenhuma avaliação registrada neste período.')).to_be_visible()
        section.get_by_label('Data final',exact=True).fill('2000-01-01');expect(section.get_by_role('alert')).to_be_visible()
        section.get_by_role('button',name='Limpar período').click();expect(section.get_by_text('3 avaliação(ões) no período')).to_be_visible()
        for width in [1366,390]:
            page.set_viewport_size({'width':width,'height':768});page.wait_for_timeout(200);assert page.evaluate('document.documentElement.scrollWidth')<=width+1
        if evidence:section.get_by_role('heading',name='Linha do tempo de atendimentos').scroll_into_view_if_needed();page.screenshot(path=str(evidence/'linha-do-tempo-movel.png'))
        page.goto(url+'/pacientes/'+other['id']);expect(page.get_by_role('region',name='Acompanhamento longitudinal').get_by_text('Nenhuma avaliação registrada neste período.')).to_be_visible()
        assert not errors,errors
        browser.close()
    for _ in range(19):evaluate(temperatura_c=36.5)
    first=request(url,endpoint(pid,pagina=1,limite=20));second=request(url,endpoint(pid,pagina=2,limite=20))
    assert first['total']==22 and len(first['itens'])==20 and len(second['itens'])==2
    assert not set(r['id'] for r in first['itens'])&set(r['id'] for r in second['itens'])
    print('Browser: ficha, comparação, busca por período, vazio, tema escuro e móvel; sem exceções. Paginação API 20 + 2: OK',flush=True)
