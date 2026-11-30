# -*- coding: utf-8 -*-
"""
Motor de diagnóstico — versão web.
Carrega a base de sintomas/doenças do Sintomas.json uma única vez (ao iniciar
o servidor) e oferece o método avaliar() para calcular compatibilidades.
Lógica de pontuação idêntica à versão desktop original (engine.py).
"""
import json
from pathlib import Path
import logging
from dataclasses import dataclass, field
from typing import List, Dict, Set, Optional

from app.config import SINTOMAS_JSON_PATH, PORCENTAGEM_MINIMA, LIMITE_RESULTADOS

logger = logging.getLogger("meddiag")


with Path(__file__).with_name("sinonimos19.json").open(encoding="utf-8") as arquivo:
    SINONIMOS = json.load(arquivo)

def conceito(nome):
    termo = nome.strip().lower()
    return SINONIMOS.get(termo, termo)

AVC_FICHAS = {"Acidente Vascular Cerebral Isquêmico", "Acidente Vascular Cerebral Hemorrágico"}
AVC_GRUPO = "Acidente Vascular Cerebral (subtipo indeterminado)"

@dataclass
class Doenca:
    nome: str = ""
    tipo: str = "fisico"
    categoria: str = "fisica"
    descricao: str = ""
    tratamento: str = ""
    severidade: str = "moderada"
    sintomas: List[Dict] = field(default_factory=list)
    condicoes: Dict = field(default_factory=dict)

    _sintomas_nomes: set = field(default_factory=set, repr=False, compare=False)
    _obrigatorios: set = field(default_factory=set, repr=False, compare=False)
    _min_sintomas: int = 0

    @classmethod
    def from_dict(cls, data: Dict, categoria: str) -> "Doenca":
        return cls(
            nome=data.get("doenca", ""),
            tipo=data.get("tipo", "fisico"),
            categoria=categoria,
            descricao=data.get("descricao", ""),
            tratamento=data.get("tratamento", ""),
            severidade=data.get("severidade", "moderada"),
            sintomas=data.get("sintomas", []),
            condicoes=data.get("condicoes", {}),
        )


class ResultadoDiagnostico:
    """Calcula a pontuação de compatibilidade de uma doença contra os
    sintomas selecionados pelo usuário."""

    __slots__ = (
        "doenca", "sintomas_selecionados", "sintomas_correspondentes",
        "sintomas_faltantes", "pontuacao_bruta", "pontuacao_maxima", "porcentagem",
    )

    def __init__(self, doenca: Doenca, sintomas_set: Set[str]):
        self.doenca = doenca
        self.sintomas_selecionados = sintomas_set
        self.sintomas_correspondentes: List[str] = []
        self.sintomas_faltantes: List[str] = []
        self.pontuacao_bruta = 0.0
        self.pontuacao_maxima = 0.0
        self.porcentagem = 0.0
        self._calcular()

    def _calcular(self):
        sintomas_doenca = {}
        for item in self.doenca.sintomas:
            if isinstance(item, dict):
                nome = item["s"]
                peso = float(item.get("peso", 1.0))
            else:
                nome = str(item)
                peso = 1.0
            nome = conceito(nome)
            sintomas_doenca[nome] = max(peso, sintomas_doenca.get(nome, 0.0))
        self.pontuacao_maxima = sum(sintomas_doenca.values())

        for nome, peso in sintomas_doenca.items():
            if nome in self.sintomas_selecionados:
                self.pontuacao_bruta += peso
                self.sintomas_correspondentes.append(nome)
            else:
                self.sintomas_faltantes.append(nome)

        if self.pontuacao_maxima > 0:
            self.porcentagem = round((self.pontuacao_bruta / self.pontuacao_maxima) * 100, 1)

    def to_dict(self) -> Dict:
        return {
            "versao_motor": "19",
            "doenca": self.doenca.nome,
            "tipo": self.doenca.tipo,
            "categoria": self.doenca.categoria,
            "descricao": self.doenca.descricao,
            "tratamento": self.doenca.tratamento,
            "severidade": self.doenca.severidade,
            "porcentagem": self.porcentagem,
            "sintomas_correspondentes": self.sintomas_correspondentes,
            "sintomas_faltantes": self.sintomas_faltantes,
            "pontuacao_bruta": round(self.pontuacao_bruta, 2),
            "pontuacao_maxima": round(self.pontuacao_maxima, 2),
        }


