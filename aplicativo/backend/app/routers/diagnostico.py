# -*- coding: utf-8 -*-
"""Endpoints de execução de diagnóstico e consulta de histórico."""
import json
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app import models, schemas
from app.audit import AcaoAuditoria, registrar_auditoria
from app.database import get_db
from app.deps import obter_perfil_local
from app.engine import engine, conceito
from app.proveniencia24 import registrar_proveniencia
from app.documentacao24 import resumo_documental
from app.mapa_corporal import sintomas_das_regioes
from app.pdf_export import gerar_pdf_diagnostico, gerar_png_mapa_corporal
from app.utils import nome_arquivo_seguro

router = APIRouter(prefix="/diagnostico", tags=["Diagnóstico"])


def _utc(valor):
    return valor.replace(tzinfo=timezone.utc) if valor.tzinfo is None else valor.astimezone(timezone.utc)


def _limite_utc(valor):
    if valor.tzinfo is None:
        raise HTTPException(status_code=422, detail="Informe data e hora com fuso horário.")
    return _utc(valor).replace(tzinfo=None)


def _antropometria(dados):
    if dados.peso_kg is None and dados.altura_cm is None:
        return None
    imc = None
    if dados.peso_kg is not None and dados.altura_cm is not None:
        imc = float((Decimal(str(dados.peso_kg)) / (Decimal(str(dados.altura_cm)) / 100) ** 2).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    return {"peso_kg": dados.peso_kg, "altura_cm": dados.altura_cm, "imc": imc}


def _registro_clinico(dados, confirmados):
    selecionados, vistos, itens = set(confirmados), set(), []
    for detalhe in dados.caracterizacao_sintomas:
        nome = detalhe.sintoma.strip()
        if nome not in selecionados or nome in vistos:
            raise HTTPException(status_code=422, detail="Caracterize apenas sintomas selecionados, sem duplicidades.")
        vistos.add(nome)
        item = detalhe.model_dump(exclude_none=True)
        item["sintoma"] = nome
        if len(item) > 1:
            itens.append(item)
    contexto = dados.contexto_clinico.model_dump(exclude_none=True) if dados.contexto_clinico else None
    negados = sorted({s.strip().lower() for s in dados.sintomas_negados})
    catalogo = set(engine.sintomas_fisicos) | set(engine.sintomas_mentais)
    if set(negados) - catalogo or {conceito(s) for s in negados} & {conceito(s) for s in confirmados}:
        raise HTTPException(status_code=422, detail="Use sintomas negados do catálogo que não estejam entre os presentes.")
    return {"temperatura_c": dados.temperatura_c, "caracterizacao_sintomas": itens, "contexto_clinico": contexto or None, "sintomas_negados": negados}


@router.post("/sugestoes-mapa", response_model=List[str])
def sugerir_sintomas(regioes: List[schemas.RegiaoCorporal]):
    return sintomas_das_regioes([r.model_dump() for r in regioes])


@router.post("/executar", response_model=schemas.DiagnosticoResultado)
def executar_diagnostico(
    dados: schemas.DiagnosticoExecutar,
    usuario_atual: models.Usuario = Depends(obter_perfil_local),
    db: Session = Depends(get_db),
):
    """Avalia os sintomas informados (checklist + Mapa Corporal Interativo)
    contra a base de doenças e grava o resultado no histórico do paciente
    (sempre vinculado ao usuário autenticado)."""
    paciente = (
        db.query(models.Paciente)
        .filter(models.Paciente.id == dados.paciente_id, models.Paciente.usuario_id == usuario_atual.id)
        .first()
    )
    if not paciente:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paciente não encontrado.")

    mapa_corporal_dicts = [r.model_dump(mode="json") for r in (dados.mapa_corporal or [])]
    sintomas_confirmados = sorted({s.strip() for s in dados.sintomas if s.strip()})
    if not sintomas_confirmados and not mapa_corporal_dicts and dados.temperatura_c is None and dados.glicemia is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selecione ao menos um sintoma ou marque uma região no mapa corporal.",
        )

    resultados = engine.avaliar(sintomas_confirmados) if sintomas_confirmados else []
    medidas = _antropometria(dados)
    from app.utils import idade_medida
    clinico = _registro_clinico(dados, sintomas_confirmados)
    if sintomas_confirmados:
        clinico["uso_sintomas"] = engine.explicar_uso(sintomas_confirmados, resultados)
        clinico["uso_sintomas"]["proveniencia"] = registrar_proveniencia(sintomas_confirmados, clinico["sintomas_negados"], resultados)
        clinico["uso_sintomas"]["resumo_documental"] = resumo_documental(dados, clinico, medidas, mapa_corporal_dicts)
    clinico["idade_no_atendimento"] = idade_medida(paciente.data_nascimento)[1]
    if dados.glicemia:
        clinico["glicemia"]=dados.glicemia.model_dump(mode="json")

    registro = models.Diagnostico(
        usuario_id=usuario_atual.id,
        paciente_id=paciente.id,
        paciente_nome=paciente.nome,
        sintomas_selecionados=json.dumps(sintomas_confirmados, ensure_ascii=False),
        resultados=json.dumps(resultados, ensure_ascii=False),
        top_resultado=resultados[0]["doenca"] if resultados else None,
        top_porcentagem=resultados[0]["porcentagem"] if resultados else None,
        mapa_corporal=json.dumps(mapa_corporal_dicts, ensure_ascii=False) if mapa_corporal_dicts else None,
        antropometria=json.dumps(medidas) if medidas else None,
        registro_clinico=json.dumps(clinico, ensure_ascii=False) if any(clinico.values()) else None,
    )
    db.add(registro)
    db.commit()
    db.refresh(registro)

    return schemas.DiagnosticoResultado(
        id=registro.id,
        paciente_id=paciente.id,
        paciente_nome=paciente.nome,
        sintomas_selecionados=sintomas_confirmados,
        mapa_corporal=dados.mapa_corporal or [],
        resultados=resultados,
        data_hora=_utc(registro.data_hora),
        antropometria=medidas,
        **clinico,
    )


