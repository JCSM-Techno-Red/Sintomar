"""Aggregate exports verified using synthetic fixtures only."""
import csv,io,sys,tempfile
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from pypdf import PdfReader
from playwright.sync_api import sync_playwright,expect
from test_release import server,request

ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='sintomar-insight-export-') as folder,server(ROOT,Path(folder)) as (url,_):
    p=request(url,'/api/pacientes',{'nome':'Paciente Fictício Exportação','data_nascimento':'01/01/2000'})
    for _ in range(5):a=request(url,'/api/diagnostico/executar',{'paciente_id':p['id'],'temperatura_c':36.5})
    request(url,'/api/sentinel',{'avaliacao_id':a['id'],'categoria':'documentacao','observacao':'Nota fictícia não exportada'})
    base='/api/insight/exportar?dias=7&formato='
    try:request(url,base+'csv');raise AssertionError('confirmation missing')
    except HTTPError as e:assert e.code==422
    def export(fmt):
        with urlopen(url+base+fmt+'&confirmacao=true') as response:
            assert response.headers['Cache-Control']=='no-store' and 'attachment' in response.headers['Content-Disposition'];return response.read()
    csvdata=export('csv');parsed=dict(list(csv.reader(io.StringIO(csvdata.decode('utf-8-sig')),delimiter=';'))[1:]);assert parsed['Avaliações registradas']=='5' and parsed['Marcações criadas']=='1–4 (suprimido)'
    pdf=export('pdf');text=' '.join(p.extract_text() for p in PdfReader(io.BytesIO(pdf)).pages);assert 'Avaliações registradas' in text and 'suprimido' in text
    assert all(value not in text+csvdata.decode('utf-8-sig') for value in [p['nome'],p['id'],a['id'],'Nota fictícia não exportada']);(evidence/'resumo-ficticio.pdf').write_bytes(pdf);(evidence/'resumo-ficticio.csv').write_bytes(csvdata)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page(accept_downloads=True);page.goto(url+'/insight');expect(page.get_by_role('link',name='Baixar CSV')).to_have_count(0)
        page.get_by_role('checkbox',name='Confirmo a exportação de dados administrativos fictícios').check();expect(page.get_by_role('link',name='Baixar CSV')).to_be_visible()
        with page.expect_download() as download:page.get_by_role('link',name='Baixar CSV').click()
        assert download.value.suggested_filename.endswith('.csv');page.get_by_label('Período',exact=True).select_option('7');expect(page.get_by_role('link',name='Baixar CSV')).to_have_count(0);browser.close()
    print('PDF/CSV: confirmação, totais minimizados, ausência de nomes/IDs/notas, no-store, download Edge e reinício de confirmação: OK')