class DiagnosticoEngine:
    """Motor de diagnóstico com cache em memória. Uma única instância é
    criada ao iniciar a aplicação e compartilhada entre todas as requisições
    (a base de doenças é a mesma para todos os usuários; só os pacientes e
    históricos são isolados por usuário no banco de dados)."""

    def __init__(self, json_path=SINTOMAS_JSON_PATH):
        self.json_path = json_path
        self.doencas: List[Doenca] = []
        self.sintomas_fisicos: List[str] = []
        self.sintomas_mentais: List[str] = []
        self.cache: Dict[tuple, List[Dict]] = {}
        self.cache_max_size = 1000
        self._carregar()

    def _carregar(self):
        with open(self.json_path, encoding="utf-8") as f:
            data = json.load(f)

        self.sintomas_fisicos = sorted(data["sintomas"]["fisicos"], key=str.lower)
        self.sintomas_mentais = sorted(data["sintomas"]["mentais"], key=str.lower)

        self.doencas = []
        for item in data["doencas"].get("fisicas", []):
            self.doencas.append(Doenca.from_dict(item, categoria="fisica"))
        for item in data["doencas"].get("mentais", []):
            self.doencas.append(Doenca.from_dict(item, categoria="mental"))

        for doenca in self.doencas:
            doenca._sintomas_nomes = set(
                conceito(item["s"] if isinstance(item, dict) else str(item))
                for item in doenca.sintomas
            )
            doenca._obrigatorios = {conceito(s) for s in doenca.condicoes.get("sintomas_obrigatorios", [])}
            doenca._min_sintomas = doenca.condicoes.get("min_sintomas", 0)

        logger.info(f"Engine carregado: {len(self.doencas)} doenças, "
                    f"{len(self.sintomas_fisicos) + len(self.sintomas_mentais)} sintomas")

    def recarregar(self):
        self.cache.clear()
        self._carregar()

    def obter_sintomas_unicos(self) -> List[str]:
        nomes = set()
        for doenca in self.doencas:
            nomes |= doenca._sintomas_nomes
        return sorted(nomes, key=str.lower)

    def explicar_uso(self, selecionados, resultados):
        correspondentes = {conceito(s) for r in resultados for s in r["sintomas_correspondentes"]}
        cadastrados = set().union(*(d._sintomas_nomes for d in self.doencas))
        grupos = {"pontuaram": [], "em_fichas": [], "sem_vinculo": []}
        for termo in selecionados:
            chave = conceito(termo)
            if chave in correspondentes:
                grupo = "pontuaram"
            elif chave in cadastrados:
                grupo = "em_fichas"
            else:
                grupo = "sem_vinculo"
            grupos[grupo].append(termo)
        return grupos

    def avaliar(self, sintomas: List[str]) -> List[Dict]:
        if not sintomas:
            return []

        sintomas_set = {conceito(s) for s in sintomas}
        cache_key = self._gerar_cache_key(sintomas_set)

        if cache_key in self.cache:
            return self.cache[cache_key]

        resultados = []
        for doenca in self.doencas:
            if not self._verificar_condicoes(doenca, sintomas_set):
                continue
            resultado = ResultadoDiagnostico(doenca, sintomas_set)
            if resultado.porcentagem >= PORCENTAGEM_MINIMA:
                resultados.append(resultado.to_dict())

        resultados.sort(key=lambda x: x["porcentagem"], reverse=True)
        exibidos = []
        avc_incluido = False
        for item in resultados:
            if item["doenca"] in AVC_FICHAS:
                if avc_incluido:
                    continue
                avc_incluido = True
                item.update(doenca=AVC_GRUPO,
                            descricao="A pontuação corresponde à ficha de AVC com maior compatibilidade. Os sintomas isolados não determinam o subtipo.",
                            tratamento="Suspeita de AVC requer avaliação emergencial. No Brasil, acione o SAMU 192.")
            exibidos.append(item)
        resultados = exibidos[:LIMITE_RESULTADOS]

        self._add_to_cache(cache_key, resultados)
        return resultados

    @staticmethod
    def _verificar_condicoes(doenca: Doenca, sintomas_set: Set[str]) -> bool:
        if doenca._obrigatorios and not doenca._obrigatorios.issubset(sintomas_set):
            return False
        if doenca._min_sintomas > 0:
            comuns = len(doenca._sintomas_nomes.intersection(sintomas_set))
            if comuns < doenca._min_sintomas:
                return False
        return True

    @staticmethod
    def _gerar_cache_key(sintomas_set: Set[str]) -> tuple:
        return tuple(sorted(sintomas_set))

    def _add_to_cache(self, key: str, value: List[Dict]):
        if len(self.cache) >= self.cache_max_size:
            self.cache.pop(next(iter(self.cache)))
        self.cache[key] = value


# Instância única compartilhada pela aplicação (carregada na importação do módulo)
engine = DiagnosticoEngine()