@router.get("/antropometria/{paciente_id}", response_model=List[schemas.AntropometriaHistoricoItem])
def historico_antropometria(paciente_id: str, request: Request,
                            usuario_atual: models.Usuario = Depends(obter_perfil_local),
                            db: Session = Depends(get_db)):
    paciente = db.query(models.Paciente).filter(models.Paciente.id == paciente_id, models.Paciente.usuario_id == usuario_atual.id).first()
    if not paciente:
        registrar_auditoria(db, usuario=usuario_atual, request=request, acao=AcaoAuditoria.VISUALIZAR,
                            sucesso=False, paciente_id=paciente_id, detalhe="Histórico antropométrico indisponível.")
        raise HTTPException(status_code=404, detail="Paciente não encontrado.")
    registros = db.query(models.Diagnostico).filter(models.Diagnostico.usuario_id == usuario_atual.id,
        models.Diagnostico.paciente_id == paciente_id, models.Diagnostico.antropometria.is_not(None)).order_by(
        models.Diagnostico.data_hora.desc(), models.Diagnostico.id.desc()).limit(50).all()
    resposta = [schemas.AntropometriaHistoricoItem(id=r.id, data_hora=_utc(r.data_hora),
                antropometria=json.loads(r.antropometria)) for r in registros]
    registrar_auditoria(db, usuario=usuario_atual, request=request, acao=AcaoAuditoria.VISUALIZAR,
                        sucesso=True, paciente_id=paciente.id, paciente_nome=paciente.nome,
                        detalhe="Consulta do histórico antropométrico.")
    return resposta


