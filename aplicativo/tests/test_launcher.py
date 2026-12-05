"""Smoke test of the actual Windows launcher, with isolated temporary data."""
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as data, socket.socket() as busy:
    # Reserve the default port when it is not already occupied by another app.
    try:
        busy.bind(('127.0.0.1',5188))
        busy.listen()
    except OSError:
        pass
    env={**os.environ,'SINTOMAR_INFORMAR_PORTA':'1','SINTOMAR_INSTANCIA':'smoke-v22','BACKUP_SCHEDULER_ENABLED':'false'}
    start=time.monotonic()
    proc=subprocess.Popen([sys.executable,'-B',str(root/'iniciar.py'),'--dados',data,'--sem-navegador'],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    try:
        port=int(proc.stdout.readline().strip())
        assert port!=5188
        url=f'http://127.0.0.1:{port}'
        for _ in range(100):
            try:
                with urlopen(url+'/api/health',timeout=.5) as r:
                    assert r.status==200
                break
            except OSError:
                time.sleep(.2)
        else:
            raise RuntimeError('Servidor não inicializou')
        for path in ('/','/?avaliacao=1','/pacientes','/assets/gestao20.js','/api/pacientes'):
            with urlopen(url+path,timeout=5) as r:
                assert r.status==200, path
        print(f'Inicialização, fallback de porta e 5 rotas: OK ({time.monotonic()-start:.2f}s)')
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill(); proc.wait()
