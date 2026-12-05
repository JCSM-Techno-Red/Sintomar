"""V24 documentary metadata; compare baseline results without evaluating clinical accuracy."""
import hashlib,json,re,shutil,sys,tempfile,sqlite3
from contextlib import closing
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server,request,sha

ROOT=Path(__file__).resolve().parents[1]
baseline=Path(sys.argv[1]).resolve()
evidence=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None
if evidence:evidence.mkdir(parents=True,exist_ok=True)

app=ROOT/'backend'/'app';front=ROOT/'frontend'/'dist'/'assets'
for filename in ['engine.py','Sintomas.json','sinonimos19.json']:
    assert sha(app/filename)==sha(baseline/'backend'/'app'/filename),filename
aliases=json.loads((app/'sinonimos19.json').read_text(encoding='utf-8'))
match=re.search(r'const synonyms = (\{[^\n]+\});',(front/'reasoning16.js').read_text(encoding='utf-8'))
assert match and json.loads(match.group(1))==aliases

with tempfile.TemporaryDirectory(prefix='sintomar-v24-') as tmp:
    tmp=Path(tmp);old=tmp/'v23';new=tmp/'v24';old.mkdir()
    with server(baseline,old) as (url,_):
        patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício V24','data_nascimento':'01/01/2000'});pid=patient['id']
        payload={'paciente_id':pid,'sintomas':['dor de cabeça','cefaleia'],'sintomas_negados':['mialgia','dor muscular']}
        original=request(url,'/api/diagnostico/executar',payload)
        assert original['resultados'] and original['uso_sintomas']
    oldhash=sha(old/'sintomar.db');keyhash=sha(old/'chave.key');shutil.copytree(old,new)
    with server(ROOT,new) as (url,_):
        legacy=request(url,'/api/diagnostico/historico/'+original['id']);assert legacy['uso_sintomas']['proveniencia'] is None
        assert legacy['resultados']==original['resultados']
        current=request(url,'/api/diagnostico/executar',payload)
        assert current['resultados']==original['resultados']
        p=current['uso_sintomas']['proveniencia']
        assert p['formato']=='24.1' and p['versao_motor']=='19' and p['origem']=='catalogo_local'
        assert (p['termos_presentes'],p['grupos_presentes'],p['termos_negados'],p['grupos_negados'])==(2,1,2,1)
        assert p['negados_normalizados']==['dor muscular']
        for key,filename in [('motor_sha256','engine.py'),('catalogo_sha256','Sintomas.json'),('equivalencias_sha256','sinonimos19.json')]:
            assert p[key]==hashlib.sha256((app/filename).read_bytes()).hexdigest()
        assert {key:current['uso_sintomas'][key] for key in ('pontuaram','em_fichas','sem_vinculo')}==original['uso_sintomas']
        reopened=request(url,'/api/diagnostico/historico/'+current['id']);assert reopened['uso_sintomas']==current['uso_sintomas']
        with closing(sqlite3.connect(new/'sintomar.db')) as db:
            stored=db.execute('SELECT registro_clinico FROM diagnosticos WHERE id=?',(current['id'],)).fetchone()[0]
            assert stored.startswith('gAAAA') and p['catalogo_sha256'] not in stored
        measurements=request(url,'/api/diagnostico/executar',{'paciente_id':pid,'temperatura_c':36.5})
        assert measurements['uso_sintomas'] is None and measurements['resultados']==[]
        unlinked=request(url,'/api/diagnostico/executar',{'paciente_id':pid,'sintomas':['termo fictício sem vínculo']})
        assert unlinked['resultados']==[] and unlinked['uso_sintomas']['sem_vinculo']==['termo fictício sem vínculo']
        assert unlinked['uso_sintomas']['proveniencia']['versao_motor'] is None
        print('Baseline: arquivos e resultados iguais; novos metadados persistidos; legado sem atribuição retroativa; medidas sem pontuação: OK',flush=True)
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',headless=True)
            page=browser.new_page(viewport={'width':1366,'height':768},locale='pt-BR',timezone_id='America/Sao_Paulo');page.set_default_timeout(8000)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url+'/historico/'+current['id']);panel=page.locator('.i24-provenance:not(.i24-record)')
            panel.get_by_text('Rastreabilidade do registro',exact=True).click()
            expect(panel.get_by_text('Formato do registro',exact=True)).to_be_visible()
            expect(panel.get_by_text(p['catalogo_sha256'],exact=True)).to_be_visible()
            expect(panel.get_by_text('Grupos equivalentes presentes',exact=True)).to_be_visible()
            if evidence:panel.scroll_into_view_if_needed();page.screenshot(path=str(evidence/'rastreabilidade-claro.png'))
            page.locator('#theme-toggle').select_option('dark');page.wait_for_timeout(200)
            if evidence:page.screenshot(path=str(evidence/'rastreabilidade-escuro.png'))
            page.get_by_text('Como o índice foi calculado?',exact=True).first.click()
            expect(page.get_by_text('Pontuação registrada nesta avaliação:',exact=False).first).to_be_visible()
            expect(page.get_by_text('Apresentação baseada nas equivalências gravadas na avaliação.',exact=True).first).to_be_visible()
            compare=page.locator('.r16-compare')
            if len(current['resultados'])>1:
                compare.get_by_text('Comparar duas hipóteses',exact=True).click()
                expect(compare.get_by_text('A comparação usa somente as listas de termos correspondentes gravadas',exact=False)).to_be_visible()
                if evidence:compare.scroll_into_view_if_needed();page.screenshot(path=str(evidence/'comparacao-documental.png'))
            page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200);assert page.evaluate('document.documentElement.scrollWidth')<=391
            page.goto(url+'/historico/'+original['id']);legacy_panel=page.locator('.i24-provenance:not(.i24-record)');legacy_panel.get_by_text('Rastreabilidade do registro',exact=True).click()
            expect(legacy_panel.get_by_text('Metadados de rastreabilidade não disponíveis',exact=False)).to_be_visible()
            page.get_by_text('Como o índice foi calculado?',exact=True).first.click()
            expect(page.get_by_text('Registro anterior: apresentação com o vocabulário compatível disponível',exact=False).first).to_be_visible()
            if evidence:legacy_panel.scroll_into_view_if_needed();page.screenshot(path=str(evidence/'registro-legado.png'))
            page.set_viewport_size({'width':1366,'height':768});page.goto(url+'/?avaliacao=1')
            page.get_by_role('button',name='Selecionar paciente').click();page.get_by_text('Paciente Fictício V24',exact=False).last.click()
            page.get_by_placeholder('Buscar sintoma…').fill('dor de cabeça');page.get_by_role('checkbox',name='Dor de cabeça',exact=True).check()
            with page.expect_response(lambda r:'/api/diagnostico/executar' in r.url and r.request.method=='POST') as event:page.get_by_role('button',name='Executar diagnóstico').click()
            assert event.value.status==200 and event.value.json()['uso_sintomas']['proveniencia']['termos_presentes']==1
            current_panel=page.locator('.i24-provenance:not(.i24-record)');current_panel.get_by_text('Rastreabilidade do registro',exact=True).click()
            expect(current_panel.get_by_text('Formato do registro',exact=True)).to_be_visible()
            if evidence:current_panel.scroll_into_view_if_needed();page.screenshot(path=str(evidence/'avaliacao-atual.png'))
            assert not errors,errors;browser.close()
        print('Browser: avaliação atual, histórico novo/legado, metadados, explicação registrada, claro/escuro/móvel: OK',flush=True)
    assert sha(old/'sintomar.db')==oldhash and sha(old/'chave.key')==keyhash
