"""Aggregate documentary inventory and record completeness; no clinical rules."""
import json
from urllib.parse import urlsplit

from app.config import SINTOMAS_JSON_PATH


def inventario_motor():
    with open(SINTOMAS_JSON_PATH,encoding="utf-8") as arquivo:
        dados=json.load(arquivo)
    fichas=[item for grupo in dados.get("doencas",{}).values() for item in grupo]
    chaves={"fonte","fontes","referencia","referencias","referência","referências","source","sources"}
    return {"fichas_motor":len(fichas),"fichas_motor_com_fonte_explicita":sum(
        any(str(k).casefold() in chaves and bool(v) for k,v in item.items()) for item in fichas)}


def _url_documentada(value):
    if not isinstance(value,str) or not value.strip():return False
    try:
        parsed=urlsplit(value.strip())
        return parsed.scheme in {"http","https"} and bool(parsed.hostname)
    except ValueError:return False


def inventario_documental(rows):
    """Only structural checks of stored metadata. No remote verification."""
    total=len(rows)
    com_fonte=sum(bool((r.fonte or "").strip()) for r in rows)
    urls=sum(_url_documentada(r.fonte) for r in rows)
    origens=sum(bool((r.origem or "").strip()) for r in rows)
    datas=[r.data_consulta for r in rows if r.data_consulta is not None]
    completos=sum(_url_documentada(r.fonte) and bool((r.origem or "").strip()) and r.data_consulta is not None for r in rows)
    return {**inventario_motor(),"fichas_biblioteca":total,"biblioteca_com_fonte":com_fonte,
            "biblioteca_com_url":urls,"biblioteca_com_origem":origens,"biblioteca_com_data":len(datas),
            "biblioteca_metadados_completos":completos,"data_declarada_min":min(datas) if datas else None,
            "data_declarada_max":max(datas) if datas else None,"vinculo_motor_verificado":False,"fontes_verificadas_externamente":False}


def resumo_documental(dados, clinico, medidas, mapa):
    """Presence of optional record sections only; no assessment of clinical adequacy."""
    contexto=clinico.get("contexto_clinico") or {}
    medidas=medidas or {}
    return {"caracterizacoes_registradas":len(clinico.get("caracterizacao_sintomas") or []),
            "campos_contexto_registrados":sum(bool(v) for v in contexto.values()),
            "medidas_registradas":[k for k,v in [("peso",medidas.get("peso_kg")),("altura",medidas.get("altura_cm")),
                                                    ("temperatura",dados.temperatura_c),("glicemia",dados.glicemia)] if v is not None],
            "regioes_mapa_registradas":len(mapa or [])}
