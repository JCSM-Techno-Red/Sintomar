"""Prepare an independent copy before opening a newer Sintomar release."""
import argparse,sqlite3,tempfile
from pathlib import Path
from copia_local import criar,verificar

ROOT=Path(__file__).resolve().parent

def preparar(origem,destino):
    origem=origem.resolve();destino=destino.resolve()
    if destino.exists() or not destino.parent.is_dir() or origem==destino or origem in destino.parents:
        raise RuntimeError('Escolha um destino novo e separado da origem.')
    if not (origem/'sintomar.db').is_file() or not (origem/'chave.key').is_file():raise RuntimeError('Origem deve conter banco e chave correspondentes.')
    revisao=verificar(origem/'sintomar.db')
    conhecidas={p.name.split('_',1)[0] for p in (ROOT/'backend'/'migrations'/'versions').glob('*.py')}
    if revisao not in conhecidas:raise RuntimeError('A revisão de origem não é reconhecida por esta versão.')
    with tempfile.TemporaryDirectory(prefix='.sintomar-preparar-',dir=destino.parent) as tmp:
        copia=Path(tmp)/'backup';criar(origem,copia);criar(copia,destino,restaurar=True,chave=origem/'chave.key')
    return revisao

def main():
    parser=argparse.ArgumentParser(description='Prepara uma atualização em pasta nova, sem alterar a origem.')
    parser.add_argument('--origem',type=Path,required=True);parser.add_argument('--destino',type=Path,required=True);args=parser.parse_args()
    try:rev=preparar(args.origem,args.destino)
    except (OSError,ValueError,RuntimeError,sqlite3.Error,TypeError,IndexError):
        print('Preparação não concluída. Confira a versão da origem, banco, chave e destino novo. Não houve substituição de pasta existente.');return 1
    print('Cópia de atualização preparada (revisão '+rev+'). Abra a nova versão apontando para o destino. A origem deve permanecer guardada.');return 0

if __name__=='__main__':raise SystemExit(main())
