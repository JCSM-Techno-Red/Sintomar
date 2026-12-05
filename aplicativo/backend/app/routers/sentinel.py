"""Manual documentary review queue; no clinical rules or automatic alerts."""
from datetime import datetime, timezone
from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models
from app.audit import AcaoAuditoria, registrar_auditoria
from app.database import get_db
from app.deps import obter_perfil_local

router=APIRouter(prefix="/sentinel",tags=["Revisão documental"])
Categoria=Literal["documentacao","medidas","contexto","outro"]
Estado=Literal["pendente","revisado","resolvido"]
TRANSICOES={"pendente":{"revisado"},"revisado":{"resolvido","pendente"},"resolvido":{"pendente"}}


class CriarPendencia(BaseModel):
    avaliacao_id: str=Field(min_length=1,max_length=80)
    categoria: Categoria
    observacao: Optional[str]=Field(None,max_length=500)

    @field_validator("observacao")
    @classmethod
    def limpar(cls,value):return value.strip() or None if value is not None else None


class EstadoPendencia(BaseModel):
    estado: Estado


class PendenciaPublica(BaseModel):
    id: str
    avaliacao_id: str
    paciente_nome: str
    paciente_id: str
    data_avaliacao: datetime
    categoria: Categoria
    estado: Estado
    observacao: Optional[str]=None
    criado_em: datetime
    atualizado_em: datetime
    revisado_em: Optional[datetime]=None
    resolvido_em: Optional[datetime]=None


class ListaPendencias(BaseModel):
    itens: list[PendenciaPublica]
    total: int
    pagina: int
    limite: int


class EventoPublico(BaseModel):
    id: int
    acao: Literal["criacao","transicao","importacao"]
    anterior: Optional[Estado]=None
    estado: Estado
    turno_id: Optional[int]=None
    registrado_em: datetime


def registrar_evento(db,usuario,item,acao,anterior=None):
    turno=db.query(models.Turno).filter_by(usuario_id=usuario.id,fim=None).first()
    db.add(models.EventoRevisao(pendencia_id=item.id,acao=acao,anterior=anterior,estado=item.estado,
        turno_id=turno.id if turno else None))


def utc(value):return value.replace(tzinfo=timezone.utc) if value is not None and value.tzinfo is None else value


def public(item,assessment):
    return PendenciaPublica(id=item.id,avaliacao_id=item.avaliacao_id,paciente_nome=assessment.paciente_nome,
        paciente_id=assessment.paciente_id,data_avaliacao=utc(assessment.data_hora),categoria=item.categoria,
        estado=item.estado,observacao=item.observacao,criado_em=utc(item.criado_em),atualizado_em=utc(item.atualizado_em),
        revisado_em=utc(item.revisado_em),resolvido_em=utc(item.resolvido_em))


def query_local(db,usuario):
    return db.query(models.PendenciaRevisao,models.Diagnostico).join(models.Diagnostico,
        models.PendenciaRevisao.avaliacao_id==models.Diagnostico.id).filter(
        models.PendenciaRevisao.usuario_id==usuario.id,models.Diagnostico.usuario_id==usuario.id)


@router.get("",response_model=ListaPendencias)
def listar(estado: Optional[Estado]=Query(None),categoria: Optional[Categoria]=Query(None),turno_id: Optional[int]=Query(None,ge=1),
          avaliacao_id: Optional[str]=Query(None,max_length=80),pagina: int=Query(1,ge=1),limite: int=Query(20,ge=1,le=50),
          usuario=Depends(obter_perfil_local),db: Session=Depends(get_db)):
    q=query_local(db,usuario)
    if estado:q=q.filter(models.PendenciaRevisao.estado==estado)
    if categoria:q=q.filter(models.PendenciaRevisao.categoria==categoria)
    if avaliacao_id:q=q.filter(models.PendenciaRevisao.avaliacao_id==avaliacao_id)
    if turno_id:q=q.filter(models.PendenciaRevisao.eventos.any(models.EventoRevisao.turno_id==turno_id))
    total=q.count();offset=(pagina-1)*limite
    rows=q.order_by(models.PendenciaRevisao.atualizado_em.desc(),models.PendenciaRevisao.id.desc()).offset(offset).limit(limite).all() if offset<total else []
    return ListaPendencias(itens=[public(i,a) for i,a in rows],total=total,pagina=pagina,limite=limite)


