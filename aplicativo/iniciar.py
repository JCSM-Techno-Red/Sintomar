from pathlib import Path
from contextlib import closing
import argparse
import os
import socket
import sys
import threading
import time
import tempfile
import webbrowser
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))
HOST = "127.0.0.1"
PORT = 5188


def configurar_dados(pasta):
    from cryptography.fernet import Fernet, MultiFernet, InvalidToken
    import sqlite3
    pasta.mkdir(parents=True, exist_ok=True)
    chave = pasta / "chave.key"
    banco = pasta / "sintomar.db"
    if not chave.exists():
        if banco.exists():
            raise RuntimeError("Restaure a chave.key correspondente ao banco antes de abrir.")
        with chave.open("xb") as arquivo:
            arquivo.write(Fernet.generate_key())
    try:
        valor_chave = chave.read_text(encoding="ascii").strip()
        cifra = MultiFernet([Fernet(k.strip().encode("ascii")) for k in valor_chave.split(",") if k.strip()])
    except (TypeError, ValueError, UnicodeError) as erro:
        raise RuntimeError("A chave.key não é válida. Restaure a chave correspondente ao banco.") from erro
    if banco.exists():
        # A base V21 usa Fernet nestas colunas. Uma amostra por coluna evita abrir
        # a instalação com uma chave de outra base, sem alterar dados legados.
        campos = {
            "pacientes": ("cpf", "rg", "data_nascimento", "telefone", "celular", "email", "cep",
                           "endereco", "numero", "bairro", "cidade", "estado", "contato_emergencia_nome",
                           "contato_emergencia_telefone", "contato_emergencia_parentesco", "observacoes"),
            "diagnosticos": ("antropometria", "registro_clinico"),
            "turnos": ("pendencias",),
            "pendencias_revisao": ("observacao",),
        }
        with closing(sqlite3.connect(banco)) as conn:
            for tabela, colunas in campos.items():
                presentes = {r[1] for r in conn.execute(f'PRAGMA table_info("{tabela}")')}
                for coluna in colunas:
                    if coluna not in presentes:
                        continue
                    amostra = conn.execute(f'SELECT "{coluna}" FROM "{tabela}" WHERE "{coluna}" GLOB ? LIMIT 1', ('gAAAA*',)).fetchone()
                    if amostra:
                        try:
                            cifra.decrypt(amostra[0].encode("utf-8"))
                        except InvalidToken as erro:
                            raise RuntimeError("A chave.key não corresponde ao banco ou há um registro cifrado danificado. A abertura foi interrompida; restaure uma cópia válida.") from erro
    os.environ["ENCRYPTION_KEY"] = valor_chave
    os.environ["DATABASE_URL"] = "sqlite:///" + banco.as_posix()
    os.environ["BACKUP_DIR"] = str(pasta / "backups")


