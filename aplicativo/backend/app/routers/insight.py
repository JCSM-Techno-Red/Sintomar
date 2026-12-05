"""Administrative activity counts only, not clinical interpretation."""
from datetime import datetime,timedelta,timezone
import csv,io
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException
from fastapi.responses import Response
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table
from reportlab.lib.styles import getSampleStyleSheet
from sqlalchemy import func
from sqlalchemy.orm import Session
from app import models
from app.database import get_db
from app.deps import obter_perfil_local

router=APIRouter(prefix='/insight',tags=['Atividade de registros'])

@router.get('/atividade')
def atividade(dias:Literal['7','30','90']='30',usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    n=int(dias);now=datetime.now(timezone.utc);start=now.replace(hour=0,minute=0,second=0,microsecond=0)-timedelta(days=n-1)
    a=models.Diagnostico;m=models.PendenciaRevisao
    def counts(model,column):
        day=func.date(column)
        q=db.query(day,func.count(model.id)).filter(model.usuario_id==usuario.id,column>=start.replace(tzinfo=None),column<=now.replace(tzinfo=None)).group_by(day)
        return {str(k):v for k,v in q.all()}
    assessments=counts(a,a.data_hora);markers=counts(m,m.criado_em)
    rows=[]
    for i in range(n):
        day=(start+timedelta(days=i)).date().isoformat()
        rows.append(dict(data=day,avaliacoes=assessments.get(day,0),marcacoes_criadas=markers.get(day,0)))
    return dict(dias=n,inicio=start,fim=now,total_avaliacoes=sum(r['avaliacoes'] for r in rows),total_marcacoes_criadas=sum(r['marcacoes_criadas'] for r in rows),dias_atividade=rows)


@router.get('/exportar')
def exportar(formato:Literal['pdf','csv'],confirmacao:bool=False,dias:Literal['7','30','90']='30',usuario=Depends(obter_perfil_local),db:Session=Depends(get_db)):
    if not confirmacao:raise HTTPException(422,'Confirme a exportação do resumo administrativo.')
    result=atividade(dias,usuario,db)
    def minimizado(n):return '1–4 (suprimido)' if 0<n<5 else str(n)
    rows=[['Indicador','Valor'],['Período UTC',str(result['dias'])+' dias corridos (hoje parcial)'],['Início',result['inicio'].isoformat()],['Fim da consulta',result['fim'].isoformat()],['Avaliações registradas',minimizado(result['total_avaliacoes'])],['Marcações criadas',minimizado(result['total_marcacoes_criadas'])]]
    disclaimer='Resumo administrativo, sem dados individuais. Valores de 1 a 4 foram suprimidos; isso não garante anonimização.'
    headers={'Cache-Control':'no-store','Content-Disposition':f'attachment; filename="sintomar-atividade-{dias}dias.{formato}"'}
    if formato=='csv':
        stream=io.StringIO(newline='');writer=csv.writer(stream,delimiter=';');writer.writerows(rows);writer.writerow(['Limites',disclaimer]);return Response(stream.getvalue().encode('utf-8-sig'),media_type='text/csv; charset=utf-8',headers=headers)
    stream=io.BytesIO();styles=getSampleStyleSheet();table=Table(rows,colWidths=[180,290]);SimpleDocTemplate(stream).build([Paragraph('Sintomar · Atividade de registros',styles['Title']),Spacer(1,12),table,Spacer(1,12),Paragraph(disclaimer,styles['Normal'])]);return Response(stream.getvalue(),media_type='application/pdf',headers=headers)
