"""Demo launch is isolated; fake LOCALAPPDATA, no real installations."""
import os,sys,tempfile,subprocess,time,contextlib
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect
from test_release import request

ROOT=Path(__file__).resolve().parents[1];evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True)
@contextlib.contextmanager
def demo(folder):
    env={**os.environ,'LOCALAPPDATA':str(folder),'SINTOMAR_INFORMAR_PORTA':'1','SINTOMAR_INSTANCIA':'demo-test','BACKUP_SCHEDULER_ENABLED':'false'}
    p=subprocess.Popen([sys.executable,'-B',str(ROOT/'iniciar.py'),'--demo','--sem-navegador'],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    try:
        port=int(p.stdout.readline().strip());url='http://127.0.0.1:'+str(port)
        for _ in range(100):
            if p.poll() is not None:raise RuntimeError('demo exited')
            try:
                with urlopen(url+'/api/health',timeout=.5):break
            except OSError:time.sleep(.2)
        else:raise RuntimeError('demo unavailable')
        yield url
    finally:
        p.stdin.close()
        try:p.wait(timeout=10)
        except subprocess.TimeoutExpired:p.kill();p.wait()

with tempfile.TemporaryDirectory(prefix='sintomar-demo-test-') as tmp:
    folder=Path(tmp);ordinary=folder/'Sintomar-30.0.7-Professional-Tutorial';ordinary.mkdir();sentinel=ordinary/'preservar.txt';sentinel.write_text('original fictício')
    for i in range(2):
        with demo(folder) as url:
            assert request(url,'/modo-demo')=={'demo':True};patients=request(url,'/api/pacientes');assert sorted(p['nome'] for p in patients)==['Paciente Fictício Demo A','Paciente Fictício Demo B']
            if i==0:
                with sync_playwright() as pw:
                    browser=pw.chromium.launch(channel='msedge',headless=True);page=browser.new_page();page.goto(url+'/pacientes');expect(page.get_by_text('DEMONSTRAÇÃO — somente dados fictícios; não use dados reais.')).to_be_visible();expect(page.get_by_text('Paciente Fictício Demo A')).to_be_visible();page.screenshot(path=str(evidence/'demo.png'),full_page=True)
                    with page.expect_popup() as popup:page.get_by_role('link',name='Tutorial interativo',exact=True).click()
                    tutorial=popup.value;expect(tutorial.get_by_role('heading',name='Tutorial interativo')).to_be_visible();tutorial.locator('#t305-input-0').select_option('Histórico');tutorial.locator('#t305-check').click();expect(tutorial.locator('#t305-summary')).to_have_text('1 de 42 exercícios concluídos');tutorial.screenshot(path=str(evidence/'tutorial-demo.png'),full_page=True);browser.close()
                    assert request(url,'/api/pacientes')==patients and request(url,'/api/diagnostico/historico')==[]
        assert len(list((folder/'Sintomar-30.0.7-Demos').glob('demo-*')))==i+1
    assert sentinel.read_text()=='original fictício' and list(ordinary.iterdir())==[sentinel]
    env={**os.environ,'LOCALAPPDATA':str(folder)};bad=subprocess.run([sys.executable,'-B',str(ROOT/'iniciar.py'),'--demo','--dados',str(ordinary)],env=env,capture_output=True,timeout=10);assert bad.returncode!=0 and sentinel.read_text()=='original fictício'
    print('Demo: duas bases novas independentes, exemplos fictícios, aviso visível, origem intacta e --dados recusado: OK')
