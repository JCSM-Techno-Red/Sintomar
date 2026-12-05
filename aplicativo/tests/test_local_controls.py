"""Verify local policy defaults on disposable data; no exploit or external target."""
import tempfile,json,sys
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright,expect
from test_release import server,request
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='sintomar-local-policy-') as tmp,server(ROOT,Path(tmp)) as (url,_):
    for path in ('/','/management','/assets/experience28.js','/api/health','/modo-demo'):
        with urlopen(url+path,timeout=10) as r:
            assert r.headers['X-Content-Type-Options']=='nosniff' and r.headers['Referrer-Policy']=='no-referrer' and r.headers['X-Frame-Options']=='DENY'
            assert "frame-ancestors 'none'" in r.headers['Content-Security-Policy']
            if path.startswith('/api/') or path=='/modo-demo':assert r.headers['Cache-Control']=='no-store'
    data=json.dumps({'nome':'Paciente Fictício Controle'}).encode()
    with urlopen(Request(url+'/api/pacientes',data=data,headers={'Content-Type':'application/json','Origin':url}),timeout=10) as r:assert r.status==201
    assert len(request(url,'/api/pacientes'))==1
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/pacientes');expect(page.get_by_text('Paciente Fictício Controle')).to_be_visible();page.goto(url+'/management');expect(page.get_by_role('heading',name='Gestão local')).to_be_visible();assert not errors;browser.close()
    print('Política local: cabeçalhos, no-store, escrita legítima e navegador: OK')
