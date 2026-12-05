"""Installation only; never reads or writes the application's data directory."""
import argparse,hashlib,subprocess,sys,venv
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ENV=ROOT/'.venv';PY=ENV/'Scripts'/'python.exe';MARK=ENV/'sintomar-requisitos.sha256'

def requirements_hash():return hashlib.sha256((ROOT/'requirements.txt').read_bytes()+b'\0'+(ROOT/'requirements-lock.txt').read_bytes()).hexdigest()

def ready():
    try:return PY.is_file() and MARK.read_text(encoding='ascii').strip()==requirements_hash()
    except (OSError, UnicodeError):return False

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--verificar',action='store_true');parser.add_argument('--diagnostico',action='store_true');args=parser.parse_args()
    if args.diagnostico:
        installed=ready()
        print('Python:'+str(sys.version_info.major)+'.'+str(sys.version_info.minor));print('Instalação:'+('verificada' if installed else 'requer instalação/revisão'));return 0 if installed else 1
    if args.verificar:return 0 if ready() else 1
    if sys.version_info[:2]!=(3,12):print('É necessário Python 3.12 para esta edição Windows.');return 1
    try:
        if not PY.is_file():venv.EnvBuilder(with_pip=True).create(ENV)
        if MARK.exists():MARK.unlink()
        subprocess.run([str(PY),'-m','pip','install','--disable-pip-version-check','-r',str(ROOT/'requirements.txt'),'-c',str(ROOT/'requirements-lock.txt')],check=True)
        subprocess.run([str(PY),'-m','pip','check'],check=True)
        MARK.write_text(requirements_hash(),encoding='ascii')
    except (OSError,subprocess.CalledProcessError):print('Instalação incompleta. Confira os requisitos e execute Instalar-Sintomar novamente. Dados locais preservados.');return 1
    print('Instalação verificada. Use Abrir-Sintomar.cmd para abrir normalmente.');return 0

if __name__=='__main__':raise SystemExit(main())
