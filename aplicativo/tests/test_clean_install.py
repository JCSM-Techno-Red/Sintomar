"""Exercise the actual .cmd from a disposable source copy; no default data.

Requires Python 3.12 available via py and internet on the first run.
"""
import os, queue, shutil, subprocess, sys, tempfile, threading, time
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
    launch(app,data,offline=True)
