"""CLI only; explicit paths, no overwrite of source or existing destination."""
import argparse,contextlib,hashlib,json,shutil,sqlite3,tempfile
from pathlib import Path
from iniciar import configurar_dados


def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def read_db(path):return sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=5)


def verificar(path):
    with contextlib.closing(read_db(path)) as db:
        if db.execute('PRAGMA integrity_check').fetchone()!=('ok',):raise RuntimeError('Base não passou na verificação de integridade.')
        return db.execute('SELECT version_num FROM alembic_version').fetchone()[0]


def criar(origem,destino,restaurar=False,chave=None):
    origem=origem.resolve();destino=destino.resolve()
    if destino.exists() or not destino.parent.is_dir() or origem==destino or origem in destino.parents:
        raise RuntimeError('Escolha uma nova pasta de destino, fora da origem, com pasta superior existente.')
    banco=origem/'sintomar.db'
    if not banco.is_file():raise RuntimeError('Banco de origem não encontrado.')
    if restaurar:
        if chave is None or not chave.is_file():raise RuntimeError('Informe a chave correspondente guardada separadamente.')
        manifest=json.loads((origem/'manifesto.json').read_text(encoding='utf-8'))
        if manifest.get('formato')!=1 or manifest.get('sha256')!=digest(banco):raise RuntimeError('O arquivo não corresponde ao manifesto.')
    else:
        if not (origem/'chave.key').is_file():raise RuntimeError('A chave correspondente não está na origem.')
        configurar_dados(origem)
    with tempfile.TemporaryDirectory(prefix='.sintomar-copia-',dir=destino.parent) as tmp:
        staging=Path(tmp)/'conteudo';staging.mkdir();copiado=staging/'sintomar.db'
        with contextlib.closing(read_db(banco)) as source,contextlib.closing(sqlite3.connect(copiado)) as target:
            source.backup(target)
        revisao=verificar(copiado)
        if restaurar:
            if revisao!=manifest.get('revisao'):raise RuntimeError('Revisão não corresponde ao manifesto.')
            shutil.copyfile(chave,staging/'chave.key');configurar_dados(staging)
        else:
            (staging/'manifesto.json').write_text(json.dumps({'formato':1,'revisao':revisao,'sha256':digest(copiado)},indent=2),encoding='utf-8')
        if destino.exists():raise RuntimeError('O destino já existe; nenhuma substituição foi feita.')
        staging.rename(destino)
    return revisao


def main():
    parser=argparse.ArgumentParser(description='Backup local e recuperação em nova pasta; nunca sobrescreve dados.')
    parser.add_argument('acao',choices=['backup','recuperar']);parser.add_argument('--origem',required=True,type=Path);parser.add_argument('--destino',required=True,type=Path);parser.add_argument('--chave',type=Path)
    args=parser.parse_args()
    try:
        revisao=criar(args.origem,args.destino,args.acao=='recuperar',args.chave)
    except (OSError,ValueError,RuntimeError,sqlite3.Error,TypeError,IndexError):
        print('Operação não concluída. Confira origem, destino novo, manifesto, chave e integridade. Nenhum destino existente foi substituído.');return 1
    print('Cópia verificada. Revisão:'+revisao+'. Preserve a chave correspondente em local separado.');return 0


if __name__=='__main__':raise SystemExit(main())
