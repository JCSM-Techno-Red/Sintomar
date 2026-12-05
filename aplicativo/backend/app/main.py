# -*- coding: utf-8 -*-
# Identificação técnica da distribuição: 30.0.8. Não é apresentada na interface.
"""Ponto de entrada da API Sintomar Web."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS
from app.routers import pacientes, diagnostico, catalogo, auditoria, turno, sentinel, management, insight
from app.scheduler import iniciar_scheduler_backup, parar_scheduler_backup

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("meddiag")

# O schema do banco agora é gerenciado exclusivamente pelo Alembic
# (pasta migrations/), não mais por Base.metadata.create_all().
# Antes de subir a aplicação (primeira vez ou após atualizar o código),
# rode:
#     cd backend && alembic upgrade head


@asynccontextmanager
async def _ciclo_de_vida(app: FastAPI):
    # Startup: agendador interno de backup (só faz algo se
    # BACKUP_SCHEDULER_ENABLED=true).
    iniciar_scheduler_backup()
    yield
    # Shutdown
    parar_scheduler_backup()


app = FastAPI(
    title="Sintomar API",
    description="API de auxílio a diagnóstico médico baseado em sintomas, com gestão de pacientes locais.",
    version="30.0.8",
    lifespan=_ciclo_de_vida,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pacientes.router)
app.include_router(diagnostico.router)
app.include_router(catalogo.router)
app.include_router(auditoria.router)
app.include_router(turno.router)
app.include_router(sentinel.router)
app.include_router(management.router)
app.include_router(insight.router)


@app.get("/", tags=["Status"])
def status_raiz():
    return {"status": "ok", "servico": "Sintomar API"}


@app.get("/health", tags=["Status"])
def health_check():
    return {"status": "healthy"}
