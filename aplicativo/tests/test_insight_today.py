"""Today's local-day activity and refresh, with disposable fictitious data."""
import sys,tempfile,sqlite3,contextlib,csv,io
from pathlib import Path
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from urllib.request import urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-hoje-') as tmp,server(ROOT,Path(tmp)) as (url,_):
    zone='America/Sao_Paulo';now=datetime.now(ZoneInfo(zone));midnight=now.replace(hour=0,minute=0,second=0,microsecond=0)
    endpoint='/api/insight/atividade?dias=1&fuso=America%2FSao_Paulo';empty=request(url,endpoint);assert empty['total_avaliacoes']==0 and empty['dias_atividade'][0]['data']==now.date().isoformat()
    p=request(url,'/api/pacientes',{'nome':'Paciente Fictício Hoje'});pid=p['id']
    def evaluation():return request(url,'/api/diagnostico/executar',{'paciente_id':pid,'temperatura_c':36.5})
    today=evaluation();yesterday=evaluation();mark=request(url,'/api/sentinel',{'avaliacao_id':today['id'],'categoria':'documentacao'})
    before=(midnight-timedelta(seconds=1)).astimezone(timezone.utc).replace(tzinfo=None).isoformat(' ')
    with contextlib.closing(sqlite3.connect(Path(tmp)/'sintomar.db')) as db:db.execute('UPDATE diagnosticos SET data_hora=? WHERE id=?',(before,yesterday['id']));db.commit()
    d=request(url,endpoint);assert d['total_avaliacoes']==1 and d['total_marcacoes_criadas']==1 and d['dias_atividade'][0]['data']==now.date().isoformat() and d['fuso']==zone
    try:request(url,'/api/insight/atividade?dias=1&fuso=invalid');raise AssertionError('invalid zone accepted')
    except HTTPError as e:assert e.code==422
    with urlopen(url+'/api/insight/exportar?dias=1&fuso=America%2FSao_Paulo&formato=csv&confirmacao=true') as r:
        data=dict(list(csv.reader(io.StringIO(r.read().decode('utf-8-sig')),delimiter=';'))[1:]);assert data['Fuso horário']==zone and data['Avaliações registradas']=='1–4 (suprimido)'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1366,'height':768},timezone_id=zone);page.clock.install();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/insight')
        expect(page.get_by_label('Período',exact=True)).to_have_value('1');expect(page.get_by_role('heading',name='Registros de hoje',exact=False)).to_be_visible();expect(page.locator('dd')).to_have_text(['1','1']);expect(page.get_by_text('Atualização automática a cada 30 segundos',exact=False)).to_be_visible()
        evaluation();page.clock.fast_forward(31000);expect(page.locator('dd')).to_have_text(['2','1'])
        evaluation();page.evaluate("window.dispatchEvent(new Event('focus'))");expect(page.locator('dd')).to_have_text(['3','1'])
        page.screenshot(path=str(evidence/'registros-hoje.png'),full_page=False)
        page.get_by_role('checkbox',name='Confirmo a exportação de dados administrativos fictícios').check();expect(page.get_by_role('link',name='Baixar CSV')).to_have_attribute('href',__import__('re').compile('dias=1&fuso=America%2FSao_Paulo'))
        page.get_by_label('Período',exact=True).select_option('7');expect(page.get_by_role('heading',name='Resumo do período')).to_be_visible();expect(page.get_by_role('link',name='Baixar CSV')).to_have_count(0)
        page.get_by_label('Período',exact=True).select_option('1');expect(page.get_by_role('heading',name='Registros de hoje',exact=False)).to_be_visible();page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors;browser.close()
    print('Hoje: fuso local, separação da meia-noite, atualização de 30s/foco, exportação confirmada, períodos e mobile: OK')