def abrir_quando_pronto(url):
    for _ in range(100):
        try:
            with urlopen(url + "/api/health", timeout=0.5) as resposta:
                if resposta.status == 200:
                    webbrowser.open(url)
                    return
        except OSError:
            time.sleep(0.2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sem-navegador", action="store_true")
    parser.add_argument("--dados", type=Path)
    parser.add_argument("--demo", action="store_true", help="Cria nova base exclusivamente fictícia, sem usar a instalação padrão.")
    args = parser.parse_args()
    if args.demo and args.dados is not None:
        parser.error("--demo não aceita --dados: a demonstração usa uma nova pasta isolada.")
    if args.demo:
        demos=Path(os.environ["LOCALAPPDATA"]) / "Sintomar-30.0.5-Demos"
        demos.mkdir(parents=True,exist_ok=True)
        args.dados=Path(tempfile.mkdtemp(prefix="demo-",dir=demos))
    elif args.dados is None:
        args.dados=Path(os.environ["LOCALAPPDATA"]) / "Sintomar-30.0.5-Professional-Tutorial"
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            sock.bind((HOST, PORT))
        except OSError as erro:
            if erro.winerror != 10048:
                raise
            sock.bind((HOST, 0))
        porta = sock.getsockname()[1]
        if os.getenv("SINTOMAR_INFORMAR_PORTA"):
            print(porta, flush=True)
        configurar_dados(args.dados.resolve())
        from alembic import command
        from alembic.config import Config
        import uvicorn
        from fastapi.responses import FileResponse, PlainTextResponse, JSONResponse
        from starlette.middleware.trustedhost import TrustedHostMiddleware
        from fastapi.staticfiles import StaticFiles
        from fastapi import FastAPI
        from app.main import app as api, _ciclo_de_vida

        backend = ROOT / "backend"
        cfg = Config(str(backend / "alembic.ini"))
        cfg.set_main_option("script_location", str(backend / "migrations").replace("%", "%%"))
        from alembic.script import ScriptDirectory
        from datetime import datetime
        import sqlite3
        dados = args.dados.resolve()
        banco = dados / "sintomar.db"
        if banco.is_file():
            with closing(sqlite3.connect(banco)) as origem:
                revisao = origem.execute("SELECT version_num FROM alembic_version").fetchone()
                if revisao != (ScriptDirectory.from_config(cfg).get_current_head(),):
                    backups = dados / "backups"
                    backups.mkdir(exist_ok=True)
                    destino = backups / datetime.now().strftime("antes-atualizacao-%Y%m%d-%H%M%S-%f.db")
                    with closing(sqlite3.connect(destino)) as copia:
                        origem.backup(copia)
        command.upgrade(cfg, "head")
        if args.demo:
            from fastapi.testclient import TestClient
            with TestClient(api) as cliente:
                for nome in ("Paciente Fictício Demo A", "Paciente Fictício Demo B"):
                    criado=cliente.post("/pacientes",json={"nome":nome,"observacoes":"Exemplo fictício, exclusivamente para demonstração."})
                    criado.raise_for_status()
        site = FastAPI(lifespan=_ciclo_de_vida, docs_url=None, redoc_url=None, openapi_url=None)
        site.add_middleware(TrustedHostMiddleware,allowed_hosts=['127.0.0.1','localhost'])
        @site.get("/modo-demo")
        def modo_demo():
            return {"demo":args.demo}
        @site.middleware("http")
        async def privacidade_respostas(request, call_next):
            origin=request.headers.get('origin')
            expected=f"{request.url.scheme}://{request.headers.get('host','')}"
            if request.method in {'POST','PUT','PATCH','DELETE'} and origin is not None and origin!=expected:
                resposta=JSONResponse({'detail':'Origem da solicitação não permitida na edição local.'},status_code=403)
            else:
                resposta = await call_next(request)
            if request.url.path.startswith("/api/") or request.url.path=='/modo-demo':
                resposta.headers["Cache-Control"] = "no-store"
            resposta.headers['X-Content-Type-Options']='nosniff'
            resposta.headers['Referrer-Policy']='no-referrer'
            resposta.headers['X-Frame-Options']='DENY'
            resposta.headers['Content-Security-Policy']="frame-ancestors 'none'; base-uri 'self'; object-src 'none'"
            return resposta
        instancia = os.getenv("SINTOMAR_INSTANCIA")
        if instancia:
            @site.get("/instancia-local", response_class=PlainTextResponse)
            def instancia_local():
                return instancia
        site.mount("/api", api)
        dist = ROOT / "frontend" / "dist"
        site.mount("/assets", StaticFiles(directory=dist / "assets"))
        @site.get("/")
        def inicio(avaliacao: str = ""):
            return FileResponse(dist / ("index.html" if avaliacao == "1" else "inicio.html"))

        @site.get("/{caminho:path}")
        def pagina(caminho: str):
            arquivo = (dist / caminho).resolve()
            if arquivo.is_relative_to(dist) and arquivo.is_file():
                return FileResponse(arquivo)
            return FileResponse(dist / "index.html")
        url = f"http://{HOST}:{porta}"
        print(f"Sintomar: {url}  |  Ctrl+C para encerrar.", flush=True)
        if not args.sem_navegador:
            threading.Thread(target=abrir_quando_pronto, args=(url,), daemon=True).start()
        servidor = uvicorn.Server(uvicorn.Config(site, host=HOST, port=porta, loop="asyncio", http="h11", access_log=False))
        if instancia:
            def aguardar_painel():
                sys.stdin.read()
                servidor.should_exit = True
            threading.Thread(target=aguardar_painel, daemon=True).start()
        servidor.run(sockets=[sock])


if __name__ == "__main__":
    main()

