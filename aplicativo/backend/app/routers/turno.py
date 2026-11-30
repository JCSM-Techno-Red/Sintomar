"""Relatório agregado de avaliações no intervalo selecionado, sem identificadores."""
from app.utils import inicial
import csv
import io
import json
from collections import Counter
from datetime import datetime, timezone, timedelta
from typing import Literal
from xml.sax.saxutils import escape

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from app import models
from app.database import get_db
from app.deps import obter_perfil_local
from app.engine import engine

router = APIRouter(prefix="/turno", tags=["Relatório de turno"])


def resumo(inicio, fim, usuario, db, limitar_periodo=True):
    if inicio.tzinfo is None or fim.tzinfo is None:
        raise HTTPException(422, "Informe início e fim com fuso horário.")
    inicio, fim = inicio.astimezone(timezone.utc), fim.astimezone(timezone.utc)
    if fim <= inicio or (limitar_periodo and fim - inicio > timedelta(days=31)):
        raise HTTPException(422, "Selecione um período válido de até 31 dias.")
    q = db.query(models.Diagnostico).filter(
        models.Diagnostico.usuario_id == usuario.id,
        models.Diagnostico.data_hora >= inicio.replace(tzinfo=None),
        models.Diagnostico.data_hora < fim.replace(tzinfo=None),
    )
    pacientes, sintomas, hipoteses = set(), Counter(), Counter()
    catalogo = set(engine.sintomas_fisicos) | set(engine.sintomas_mentais)
    total = mapas = medidas = sem_hipotese = 0
    for item in q.yield_per(200):
        total += 1
        pacientes.add(item.paciente_id)
        # Exclui texto livre/legado fora do catálogo de um relatório compartilhável.
        sintomas.update(set(json.loads(item.sintomas_selecionados)) & catalogo)
        if item.top_resultado:
            hipoteses[item.top_resultado] += 1
        else:
            sem_hipotese += 1
        mapas += bool(item.mapa_corporal)
        medidas += bool(item.antropometria)
    return dict(inicio=inicio.isoformat(), fim=fim.isoformat(), avaliacoes=total,
                pacientes_distintos=len(pacientes), com_mapa=mapas, com_antropometria=medidas,
                sem_hipotese=sem_hipotese,
                sintomas=[{"nome": k, "total": v} for k,v in sorted(sintomas.items(),key=lambda kv:(-kv[1],kv[0]))[:10]],
                hipoteses=[{"nome": k, "total": v} for k,v in sorted(hipoteses.items(),key=lambda kv:(-kv[1],kv[0]))[:10]])


