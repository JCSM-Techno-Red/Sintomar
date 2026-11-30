# -*- coding: utf-8 -*-
"""Funções utilitárias (portadas do utils.py da versão desktop)."""
import unicodedata
from datetime import datetime


def nascimento(valor):
    if valor:
        for fmt in ("%d/%m/%Y","%Y-%m-%d","%d-%m-%Y","%Y%m%d"):
            try:
                return datetime.strptime(valor.strip(),fmt).date()
            except ValueError:
                continue
    return None

def idade_medida(valor, hoje=None):
    hoje = hoje or datetime.now().date()
    nasc = nascimento(valor)
    if not nasc or nasc > hoje:
        return None, None
    meses = (hoje.year-nasc.year)*12 + hoje.month-nasc.month - (hoje.day<nasc.day)
    anos = meses//12
    if anos:
        return anos, f"{anos} ano" + ("s" if anos!=1 else "")
    if meses:
        return 0, f"{meses} " + ("mês" if meses==1 else "meses")
    dias = (hoje-nasc).days
    return 0, f"{dias} dia" + ("s" if dias!=1 else "")

def calcular_idade(valor):
    return idade_medida(valor)[0]

def nome_arquivo_seguro(texto: str, extensao: str = "pdf") -> str:
    """Converte um texto (ex: nome do paciente) em um nome de arquivo seguro
    para o header HTTP Content-Disposition, removendo acentuação. Necessário
    porque nomes de pacientes em português (ex: 'João', 'Cardíaco') geram
    bytes fora do intervalo latin-1, quebrando o download do PDF."""
    sem_acento = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode("ascii")
    limpo = "".join(c if c.isalnum() else "_" for c in sem_acento).strip("_")
    limpo = "_".join(filter(None, limpo.split("_"))) or "arquivo"
    return f"{limpo}.{extensao}"


def inicial(texto: str) -> str:
    return texto[:1].upper() + texto[1:]
