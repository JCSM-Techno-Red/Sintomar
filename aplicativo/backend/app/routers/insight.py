"""Administrative activity counts only, not clinical interpretation."""
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo,ZoneInfoNotFoundError
import csv,io
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException,Query
from fastapi.responses import Response
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table
from reportlab.lib.styles import getSampleStyleSheet
from sqlalchemy import func
from sqlalchemy.orm import Session
from app import models
from app.database import get_db
from app.deps import obter_perfil_local

router=APIRouter(prefix='/insight',tags=['Atividade de registros'])

def calcular_atividade(dias,usuario,db,fuso='UTC'):
    n=int(dias);now=datetime.now(timezone.utc);start=now.replace(hour=0,minute=0,second=0,microsecond=0)-timedelta(days=n-1)
    a=models.Diagnostico;m=models.PendenciaRevisao
    if n==1:
        try:zone=ZoneInfo(fuso)
        except (ZoneInfoNotFoundError,ValueError):raise HTTPException(422,'Fuso horário local inválido.') from None
        local_now=now.astimezone(zone);local_start=local_now.replace(hour=0,minute=0,second=0,microsecond=0)
        utc_start=local_start.astimezone(timezone.utc).replace(tzinfo=None);utc_end=now.replace(tzinfo=None)
        def total(model,column):return db.query(func.count(model.id)).filter(model.usuario_id==usuario.id,column>=utc_start,column<=utc_end).scalar() or 0
        assessments=total(a,a.data_hora);markers=total(m,m.criado_em)
        return dict(dias=1,fuso=fuso,inicio=local_start,fim=local_now,total_avaliacoes=assessments,total_marcacoes_criadas=markers,dias_atividade=[dict(data=local_now.date().isoformat(),avaliacoes=assessments,marcacoes_criadas=markers)])
    def counts(model,column):
        day=func.date(column)
        q=db.query(day,func.count(model.id)).filter(model.usuario_id==usuario.id,column>=start.replace(tzinfo=None),column<=now.replace(tzinfo=None)).group_by(day)
        return {str(k):v for k,v in q.all()}
    assessments=counts(a,a.data_hora);markers=counts(m,m.criado_em)
    rows=[]
    for i in range(n):
        day=(start+timedelta(days=i)).date().isoformat()
        rows.append(dict(data=day,avaliacoes=assessments.get(day,0),marcacoes_criadas=markers.get(day,0)))
    return dict(dias=n,fuso='UTC',inicio=start,fim=now,total_avaliacoes=sum(r['avaliacoes'] for r in rows),total_marcacoes_criadas=sum(r['marcacoes_criadas'] for r in rows),dias_atividade=rows)


@router.get('/atividade')
def atividade(dias:Literal['1','7','30','90']='30',fuso:str=Query('UTC',max_length=80),usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    return calcular_atividade(dias,usuario,db,fuso)


@router.get('/exportar')
def exportar(formato:Literal['pdf','csv'],confirmacao:bool=False,dias:Literal['1','7','30','90']='30',fuso:str=Query('UTC',max_length=80),usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    if not confirmacao:raise HTTPException(422,'Confirme a exportação do resumo administrativo.')
    result=calcular_atividade(dias,usuario,db,fuso)
    def minimizado(n):return '1–4 (suprimido)' if 0<n<5 else str(n)
    period_rows=[['Período local','Hoje (dia parcial)'],['Fuso horário',result['fuso']]] if result['dias']==1 else [['Período UTC',str(result['dias'])+' dias corridos (hoje parcial)']]
    rows=[['Indicador','Valor'],*period_rows,['Início',result['inicio'].isoformat()],['Fim da consulta',result['fim'].isoformat()],['Avaliações registradas',minimizado(result['total_avaliacoes'])],['Marcações criadas',minimizado(result['total_marcacoes_criadas'])]]
    disclaimer='Resumo administrativo, sem dados individuais. Valores de 1 a 4 foram suprimidos; isso não garante anonimização.'
    headers={'Cache-Control':'no-store','Content-Disposition':f'attachment; filename="sintomar-atividade-{dias}dias.{formato}"'}
    if formato=='csv':
        stream=io.StringIO(newline='');writer=csv.writer(stream,delimiter=';');writer.writerows(rows);writer.writerow(['Limites',disclaimer]);return Response(stream.getvalue().encode('utf-8-sig'),media_type='text/csv; charset=utf-8',headers=headers)
    stream=io.BytesIO();styles=getSampleStyleSheet();table=Table(rows,colWidths=[180,290]);SimpleDocTemplate(stream).build([Paragraph('Sintomar · Atividade de registros',styles['Title']),Spacer(1,12),table,Spacer(1,12),Paragraph(disclaimer,styles['Normal'])]);return Response(stream.getvalue(),media_type='application/pdf',headers=headers)
