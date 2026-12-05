"""Installation status handles absent, damaged, mismatching and valid markers."""
import importlib.util,shutil,subprocess,sys,tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='sintomar-marker-') as tmp:
    folder=Path(tmp)
    for name in ('setup_local.py','requirements.txt','requirements-lock.txt'):shutil.copy2(ROOT/name,folder/name)
    spec=importlib.util.spec_from_file_location('setup_fixture',folder/'setup_local.py');setup=importlib.util.module_from_spec(spec);spec.loader.exec_module(setup)
    setup.PY.parent.mkdir(parents=True);setup.PY.touch()
    def verify(expected):
        for arg in ('--verificar','--diagnostico'):
            run=subprocess.run([sys.executable,'-B',str(folder/'setup_local.py'),arg],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=10)
            assert run.returncode==expected,(arg,run.stderr,run.stdout)
            assert 'Traceback' not in run.stderr
    verify(1)
    setup.MARK.write_bytes(bytes([255,254,0]));verify(1)
    setup.MARK.write_text('hash divergente',encoding='ascii');verify(1)
    setup.MARK.write_text(setup.requirements_hash(),encoding='ascii');verify(0)
    setup.PY.unlink();verify(1)
    print('Marcador ausente, ilegível, divergente, válido e ambiente ausente: diagnóstico controlado OK')
