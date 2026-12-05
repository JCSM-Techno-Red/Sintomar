"""RC2 metadata acceptance, no clinical accuracy claims or external lookups."""
import shutil,sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_release import server,request,sha

ROOT=Path(__file__).resolve().parents[1]
baseline=Path(sys.argv[1]).resolve()
evidence=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None
if evidence:evidence.mkdir(parents=True,exist_ok=True)

for name in ['engine.py','Sintomas.json','sinonimos19.json']:
    assert sha(ROOT/'backend'/'app'/name)==sha(baseline/'backend'/'app'/name)

with tempfile.TemporaryDirectory(prefix='sintomar-v24rc2-') as folder:
    folder=Path(folder);old=folder/'old';new=folder/'new';old.mkdir()
    with server(baseline,old) as (url,_):
        patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício Documentação','data_nascimento':'01/01/2000'});pid=patient['id']
        payload={'paciente_id':pid,'sintomas':['dor de cabeça'],'peso_kg':70,'temperatura_c':36.5,'caracterizacao_sintomas':[{'sintoma':'dor de cabeça','intensidade':3}],'contexto_clinico':{'observacoes':'Anotação fictícia','habitos':'  '}}
        original=request(url,'/api/diagnostico/executar',payload)
        assert original['uso_sintomas']['proveniencia'] is not None
    oldhash=sha(old/'sintomar.db');keyhash=sha(old/'chave.key');shutil.copytree(old,new)
    with server(ROOT,new) as (url,_):
        inventory=request(url,'/api/biblioteca/documentacao')
        library=request(url,'/api/biblioteca')
        assert inventory['fichas_motor']==123 and inventory['fichas_motor_com_fonte_explicita']==0
        assert inventory['fichas_biblioteca']==len(library)==29
        assert not inventory['vinculo_motor_verificado'] and not inventory['fontes_verificadas_externamente']
        assert inventory['biblioteca_metadados_completos']<=len(library)
        assert all(key not in inventory for key in ('doencas','hipoteses','sintomas','referencias'))
        print('Inventário agregado:',inventory,flush=True)
        legacy=request(url,'/api/diagnostico/historico/'+original['id'])
        assert legacy['uso_sintomas']['resumo_documental'] is None and legacy['uso_sintomas']['proveniencia']==original['uso_sintomas']['proveniencia']
        current=request(url,'/api/diagnostico/executar',payload)
        assert current['resultados']==original['resultados']
        doc=current['uso_sintomas']['resumo_documental']
        assert doc=={'caracterizacoes_registradas':1,'campos_contexto_registrados':1,'medidas_registradas':['peso','temperatura'],'regioes_mapa_registradas':0}
        assert request(url,'/api/diagnostico/historico/'+current['id'])['uso_sintomas']==current['uso_sintomas']
        print('Registro: contagens documentais persistidas, RC1 sem preenchimento retroativo, resultado igual: OK',flush=True)
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',headless=True)
            page=browser.new_page(viewport={'width':1366,'height':768},locale='pt-BR',timezone_id='America/Sao_Paulo');page.set_default_timeout(8000)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url+'/biblioteca');panel=page.locator('.i24-library');panel.get_by_text('Documentação e origem dos acervos',exact=True).click()
            expect(panel.get_by_role('heading',name='Base de pontuação local')).to_be_visible()
            expect(panel.get_by_text('Fichas do motor',exact=True)).to_be_visible()
            expect(panel.get_by_text('Vínculo individual',exact=False)).to_be_visible()
            expect(panel.get_by_text('Verificação estrutural local apenas.',exact=False)).to_be_visible()
            if evidence:panel.scroll_into_view_if_needed();page.screenshot(path=str(evidence/'documentacao-biblioteca.png'))
            page.goto(url+'/historico/'+current['id']);record=page.locator('.i24-record');record.get_by_text('Informações documentais registradas',exact=True).click()
            expect(record.get_by_text('Campos de contexto registrados',exact=True)).to_be_visible()
            expect(record.get_by_text('1 de 9',exact=True)).to_be_visible()
            expect(record.get_by_text('Peso, Temperatura',exact=True)).to_be_visible()
            expect(record.get_by_text('Altura, Glicemia',exact=False)).to_be_visible()
            if evidence:record.scroll_into_view_if_needed();page.screenshot(path=str(evidence/'resumo-documental.png'))
            page.locator('#theme-toggle').select_option('dark');page.wait_for_timeout(200)
            if evidence:page.screenshot(path=str(evidence/'resumo-escuro.png'))
            page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200);assert page.evaluate('document.documentElement.scrollWidth')<=391
            page.goto(url+'/historico/'+original['id']);legacy_panel=page.locator('.i24-record');legacy_panel.get_by_text('Informações documentais registradas',exact=True).click()
            expect(legacy_panel.get_by_text('Resumo documental não armazenado',exact=False)).to_be_visible()
            assert not errors,errors;browser.close()
        print('Browser: biblioteca, resumo histórico novo/legado, tema escuro e móvel, sem exceções: OK',flush=True)
    assert sha(old/'sintomar.db')==oldhash and sha(old/'chave.key')==keyhash