@router.get("/medicoes/{paciente_id}")
def medicoes(paciente_id: str, request: Request, usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    paciente = db.query(models.Paciente).filter_by(id=paciente_id, usuario_id=usuario.id).first()
    if not paciente:
        registrar_auditoria(db, usuario=usuario, request=request, acao=AcaoAuditoria.VISUALIZAR,
                            sucesso=False, paciente_id=paciente_id, detalhe="Medições indisponíveis.")
        raise HTTPException(404, detail="Paciente não encontrado.")
    campos = db.query(models.Diagnostico.id, models.Diagnostico.data_hora, models.Diagnostico.registro_clinico)
    registros = campos.filter(models.Diagnostico.paciente_id==paciente_id, models.Diagnostico.usuario_id==usuario.id,
                              models.Diagnostico.registro_clinico.is_not(None))
    itens = []
    for ident, horario, conteudo in registros.yield_per(100):
        ficha = json.loads(conteudo)
        if ficha.get("temperatura_c") is not None:
            itens.append(dict(id=ident, tipo="Temperatura", valor=ficha["temperatura_c"], horario=_utc(horario)))
        glicemia = ficha.get("glicemia")
        if glicemia:
            itens.append(dict(id=ident, tipo="Glicemia", valor=glicemia["valor"], contexto=glicemia["contexto"],
                              metodo=glicemia["tipo"], horario=_utc(datetime.fromisoformat(glicemia["horario"]))))
    registrar_auditoria(db, usuario=usuario, request=request, acao=AcaoAuditoria.VISUALIZAR,
                        sucesso=True, paciente_id=paciente_id, detalhe="Histórico de temperatura e glicemia.")
    return sorted(itens, key=lambda item:(item["horario"], item["id"]), reverse=True)


def _snapshot_continuidade(registro):
    clinico = json.loads(registro.registro_clinico) if registro.registro_clinico else {}
    return schemas.AvaliacaoContinuity(
        id=registro.id, data_hora=_utc(registro.data_hora),
        sintomas=json.loads(registro.sintomas_selecionados),
        sintomas_negados=clinico.get("sintomas_negados", []),
        regioes_mapa_corporal=len(json.loads(registro.mapa_corporal)) if registro.mapa_corporal else 0,
        antropometria=json.loads(registro.antropometria) if registro.antropometria else None,
        temperatura_c=clinico.get("temperatura_c"), glicemia=clinico.get("glicemia"),
    )


def _consulta_continuidade(db, usuario, paciente_id):
    paciente = db.query(models.Paciente).filter_by(id=paciente_id, usuario_id=usuario.id).first()
    if not paciente:
        raise HTTPException(404, detail="Paciente não encontrado.")
    query = db.query(models.Diagnostico).filter_by(paciente_id=paciente.id, usuario_id=usuario.id)
    return paciente, query


@router.get("/continuidade/{paciente_id}", response_model=schemas.ContinuidadePaciente)
def continuidade(paciente_id: str, request: Request, pagina: int = Query(1, ge=1),
                 limite: int = Query(20, ge=1, le=50), inicio: datetime = Query(None),
                 fim: datetime = Query(None), usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    paciente, query = _consulta_continuidade(db, usuario, paciente_id)
    if inicio and fim and _limite_utc(inicio) >= _limite_utc(fim):
        raise HTTPException(422, detail="O início deve ser anterior ao fim.")
    if inicio:
        query = query.filter(models.Diagnostico.data_hora >= _limite_utc(inicio))
    if fim:
        query = query.filter(models.Diagnostico.data_hora < _limite_utc(fim))
    total = query.count()
    ordenado = query.order_by(models.Diagnostico.data_hora.desc(), models.Diagnostico.id.desc())
    registros = ordenado.offset((pagina - 1) * limite).limit(limite).all() if (pagina-1)*limite < total else []
    # Contagens documentais por avaliação, sem inferir presença quando não houve
    # registro. A janela de recorrência é explícita e limitada a 500 avaliações.
    presentes, negados = Counter(), Counter()
    janela = ordenado.with_entities(models.Diagnostico.sintomas_selecionados, models.Diagnostico.registro_clinico).limit(500).all()
    for sintomas, clinico in janela:
        presentes.update({s.strip().casefold() for s in json.loads(sintomas) if s.strip()})
        ficha = json.loads(clinico) if clinico else {}
        negados.update({s.strip().casefold() for s in ficha.get("sintomas_negados", []) if s.strip()})
    recorrentes = [schemas.SintomaRecorrente(nome=nome, presentes=n, negados=negados[nome])
                   for nome,n in sorted(presentes.items(), key=lambda item:(-item[1],item[0])) if n>=2]
    registrar_auditoria(db, usuario=usuario, request=request, acao=AcaoAuditoria.VISUALIZAR,
                       sucesso=True, paciente_id=paciente.id, paciente_nome=paciente.nome,
                       detalhe="Consulta da linha do tempo longitudinal.")
    return schemas.ContinuidadePaciente(itens=[_snapshot_continuidade(r) for r in registros], total=total,
                                       pagina=pagina, limite=limite, amostra_recorrencia=len(janela), recorrentes=recorrentes)


@router.get("/continuidade/{paciente_id}/comparacao", response_model=schemas.ComparacaoAvaliacoes)
def comparar_avaliacoes(paciente_id: str, primeira: str, segunda: str, request: Request,
                      usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    paciente, query = _consulta_continuidade(db, usuario, paciente_id)
    if primeira == segunda:
        raise HTTPException(422, detail="Selecione duas avaliações diferentes.")
    registros = {r.id:r for r in query.filter(models.Diagnostico.id.in_([primeira, segunda])).all()}
    if primeira not in registros or segunda not in registros:
        raise HTTPException(404, detail="Avaliação não encontrada para este paciente.")
    registrar_auditoria(db, usuario=usuario, request=request, acao=AcaoAuditoria.VISUALIZAR,
                       sucesso=True, paciente_id=paciente.id, paciente_nome=paciente.nome,
                       detalhe="Comparação documental de avaliações salvas.")
    return schemas.ComparacaoAvaliacoes(primeira=_snapshot_continuidade(registros[primeira]), segunda=_snapshot_continuidade(registros[segunda]))


_GRUPOS_CONTEXTO = {
    "alergias": ("alergias",),
    "medicamentos": ("medicamentos_em_uso",),
    "antecedentes": ("condicoes_preexistentes", "historico_familiar", "cirurgias_anteriores", "historico_lesoes"),
    "exposicoes_habitos": ("exposicoes", "habitos"),
    "anotacoes": ("observacoes",),
}
_TODOS_CAMPOS = tuple(campo for grupo in _GRUPOS_CONTEXTO.values() for campo in grupo)


@router.get("/continuidade/{paciente_id}/contexto", response_model=schemas.HistoricoContextoPaciente)
def historico_contexto(paciente_id: str, request: Request,
                      categoria: schemas.CategoriaContexto = Query("todas"), pagina: int = Query(1, ge=1),
                      limite: int = Query(20, ge=1, le=50), inicio: datetime = Query(None),
                      fim: datetime = Query(None), usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    """Projeção documental dos campos já salvos, sem inferir estado clínico atual.

    A janela é explícita (até 500 avaliações recentes do período). Valores
    ausentes não viram declarações negativas e o texto original é preservado.
    """
    paciente, query = _consulta_continuidade(db, usuario, paciente_id)
    if inicio and fim and _limite_utc(inicio) >= _limite_utc(fim):
        raise HTTPException(422, detail="O início deve ser anterior ao fim.")
    if inicio:
        query = query.filter(models.Diagnostico.data_hora >= _limite_utc(inicio))
    if fim:
        query = query.filter(models.Diagnostico.data_hora < _limite_utc(fim))
    total = query.count()
    registros = query.with_entities(models.Diagnostico.id, models.Diagnostico.data_hora,
                                   models.Diagnostico.registro_clinico).order_by(
        models.Diagnostico.data_hora.desc(), models.Diagnostico.id.desc()).limit(500).all()
    campos = _TODOS_CAMPOS if categoria == "todas" else _GRUPOS_CONTEXTO[categoria]
    itens = []
    for ident, horario, conteudo in registros:
        clinico = json.loads(conteudo) if conteudo else {}
        contexto = clinico.get("contexto_clinico") or {}
        declaracoes = [schemas.DeclaracaoContexto(campo=campo, texto=contexto[campo])
                       for campo in campos if isinstance(contexto.get(campo), str) and contexto[campo].strip()]
        if declaracoes:
            itens.append(schemas.ContextoHistoricoItem(avaliacao_id=ident, data_hora=_utc(horario), campos=declaracoes))
    offset = (pagina-1)*limite
    registrar_auditoria(db, usuario=usuario, request=request, acao=AcaoAuditoria.VISUALIZAR,
                       sucesso=True, paciente_id=paciente.id, paciente_nome=paciente.nome,
                       detalhe="Consulta do histórico documental do contexto clínico.")
    return schemas.HistoricoContextoPaciente(itens=itens[offset:offset+limite], categoria=categoria,
                                            total_avaliacoes=total, avaliadas=len(registros), total_com_registro=len(itens),
                                            pagina=pagina, limite=limite)


@router.get("/historico", response_model=List[schemas.DiagnosticoHistoricoItem])
def listar_historico(
    paciente_id: str = Query(None, description="Filtra histórico de um paciente específico"),
    limite: int = Query(100, ge=1, le=500),
    inicio: datetime = Query(None),
    fim: datetime = Query(None),
    mapa: bool = Query(None),
    usuario_atual: models.Usuario = Depends(obter_perfil_local),
    db: Session = Depends(get_db),
):
    """Lista o histórico de diagnósticos do usuário autenticado (mais recentes primeiro)."""
    query = db.query(models.Diagnostico).filter(models.Diagnostico.usuario_id == usuario_atual.id)
    if paciente_id:
        query = query.filter(models.Diagnostico.paciente_id == paciente_id)
    if inicio and fim and _limite_utc(inicio) >= _limite_utc(fim):
        raise HTTPException(status_code=422, detail="O início deve ser anterior ao fim.")
    if inicio:
        query = query.filter(models.Diagnostico.data_hora >= _limite_utc(inicio))
    if fim:
        query = query.filter(models.Diagnostico.data_hora < _limite_utc(fim))
    if mapa is not None:
        query = query.filter(models.Diagnostico.mapa_corporal.is_not(None) if mapa else models.Diagnostico.mapa_corporal.is_(None))
    registros = query.order_by(models.Diagnostico.data_hora.desc()).limit(limite).all()

    return [
        schemas.DiagnosticoHistoricoItem(
            id=r.id,
            paciente_id=r.paciente_id,
            paciente_nome=r.paciente_nome,
            top_resultado=r.top_resultado,
            top_porcentagem=r.top_porcentagem,
            data_hora=_utc(r.data_hora),
            regioes_mapa_corporal=len(json.loads(r.mapa_corporal)) if r.mapa_corporal else 0,
        )
        for r in registros
    ]


@router.get("/historico/{diagnostico_id}", response_model=schemas.DiagnosticoResultado)
def obter_diagnostico(
    diagnostico_id: str,
    request: Request,
    usuario_atual: models.Usuario = Depends(obter_perfil_local),
    db: Session = Depends(get_db),
):
    """Retorna o detalhe completo (todos os resultados) de um diagnóstico do histórico."""
    registro = (
        db.query(models.Diagnostico)
        .filter(models.Diagnostico.id == diagnostico_id, models.Diagnostico.usuario_id == usuario_atual.id)
        .first()
    )
    if not registro:
        registrar_auditoria(
            db, usuario=usuario_atual, request=request, acao=AcaoAuditoria.VISUALIZAR_DIAGNOSTICO,
            sucesso=False, detalhe="Diagnóstico não encontrado ou não pertencente ao usuário.",
        )
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnóstico não encontrado.")

    registrar_auditoria(
        db, usuario=usuario_atual, request=request, acao=AcaoAuditoria.VISUALIZAR_DIAGNOSTICO, sucesso=True,
        paciente_id=registro.paciente_id, paciente_nome=registro.paciente_nome,
    )
    return schemas.DiagnosticoResultado(
        id=registro.id,
        paciente_id=registro.paciente_id,
        paciente_nome=registro.paciente_nome,
        sintomas_selecionados=json.loads(registro.sintomas_selecionados),
        mapa_corporal=json.loads(registro.mapa_corporal) if registro.mapa_corporal else [],
        resultados=json.loads(registro.resultados),
        data_hora=_utc(registro.data_hora),
        antropometria=json.loads(registro.antropometria) if registro.antropometria else None,
        **(json.loads(registro.registro_clinico) if registro.registro_clinico else {}),
    )


@router.get("/historico/{diagnostico_id}/mapa-corporal.png")
def exportar_mapa_corporal_png(
    diagnostico_id: str,
    request: Request,
    usuario_atual: models.Usuario = Depends(obter_perfil_local),
    db: Session = Depends(get_db),
):
    """Exporta apenas a imagem (PNG) do mapa corporal de um diagnóstico do
    histórico — 'Histórico Visual' (seção 12 da especificação). A imagem é
    gerada dinamicamente a partir das regiões salvas, não é um arquivo fixo."""
    registro = (
        db.query(models.Diagnostico)
        .filter(models.Diagnostico.id == diagnostico_id, models.Diagnostico.usuario_id == usuario_atual.id)
        .first()
    )
    if not registro:
        registrar_auditoria(
            db, usuario=usuario_atual, request=request, acao=AcaoAuditoria.BAIXAR_MAPA_CORPORAL,
            sucesso=False, detalhe="Diagnóstico não encontrado ou não pertencente ao usuário.",
        )
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnóstico não encontrado.")
    if not registro.mapa_corporal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Este diagnóstico não possui mapa corporal.")

    try:
        png_bytes = gerar_png_mapa_corporal(json.loads(registro.mapa_corporal))
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))

    nome_arquivo = nome_arquivo_seguro(f"mapa_corporal_{registro.paciente_nome}", extensao="png")

    registrar_auditoria(
        db, usuario=usuario_atual, request=request, acao=AcaoAuditoria.BAIXAR_MAPA_CORPORAL, sucesso=True,
        paciente_id=registro.paciente_id, paciente_nome=registro.paciente_nome,
    )
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={"Content-Disposition": f'attachment; filename="{nome_arquivo}"'},
    )


@router.get("/historico/{diagnostico_id}/pdf")
def exportar_diagnostico_pdf(
    diagnostico_id: str,
    request: Request,
    usuario_atual: models.Usuario = Depends(obter_perfil_local),
    db: Session = Depends(get_db),
):
    """Gera e retorna o laudo em PDF de um diagnóstico do histórico, incluindo
    a imagem dinâmica do mapa corporal quando o diagnóstico possuir regiões marcadas."""
    registro = (
        db.query(models.Diagnostico)
        .filter(models.Diagnostico.id == diagnostico_id, models.Diagnostico.usuario_id == usuario_atual.id)
        .first()
    )
    if not registro:
        registrar_auditoria(
            db, usuario=usuario_atual, request=request, acao=AcaoAuditoria.EXPORTAR_PDF_DIAGNOSTICO,
            sucesso=False, detalhe="Diagnóstico não encontrado ou não pertencente ao usuário.",
        )
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnóstico não encontrado.")

    pdf_bytes = gerar_pdf_diagnostico(
        paciente_nome=registro.paciente_nome,
        sintomas=json.loads(registro.sintomas_selecionados),
        resultados=json.loads(registro.resultados),
        data_hora=_utc(registro.data_hora).astimezone(),
        mapa_corporal=json.loads(registro.mapa_corporal) if registro.mapa_corporal else None,
        antropometria=json.loads(registro.antropometria) if registro.antropometria else None,
        registro_clinico=json.loads(registro.registro_clinico) if registro.registro_clinico else None,
    )

    nome_arquivo = nome_arquivo_seguro(f"diagnostico_{registro.paciente_nome}")

    registrar_auditoria(
        db, usuario=usuario_atual, request=request, acao=AcaoAuditoria.EXPORTAR_PDF_DIAGNOSTICO, sucesso=True,
        paciente_id=registro.paciente_id, paciente_nome=registro.paciente_nome,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{nome_arquivo}"'},
    )