@router.post("",response_model=PendenciaPublica,status_code=201)
def criar(dados:CriarPendencia,request:Request,usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    assessment=db.query(models.Diagnostico).filter_by(id=dados.avaliacao_id,usuario_id=usuario.id).first()
    if not assessment:raise HTTPException(404,detail="Avaliação não encontrada.")
    item=models.PendenciaRevisao(usuario_id=usuario.id,avaliacao_id=assessment.id,categoria=dados.categoria,estado="pendente",observacao=dados.observacao)
    db.add(item)
    try:
        db.flush();registrar_evento(db,usuario,item,"criacao");db.commit()
    except IntegrityError:
        db.rollback();raise HTTPException(409,detail="Já existe uma marcação nesta categoria para a avaliação. Consulte ou reabra a existente.") from None
    db.refresh(item)
    registrar_auditoria(db,usuario=usuario,request=request,acao=AcaoAuditoria.CRIAR_REVISAO,sucesso=True,
        paciente_id=assessment.paciente_id,paciente_nome=assessment.paciente_nome,detalhe=f"Categoria: {item.categoria}; estado: pendente.")
    return public(item,assessment)


@router.patch("/{ident}",response_model=PendenciaPublica)
def mudar_estado(ident:str,dados:EstadoPendencia,request:Request,usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    row=query_local(db,usuario).filter(models.PendenciaRevisao.id==ident).first()
    if not row:raise HTTPException(404,detail="Marcação não encontrada.")
    item,assessment=row;anterior=item.estado
    if dados.estado not in TRANSICOES.get(anterior,set()):raise HTTPException(409,detail="Mudança de estado não permitida.")
    now=models.agora();values={"estado":dados.estado,"atualizado_em":now}
    if dados.estado=="pendente":values.update(revisado_em=None,resolvido_em=None)
    elif dados.estado=="revisado":values.update(revisado_em=now,resolvido_em=None)
    else:values.update(resolvido_em=now)
    count=db.query(models.PendenciaRevisao).filter_by(id=ident,usuario_id=usuario.id,estado=anterior).update(values)
    if not count:db.rollback();raise HTTPException(409,detail="A marcação mudou. Atualize a lista.")
    db.refresh(item);registrar_evento(db,usuario,item,"transicao",anterior);db.commit();db.refresh(item)
    registrar_auditoria(db,usuario=usuario,request=request,acao=AcaoAuditoria.ATUALIZAR_REVISAO,sucesso=True,
        paciente_id=assessment.paciente_id,paciente_nome=assessment.paciente_nome,detalhe=f"Categoria: {item.categoria}; estado: {anterior} → {dados.estado}.")
    return public(item,assessment)


@router.get("/{ident}/eventos",response_model=list[EventoPublico])
def eventos(ident:str,antes_de: Optional[int]=Query(None,ge=1),limite:int=Query(100,ge=1,le=100),usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    row=query_local(db,usuario).filter(models.PendenciaRevisao.id==ident).first()
    if not row:raise HTTPException(404,detail="Marcação não encontrada.")
    query=db.query(models.EventoRevisao).filter_by(pendencia_id=ident)
    if antes_de is not None:query=query.filter(models.EventoRevisao.id<antes_de)
    rows=query.order_by(models.EventoRevisao.id.desc()).limit(limite).all()
    return [EventoPublico(id=e.id,acao=e.acao,anterior=e.anterior,estado=e.estado,turno_id=e.turno_id,registrado_em=utc(e.registrado_em)) for e in rows]


@router.get("/turnos")
def turnos(usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    rows=db.query(models.Turno).filter_by(usuario_id=usuario.id).order_by(models.Turno.id.desc()).limit(100).all()
    return [dict(id=t.id,inicio=utc(t.inicio),fim=utc(t.fim)) for t in rows]