@router.get("/resumo")
def consultar(inicio: datetime, fim: datetime, usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    return resumo(inicio, fim, usuario, db)


def indicadores(dados):
    return [("Avaliações registradas", dados["avaliacoes"]),
            ("Pacientes distintos avaliados", dados["pacientes_distintos"]),
            ("Avaliações com mapa corporal", dados["com_mapa"]),
            ("Avaliações com antropometria", dados["com_antropometria"]),
            ("Avaliações sem hipótese principal", dados["sem_hipotese"])]


@router.get("/exportar")
def exportar(inicio: datetime, fim: datetime, formato: Literal["pdf", "csv"],
             usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    return renderizar(inicio, fim, formato, resumo(inicio, fim, usuario, db))

@router.get("/registros/{ident}/exportar")
def relatorio_encerrado(ident:int, formato:Literal["pdf","csv"], usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    turno=db.query(models.Turno).filter_by(id=ident,usuario_id=usuario.id).one_or_none()
    if not turno or not turno.fim:
        raise HTTPException(404,"Turno encerrado não encontrado.")
    inicio=turno.inicio.replace(tzinfo=timezone.utc)
    fim=turno.fim.replace(tzinfo=timezone.utc)
    return renderizar(inicio,fim,formato,resumo(inicio,fim,usuario,db,limitar_periodo=False))

def renderizar(inicio,fim,formato,dados):
    nome = f"sintomar-relatorio-turno-{inicio.date().isoformat()}.{formato}"
    headers = {"Content-Disposition": f'attachment; filename="{nome}"', "Cache-Control": "no-store"}
    if formato == "csv":
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, delimiter=";")
        writer.writerow(["Seção", "Indicador", "Valor"])
        writer.writerow(["Período", "Início informado (inclusivo)", inicio.isoformat()])
        writer.writerow(["Período", "Fim informado (exclusivo)", fim.isoformat()])
        writer.writerows(["Resumo", k, v] for k,v in indicadores(dados))
        for secao, chave in [("Sintomas registrados", "sintomas"), ("Hipóteses principais (não confirmadas)", "hipoteses")]:
            for item in dados[chave]:
                label = inicial(item["nome"])
                if label.lstrip().startswith(("=", "+", "-", "@")):
                    label = "'" + label
                writer.writerow([secao, label, item["total"]])
        return Response(buffer.getvalue().encode("utf-8-sig"), media_type="text/csv; charset=utf-8", headers=headers)
    buffer = io.BytesIO()
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#08635e")
    parts = [Paragraph("Sintomar · Relatório de turno", styles["Title"]),
             Paragraph(f"Período: {inicio.strftime('%d/%m/%Y %H:%M (UTC%z)')} até {fim.strftime('%d/%m/%Y %H:%M (UTC%z)')} (fim exclusivo)", styles["Normal"]),
             Spacer(1, 14)]

    def tabela(titulo, linhas):
        parts.append(Paragraph(titulo, styles["Heading2"]))
        rows = [["Indicador", "Total"]] + [[Paragraph(escape(str(k)), styles["Normal"]), str(v)] for k,v in linhas]
        if not linhas:
            rows.append(["Nenhum registro", "0"])
        table = Table(rows, colWidths=[420, 65], repeatRows=1)
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#08635e")),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#eef4f5")]),
            ("VALIGN",(0,0),(-1,-1),"TOP"),("BOTTOMPADDING",(0,0),(-1,-1),8),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#d5e2e6"))]))
        parts.extend([table, Spacer(1,12)])
    tabela("Resumo", indicadores(dados))
    tabela("Sintomas mais registrados", [(inicial(x["nome"]),x["total"]) for x in dados["sintomas"]])
    tabela("Hipóteses principais mais registradas (não confirmadas)", [(inicial(x["nome"]),x["total"]) for x in dados["hipoteses"]])
    parts.append(Paragraph("Dados agregados, sem nomes ou identificadores diretos. As hipóteses resultam do motor de compatibilidade e não são diagnósticos confirmados. Este relatório não inclui atendimentos não salvos.", styles["Normal"]))
    SimpleDocTemplate(buffer, pagesize=A4, leftMargin=50, rightMargin=50).build(parts)
    return Response(buffer.getvalue(), media_type="application/pdf", headers=headers)

from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError

class NotaTurno(BaseModel):
    pendencias: str = Field("", max_length=3000)

@router.get("/registros")
def listar_turnos(usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    registros = db.query(models.Turno).filter_by(usuario_id=usuario.id).order_by(models.Turno.id.desc()).limit(100)
    return [dict(id=r.id, inicio=r.inicio.replace(tzinfo=timezone.utc), fim=r.fim.replace(tzinfo=timezone.utc) if r.fim else None, pendencias=r.pendencias or "") for r in registros]

@router.post("/abrir")
def abrir_turno(usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    r = models.Turno(usuario_id=usuario.id)
    db.add(r)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Já existe um turno aberto.")
    return {"id":r.id}

@router.put("/registros/{ident}/{acao}")
def atualizar_turno(ident:int, acao:Literal["salvar","encerrar"], nota:NotaTurno, usuario=Depends(obter_perfil_local), db: Session=Depends(get_db)):
    valores = {"pendencias":nota.pendencias.strip()}
    if acao=="encerrar":
        valores["fim"]=datetime.now(timezone.utc)
    atualizados=db.query(models.Turno).filter_by(id=ident,usuario_id=usuario.id,fim=None).update(valores)
    if not atualizados:
        raise HTTPException(409,"Turno indisponível ou encerrado.")
    db.commit()
    return {"id":ident}
