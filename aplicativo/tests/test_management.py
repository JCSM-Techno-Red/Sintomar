"""Management status on disposable synthetic data; no real installation access."""
import sys,tempfile,sqlite3,contextlib,json
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-management-') as folder,server(ROOT,Path(folder)) as (url,_):
    status=request(url,'/api/management/status');assert status['versao']=='30.0.8' and status['revisao_banco']=='250000000002' and status['backups']==[] and not status['agendador_configurado']
    assert request(url,'/api/management/integridade')=={'resultado':'ok','verificacao':'sqlite_quick_check'}
    with contextlib.closing(sqlite3.connect(Path(folder)/'sintomar.db')) as db:
        db.execute("INSERT INTO registros_backup (id,tipo,nome_arquivo,caminho,tamanho_bytes,sucesso,integridade_verificada,mensagem,criado_em) VALUES (?,?,?,?,?,?,?,?,?)",('ficticio','manual','arquivo-ficticio','caminho-ficticio-sensivel',123,1,1,'mensagem-interna-ficticia','2026-12-02 10:00:00'));db.commit()
    status=request(url,'/api/management/status');assert len(status['backups'])==1
    assert set(status['backups'][0])=={'tipo','sucesso','integridade_na_criacao','tamanho_bytes','criado_em'}
    serialized=json.dumps(status);assert 'caminho-ficticio' not in serialized and 'mensagem-interna' not in serialized and 'arquivo-ficticio' not in serialized
    try:request(url,'/api/management/status',{});raise AssertionError('write accepted')
    except HTTPError as e:assert e.code==405
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768});page.set_default_timeout(8000)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/management');expect(page.get_by_role('heading',name='Gestão local')).to_be_visible();expect(page.get_by_text('30.0.8',exact=True)).to_have_count(0);expect(page.get_by_text('Modo de funcionamento',exact=True)).to_be_visible();expect(page.get_by_text('Integridade verificada na criação',exact=False)).to_be_visible()
        page.get_by_role('button',name='Verificar integridade').click();expect(page.get_by_text('Verificação rápida SQLite: nenhuma inconsistência encontrada.')).to_be_visible();page.screenshot(path=str(evidence/'gestao-local.png'),full_page=True)
        page.get_by_label('Tema',exact=True).select_option('dark');page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.screenshot(path=str(evidence/'gestao-mobile.png'),full_page=True)
        assert not errors,errors;browser.close()
    print('Gestão local: versão, revisão, backup minimizado, integridade somente leitura, ausência de escrita, Edge e mobile: OK')
