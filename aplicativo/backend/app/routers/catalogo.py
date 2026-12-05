# -*- coding: utf-8 -*-
"""Endpoints de catálogo de sintomas/doenças e estatísticas."""
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends

from app import models, schemas
from app.database import get_db
from app.deps import obter_perfil_local
from app.engine import engine
from app.documentacao24 import inventario_documental

router = APIRouter(tags=["Catálogo & Estatísticas"])


@router.get("/sintomas", response_model=schemas.CatalogoSintomas)
def listar_sintomas():
    """Retorna o catálogo completo de sintomas (físicos e mentais), público
    para qualquer usuário autenticado — a base de doenças é compartilhada."""
    return schemas.CatalogoSintomas(
        fisicos=engine.sintomas_fisicos,
        mentais=engine.sintomas_mentais,
    )


@router.get("/estatisticas", response_model=schemas.EstatisticasResumo)
def obter_estatisticas(
    usuario_atual: models.Usuario = Depends(obter_perfil_local),
    db: Session = Depends(get_db),
):
    """Estatísticas combinando dados pessoais do usuário (pacientes, diagnósticos)
    com dados globais da base de conhecimento (doenças, sintomas)."""
    pacientes_total = db.query(models.Paciente).filter(models.Paciente.usuario_id == usuario_atual.id).count()
    pacientes_ativos = (
        db.query(models.Paciente)
        .filter(models.Paciente.usuario_id == usuario_atual.id, models.Paciente.ativo == True)  # noqa: E712
        .count()
    )
    diagnosticos_total = db.query(models.Diagnostico).filter(models.Diagnostico.usuario_id == usuario_atual.id).count()

    doencas_fisicas = sum(1 for d in engine.doencas if d.categoria == "fisica")
    doencas_mentais = sum(1 for d in engine.doencas if d.categoria == "mental")

    return schemas.EstatisticasResumo(
        pacientes_total=pacientes_total,
        pacientes_ativos=pacientes_ativos,
        diagnosticos_total=diagnosticos_total,
        doencas_total=len(engine.doencas),
        doencas_fisicas=doencas_fisicas,
        doencas_mentais=doencas_mentais,
        sintomas_catalogados=len(engine.sintomas_fisicos) + len(engine.sintomas_mentais),
    )

@router.get("/biblioteca", response_model=list[schemas.FichaBiblioteca])
def listar_biblioteca(db: Session = Depends(get_db)):
    return db.query(models.CondicaoReferencia).order_by(models.CondicaoReferencia.nome).all()


@router.get("/biblioteca/documentacao", response_model=schemas.InventarioDocumental)
def documentacao_biblioteca(db: Session = Depends(get_db)):
    rows=db.query(models.CondicaoReferencia.fonte,models.CondicaoReferencia.origem,models.CondicaoReferencia.data_consulta).all()
    return inventario_documental(rows)

@router.get("/biblioteca/acervo")
def consultar_acervo(db: Session = Depends(get_db)):
    sintomas = {nome: [] for nome in engine.sintomas_fisicos + engine.sintomas_mentais}
    for item in db.query(models.ReferenciaMedicamento).order_by(models.ReferenciaMedicamento.principio_ativo):
        if item.sintoma in sintomas:
            sintomas[item.sintoma].append(dict(nome=item.principio_ativo, contexto=item.contexto, fonte=item.fonte))
    return {
        "sintomas": sintomas,
        "condicoes": [{"nome": d.nome, "descricao": d.descricao, "categoria": d.categoria} for d in engine.doencas],
    }
