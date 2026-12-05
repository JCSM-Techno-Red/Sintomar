"""Exercise the actual .cmd from a disposable source copy; no default data.

Requires Python 3.12 available via py and internet on the first run.
"""
import os, queue, shutil, subprocess, sys, tempfile, threading, time,json
from pathlib import Path
from urllib.request import urlopen

root=Path(__file__).resolve().parents[1]

def launch(app,data,offline=False):
    env={**os.environ,'SINTOMAR_INFORMAR_PORTA':'1','SINTOMAR_INSTANCIA':'install-test','BACKUP_SCHEDULER_ENABLED':'false','PYTHONIOENCODING':'utf-8'}
    if offline:env['PIP_NO_INDEX']='1'
    else:env.pop('PIP_NO_INDEX',None)
    p=subprocess.Popen(['cmd','/d','/c','Abrir-Sintomar.cmd','--dados',str(data),'--sem-navegador'],cwd=app,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    lines=queue.Queue();log=[];start=time.perf_counter()
    def drain():
        for line in p.stdout:
            log.append(line.rstrip());lines.put(line.strip())
    threading.Thread(target=drain,daemon=True).start()
    try:
        deadline=time.monotonic()+150;port=None
        while time.monotonic()<deadline:
            if p.poll() is not None:raise RuntimeError('Instalador encerrou: '+'\n'.join(log[-15:]))
            try:line=lines.get(timeout=.5)
            except queue.Empty:continue
            if line.isdigit():port=int(line);break
        if not port:raise RuntimeError('Tempo excedido: '+'\n'.join(log[-15:]))
        for _ in range(100):
            try:
                with urlopen(f'http://127.0.0.1:{port}/api/health',timeout=.5) as r: assert r.status==200
                break
            except OSError:time.sleep(.2)
        else:raise RuntimeError('Não iniciou: '+'\n'.join(log[-15:]))
        print(('Reabertura offline' if offline else 'Instalação limpa')+f': OK ({time.perf_counter()-start:.2f}s)',flush=True)
    finally:
        p.stdin.close()
        try:p.wait(timeout=15)
        except subprocess.TimeoutExpired:p.kill();p.wait()

with tempfile.TemporaryDirectory(prefix='sintomar clean install ') as tmp:
    tmp=Path(tmp);app=tmp/'aplicativo';data=tmp/'dados ficticios'
    shutil.copytree(root,app,ignore=shutil.ignore_patterns('.venv','__pycache__','*.pyc'))
    launch(app,data)
    assert (app/'.venv'/'Scripts'/'python.exe').is_file()
    assert (data/'sintomar.db').is_file() and (data/'chave.key').is_file()
    marker=app/'.venv'/'sintomar-requisitos.sha256';assert marker.is_file();before=marker.stat().st_mtime_ns
    launch(app,data,offline=True)
    assert marker.stat().st_mtime_ns==before
    check=subprocess.run([str(app/'.venv'/'Scripts'/'python.exe'),'-B',str(app/'setup_local.py'),'--diagnostico'],cwd=app,capture_output=True,text=True,encoding='utf-8',timeout=10);assert check.returncode==0 and 'verificada' in check.stdout
    inventory=subprocess.run([str(app/'.venv'/'Scripts'/'python.exe'),'-B',str(app/'inventario_dependencias.py')],cwd=app,capture_output=True,text=True,encoding='utf-8',check=True,timeout=10)
    rows=json.loads(inventory.stdout);assert any(x['nome'].lower()=='fastapi' for x in rows) and any(x['nome'].lower()=='sqlalchemy' for x in rows)
    pinned=dict(line.strip().split('==') for line in (app/'requirements-lock.txt').read_text(encoding='utf-8').splitlines() if line and not line.startswith('#'))
    installed={x['nome'].lower():x['versao'] for x in rows};assert all(installed.get(k.lower())==v for k,v in pinned.items())
    if len(sys.argv)>1:
        evidence=Path(sys.argv[1]).resolve();evidence.mkdir(parents=True,exist_ok=True);(evidence/'dependencias-instaladas.json').write_text(inventory.stdout,encoding='utf-8')
    with (app/'requirements.txt').open('a',encoding='utf-8') as f:f.write('\n# Alteração fictícia de requisitos\n')
    check=subprocess.run([str(app/'.venv'/'Scripts'/'python.exe'),'-B',str(app/'setup_local.py'),'--verificar'],cwd=app,timeout=10)
    assert check.returncode!=0
    print('Marcador preservado na reabertura e alteração de requisitos detectada: OK')
