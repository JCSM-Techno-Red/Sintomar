"""Perfil interno associado aos registros desta instalação local."""
from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Usuario

PERFIL_LOCAL = "sintomar-local"

def obter_perfil_local(db: Session = Depends(get_db)) -> Usuario:
    perfil = db.get(Usuario, PERFIL_LOCAL)
    if perfil is None:
        raise RuntimeError("Aplique as migrações para inicializar o perfil local.")
    return perfil
