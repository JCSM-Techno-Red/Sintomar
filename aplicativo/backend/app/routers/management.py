"""Read-only operational status. Does not expose keys, paths or patient data."""
from datetime import timezone,datetime,timedelta
from typing import Literal
from fastapi import APIRouter,Depends,Request,HTTPException
from sqlalchemy import text,func
from sqlalchemy.orm import Session
from app import models,config
from app.database import get_db
from app.deps import obter_perfil_local

router=APIRouter(prefix="/management",tags=["Gestão local"])

def utc(value):return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value

@router.get("/status")
def status(request:Request,usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    rev=db.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
    backups=db.query(models.RegistroBackup).order_by(models.RegistroBackup.criado_em.desc(),models.RegistroBackup.id.desc()).limit(20).all()
    return dict(versao=request.app.version,revisao_banco=rev,modo="perfil_local_unico",banco=db.bind.dialect.name,
        agendador_configurado=config.BACKUP_SCHEDULER_ENABLED,
        backups=[dict(tipo=x.tipo,sucesso=x.sucesso,integridade_na_criacao=x.integridade_verificada,tamanho_bytes=x.tamanho_bytes,criado_em=utc(x.criado_em)) for x in backups])

@router.get("/integridade")
def integridade(usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    if db.bind.dialect.name!="sqlite":raise HTTPException(501,"Verificação local disponível somente para SQLite.")
    try:results=db.execute(text("PRAGMA quick_check(1)")).scalars().all()
    except Exception:raise HTTPException(503,"Não foi possível verificar a integridade da base local.") from None
    return {"resultado":"ok" if results==['ok'] else "inconsistencia","verificacao":"sqlite_quick_check"}


@router.get("/auditoria-resumo")
def auditoria_resumo(dias:Literal["7","30","90"]="30",usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    dias=int(dias);fim=datetime.now(timezone.utc);inicio=fim-timedelta(days=dias)
    a=models.RegistroAuditoria;b=models.RegistroBackup
    q=db.query(a.sucesso,func.count(a.id)).filter(a.usuario_id==usuario.id,a.criado_em>=inicio.replace(tzinfo=None),a.criado_em<fim.replace(tzinfo=None)).group_by(a.sucesso)
    counts=dict(q.all())
    bcounts=dict(db.query(b.sucesso,func.count(b.id)).filter(b.criado_em>=inicio.replace(tzinfo=None),b.criado_em<fim.replace(tzinfo=None)).group_by(b.sucesso).all())
    return dict(dias=dias,inicio=inicio,fim=fim,operacoes_registradas=counts.get(True,0)+counts.get(False,0),operacoes_sem_sucesso=counts.get(False,0),backups_registrados=bcounts.get(True,0)+bcounts.get(False,0),backups_sem_sucesso=bcounts.get(False,0))
