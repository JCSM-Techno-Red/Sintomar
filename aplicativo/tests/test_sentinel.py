"""Manual review queue; exclusively disposable synthetic records."""
import contextlib,json,sqlite3,sys,tempfile
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1]
evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)

def patch(url,path,data):
    with urlopen(Request(url+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'},method='PATCH'),timeout=10) as response:
        return json.load(response)

def fails(code,fn):
    try:fn();raise AssertionError(f'Expected {code}')
    except HTTPError as e:assert e.code==code,e.read()

with tempfile.TemporaryDirectory(prefix='sintomar-v25rc1-') as folder:
    data=Path(folder)
    with server(ROOT,data) as (url,_):
        p=request(url,'/api/pacientes',{'nome':'Paciente Fictício Sentinel','data_nascimento':'01/01/2000'})
        assessment=request(url,'/api/diagnostico/executar',{'paciente_id':p['id'],'peso_kg':70,'altura_cm':175,'temperatura_c':36.5})
        aid=assessment['id'];hist='/api/diagnostico/historico/'+aid;base='/api/sentinel';original=request(url,hist)
        assert request(url,base)['total']==0
        payload={'avaliacao_id':aid,'categoria':'medidas','observacao':'Nota fictícia confidencial 25'}
        item=request(url,base,payload);path=base+'/'+item['id'];assert item['estado']=='pendente' and item['observacao']==payload['observacao']
        fails(409,lambda:request(url,base,payload));fails(404,lambda:request(url,base,{**payload,'avaliacao_id':'ausente'}));fails(422,lambda:request(url,base,{**payload,'categoria':'invalid'}));fails(409,lambda:patch(url,path,{'estado':'resolvido'}))
        reviewed=patch(url,path,{'estado':'revisado'});assert reviewed['revisado_em'] and not reviewed['resolvido_em']
        resolved=patch(url,path,{'estado':'resolvido'});assert resolved['resolvido_em']
        reopened=patch(url,path,{'estado':'pendente'});assert not reopened['revisado_em'] and not reopened['resolvido_em']
        assert request(url,base+'?estado=resolvido')['total']==0
        assert request(url,base+'?avaliacao_id='+aid+'&categoria=medidas')['total']==1
        assert request(url,hist)==original
        with contextlib.closing(sqlite3.connect(data/'sintomar.db')) as db:
            raw=db.execute('SELECT observacao FROM pendencias_revisao WHERE id=?',(item['id'],)).fetchone()[0]
            assert raw and payload['observacao'] not in raw
        print('API: criação, duplicata, validação, transições, filtros, criptografia e avaliação original preservada: OK',flush=True)
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',headless=True)
            page=browser.new_page(viewport={'width':1366,'height':768},locale='pt-BR');page.set_default_timeout(8000)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url+'/historico/'+aid)
            expect(page.get_by_role('heading',name='Revisão documental')).to_be_visible()
            page.get_by_label('Observação (opcional)').fill('Verificar documento fictício')
            page.get_by_role('button',name='Adicionar marcação').click()
            expect(page.get_by_text('Marcação registrada.')).to_be_visible()
            page.screenshot(path=str(evidence/'01-marcacao.png'),full_page=True)
            page.get_by_role('link',name='Abrir central de revisão').click()
            expect(page.get_by_role('heading',name='Central de revisão')).to_be_visible()
            page.get_by_label('Categoria').select_option('documentacao')
            expect(page.get_by_text('Verificar documento fictício')).to_be_visible()
            page.get_by_role('button',name='Marcar revisada').click();expect(page.get_by_role('button',name='Resolver')).to_be_visible()
            page.get_by_role('button',name='Resolver').click();expect(page.get_by_text('Documentação · Resolvida')).to_be_visible()
            page.screenshot(path=str(evidence/'02-central.png'),full_page=True)
            page.get_by_role('button',name='Reabrir').click();expect(page.get_by_role('button',name='Marcar revisada')).to_be_visible()
            page.get_by_label('Tema',exact=True).select_option('dark');page.set_viewport_size({'width':390,'height':844})
            expect(page.get_by_role('heading',name='Central de revisão')).to_be_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.screenshot(path=str(evidence/'03-central-mobile.png'),full_page=True)
            assert not errors,errors
            browser.close()
        assert request(url,hist)==original
        print('Edge: formulário, navegação, filtro, revisão, resolução, reabertura, tema escuro e tela móvel: OK',flush=True)
