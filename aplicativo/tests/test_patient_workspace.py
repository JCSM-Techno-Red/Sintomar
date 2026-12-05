"""RC3 patient tabs and documentary PDF acceptance with disposable data only."""
import io, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright, expect
from pypdf import PdfReader
from test_release import server, request

ROOT=Path(__file__).resolve().parents[1]
evidence=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
if evidence:evidence.mkdir(parents=True,exist_ok=True)

def text(pdf):return '\n'.join(p.extract_text() or '' for p in PdfReader(io.BytesIO(pdf)).pages)

with tempfile.TemporaryDirectory(prefix='sintomar-v23rc3-') as folder,server(ROOT,Path(folder)) as (url,_):
    patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício A & B','data_nascimento':'01/01/2000','telefone':'11987654321','cpf':'000.000.000-00','observacoes':'Cadastro fictício: A & B < C'});pid=patient['id']
    def evaluate(**fields):return request(url,'/api/diagnostico/executar',{'paciente_id':pid,**fields})
    a=evaluate(sintomas=['dor de cabeça'],peso_kg=70,altura_cm=175,temperatura_c=36.5,glicemia={'valor':95,'contexto':'Jejum','tipo':'Capilar','horario':'2026-11-30T09:00:00-03:00'},contexto_clinico={'alergias':'Declaração fictícia A & B','observacoes':'Registro fictício A < B.\n'+'Linha de teste de documentação, sem informação real.\n'*23})
    b=evaluate(temperatura_c=36.6,sintomas_negados=['dor de cabeça'],contexto_clinico={'medicamentos_em_uso':'Medicamento fictício B','historico_familiar':'Antecedente fictício B','observacoes':'Anotação fictícia B'})
    original=request(url,'/api/diagnostico/historico/'+a['id'])
    def export(**params):
        with urlopen(url+'/api/pacientes/'+pid+'/prontuario/pdf?'+urlencode(params),timeout=15) as r:
            assert r.headers['Content-Type']=='application/pdf' and r.headers['Cache-Control']=='no-store'
            return r.read()
    try:export();raise AssertionError('esperava confirmação')
    except HTTPError as e:assert e.code==422
    default=export(confirmacao=True);plain=text(default)
    assert 'Paciente Fictício A & B' in plain and '2 de 2 avaliações' in plain and '95 mg/dL' in plain and 'Jejum' in plain
    assert 'Declaração fictícia A & B' not in plain and 'Anotação fictícia B' not in plain
    assert '000.000.000-00' not in plain and '(11) 98765-4321' not in plain
    complete=export(confirmacao=True,incluir_contexto=True);full=text(complete)
    assert 'Declaração fictícia A & B' in full and 'Registro fictício A < B.' in full and 'Anotação fictícia B' in full
    assert a['id'] in full and b['id'] in full
    limited=text(export(confirmacao=True,incluir_contexto=True,limite=1));assert '1 de 2 avaliações' in limited and b['id'] in limited and a['id'] not in limited
    recorte=text(export(confirmacao=True,inicio=a['data_hora'],fim=b['data_hora']));assert '1 de 1 avaliações' in recorte and a['id'] in recorte and b['id'] not in recorte
    future=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat()
    assert 'Nenhuma avaliação registrada' in text(export(confirmacao=True,inicio=future))
    try:export(confirmacao=True,inicio=future,fim=future);raise AssertionError('esperava validação de período')
    except HTTPError as e:assert e.code==422
    assert request(url,'/api/diagnostico/historico/'+a['id'])==original
    with urlopen(url+'/api/pacientes/'+pid+'/pdf') as r:legacy=r.read()
    assert 'Cadastro fictício: A & B < C' in text(legacy) and 'Hipótese principal' in text(legacy)
    if evidence:
        (evidence/'prontuario-ficticio.pdf').write_bytes(complete)
        (evidence/'ficha-ficticia.pdf').write_bytes(legacy)
    print('PDF API: confirmação, período, limite, contexto opcional, origem, ausência de contato/CPF, escaping e ficha anterior: OK',flush=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True)
        page=browser.new_page(viewport={'width':1366,'height':768},locale='pt-BR',timezone_id='America/Sao_Paulo',accept_downloads=True);page.set_default_timeout(8000)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/pacientes/'+pid);tabs=page.get_by_role('tablist',name='Seções da ficha do paciente')
        expect(tabs.get_by_role('tab')).to_have_count(5)
        atend=tabs.get_by_role('tab',name='Atendimentos');expect(atend).to_have_attribute('aria-selected','true')
        timeline=page.get_by_role('region',name='Acompanhamento longitudinal');expect(timeline.get_by_text('2 avaliação(ões) no período')).to_be_visible()
        if evidence:page.screenshot(path=str(evidence/'aba-atendimentos.png'))
        timeline.get_by_role('checkbox').first.check()
        atend.focus();page.keyboard.press('ArrowRight');expect(tabs.get_by_role('tab',name='Medidas')).to_have_attribute('aria-selected','true')
        expect(page.get_by_role('heading',name='Evolução antropométrica')).to_be_visible();expect(page.get_by_role('heading',name='Evolução de temperatura e glicemia')).to_be_visible()
        if evidence:page.screenshot(path=str(evidence/'aba-medidas.png'))
        expect(timeline).to_have_count(0) # hidden tab is not in the accessibility tree
        page.keyboard.press('End');expect(tabs.get_by_role('tab',name='Exportação')).to_have_attribute('aria-selected','true')
        page.keyboard.press('Home');expect(atend).to_have_attribute('aria-selected','true');expect(timeline.get_by_text('1 de 2 avaliações selecionadas')).to_be_visible()
        tabs.get_by_role('tab',name='Contexto clínico').click();expect(page.get_by_role('region',name='Histórico do contexto clínico').get_by_text('Anotação fictícia B',exact=True)).to_be_visible()
        if evidence:page.screenshot(path=str(evidence/'aba-contexto.png'))
        tabs.get_by_role('tab',name='Cadastro').click();expect(page.get_by_text('Cadastro fictício: A & B < C',exact=True)).to_be_visible()
        if evidence:page.screenshot(path=str(evidence/'aba-cadastro.png'))
        tabs.get_by_role('tab',name='Exportação').click();panel=page.get_by_role('region',name='Exportação longitudinal')
        button=panel.get_by_role('button',name='Exportar prontuário longitudinal (PDF)');expect(button).to_be_disabled()
        panel.get_by_role('checkbox',name='Incluir contexto clínico relatado',exact=False).check()
        panel.get_by_role('checkbox',name='Confirmo que posso exportar',exact=False).check();expect(button).to_be_enabled()
        if evidence:page.screenshot(path=str(evidence/'exportacao-claro.png'))
        with page.expect_download() as download:button.click()
        downloaded=Path(download.value.path()).read_bytes();assert 'Anotação fictícia B' in text(downloaded)
        expect(button).to_be_disabled()
        page.locator('#theme-toggle').select_option('dark');page.wait_for_timeout(250)
        if evidence:page.screenshot(path=str(evidence/'exportacao-escuro.png'))
        page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(250);assert page.evaluate('document.documentElement.scrollWidth')<=391
        if evidence:page.screenshot(path=str(evidence/'abas-movel.png'))
        assert not errors,errors;browser.close()
    print('Browser: cinco abas, teclado, estado preservado, exportação confirmada, tema escuro e móvel: OK',flush=True)
