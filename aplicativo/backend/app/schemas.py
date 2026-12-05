# -*- coding: utf-8 -*-
"""Schemas Pydantic — validação e serialização da API."""
from datetime import date, datetime
import re
from typing import Optional, List, Literal

from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator


class RegistroAuditoriaPublico(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    usuario_id: Optional[str] = None
    paciente_id: Optional[str] = None
    paciente_nome: Optional[str] = None
    acao: str
    endpoint: str
    metodo_http: str
    ip: Optional[str] = None
    user_agent: Optional[str] = None
    sucesso: bool
    detalhe: Optional[str] = None
    criado_em: datetime


# ========== PACIENTE ==========

class PacienteBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=200)
    data_nascimento: Optional[str] = None
    sexo: Optional[str] = None
    cpf: Optional[str] = None
    rg: Optional[str] = None
    estado_civil: Optional[str] = None
    tipo_sanguineo: Optional[str] = None

    telefone: Optional[str] = None
    celular: Optional[str] = None
    email: Optional[str] = None

    cep: Optional[str] = None
    endereco: Optional[str] = None
    numero: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    pais: Optional[str] = "Brasil"

    contato_emergencia_nome: Optional[str] = None
    contato_emergencia_telefone: Optional[str] = None
    contato_emergencia_parentesco: Optional[str] = None

    observacoes: Optional[str] = None


class EntradaPaciente(PacienteBase):
    @field_validator("nome", mode="before")
    @classmethod
    def validar_nome(cls, value):
        if not isinstance(value, str) or len(value.strip()) < 2:
            raise ValueError("Informe o nome do paciente.")
        return value.strip()

    @field_validator("telefone", "celular", "contato_emergencia_telefone")
    @classmethod
    def validar_telefone(cls, value):
        if not value or not value.strip():
            return None
        if not re.fullmatch(r"[0-9() .-]+", value.strip()):
            raise ValueError("Informe telefone com DDD e 10 ou 11 dígitos.")
        digits = re.sub(r"[^0-9]", "", value)
        if len(digits) not in (10, 11) or digits[0] == "0":
            raise ValueError("Informe telefone com DDD e 10 ou 11 dígitos.")
        return f"({digits[:2]}) {digits[2:-4]}-{digits[-4:]}"

    @field_validator("cep")
    @classmethod
    def validar_cep(cls, value):
        if not value or not value.strip():
            return None
        value = value.strip()
        if not re.fullmatch(r"[0-9]{5}-?[0-9]{3}", value):
            raise ValueError("Informe um CEP com 8 dígitos.")
        digits = value.replace("-", "")
        return f"{digits[:5]}-{digits[5:]}"

    @field_validator("data_nascimento")
    @classmethod
    def validar_nascimento(cls, value):
        from app.utils import nascimento
        if not value:
            return None
        dia=nascimento(value)
        if not dia or dia>date.today():
            raise ValueError("Data de nascimento inválida ou futura.")
        return dia.strftime("%d/%m/%Y")

class PacienteCriar(EntradaPaciente):
    pass


class PacienteAtualizar(EntradaPaciente):
    nome: Optional[str] = Field(None, min_length=2, max_length=200)
    ativo: Optional[bool] = None


class PacientePublico(PacienteBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    ativo: bool
    criado_em: datetime
    atualizado_em: datetime
    idade: Optional[int] = None
    idade_texto: Optional[str] = None


# ========== MAPA CORPORAL ==========

class RegiaoCorporal(BaseModel):
    """Uma região marcada pelo paciente no Mapa Corporal Interativo."""

    modelo: Optional[Literal["masculino", "feminino"]] = None
    regiao_id: str
    regiao_label: str
    lado: Optional[str] = None  # "esquerdo" | "direito" | None
    vista: str  # "frontal" | "posterior"
    intensidade: int = Field(..., ge=0, le=10)
    tipo: Optional[str] = None
    observacao: Optional[str] = None
    coordenadas: Optional[dict] = None  # {"x": float, "y": float} — posição no SVG
    horario: Optional[datetime] = None


# ========== DIAGNÓSTICO ==========

class CaracterizacaoSintoma(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sintoma: str = Field(..., min_length=1, max_length=200)
    intensidade: Optional[int] = Field(None, ge=0, le=10, strict=True)
    inicio: Optional[Literal["Súbito", "Gradual", "Desconhecido"]] = None
    duracao: Optional[str] = Field(None, max_length=100)
    frequencia: Optional[Literal["Contínua", "Intermitente", "Recorrente", "Desconhecida"]] = None
    evolucao: Optional[Literal["Melhorando", "Estável", "Piorando", "Desconhecida"]] = None
    lateralidade: Optional[Literal["Esquerda", "Direita", "Bilateral", "Não se aplica", "Desconhecida"]] = None
    agravantes: Optional[str] = Field(None, max_length=1200)
    atenuantes: Optional[str] = Field(None, max_length=1200)
    associados: Optional[str] = Field(None, max_length=1200)
    observacoes: Optional[str] = Field(None, max_length=1200)

    @field_validator("duracao", "agravantes", "atenuantes", "associados", "observacoes", mode="before")
    @classmethod
    def limpar_texto(cls, value):
        return (value.strip() or None) if isinstance(value, str) else value


class ContextoClinico(BaseModel):
    model_config = ConfigDict(extra="forbid")
    alergias: Optional[str] = Field(None, max_length=2000)
    medicamentos_em_uso: Optional[str] = Field(None, max_length=2000)
    condicoes_preexistentes: Optional[str] = Field(None, max_length=2000)
    historico_familiar: Optional[str] = Field(None, max_length=2000)
    cirurgias_anteriores: Optional[str] = Field(None, max_length=2000)
    historico_lesoes: Optional[str] = Field(None, max_length=2000)
    exposicoes: Optional[str] = Field(None, max_length=2000)
    habitos: Optional[str] = Field(None, max_length=2000)
    observacoes: Optional[str] = Field(None, max_length=2000)

    @field_validator("*", mode="before")
    @classmethod
    def limpar_texto(cls, value):
        return (value.strip() or None) if isinstance(value, str) else value


class Glicemia(BaseModel):
    valor: float = Field(gt=0,allow_inf_nan=False)
    contexto: Literal["Jejum","Pós-prandial","Casual","Desconhecido"]="Desconhecido"
    tipo: Literal["Capilar","Laboratorial","Não informado"]="Não informado"
    horario: datetime
    observacoes: str = Field("",max_length=500)

    @field_validator("horario")
    @classmethod
    def horario_com_fuso(cls, valor):
        if valor.utcoffset() is None:
            raise ValueError("Informe horário com fuso.")
        return valor

class DiagnosticoExecutar(BaseModel):
    paciente_id: str
    sintomas: List[str] = Field(default_factory=list)
    mapa_corporal: Optional[List[RegiaoCorporal]] = None
    peso_kg: Optional[float] = Field(None, ge=0.1, le=1000, allow_inf_nan=False)
    altura_cm: Optional[float] = Field(None, ge=1, le=300, allow_inf_nan=False)
    caracterizacao_sintomas: List[CaracterizacaoSintoma] = Field(default_factory=list, max_length=200)
    contexto_clinico: Optional[ContextoClinico] = None
    glicemia: Optional[Glicemia] = None
    temperatura_c: Optional[float] = Field(None, gt=0, lt=60, allow_inf_nan=False)
    sintomas_negados: List[str] = Field(default_factory=list, max_length=200)


class Antropometria(BaseModel):
    peso_kg: Optional[float] = None
    altura_cm: Optional[float] = None
    imc: Optional[float] = None


class AntropometriaHistoricoItem(BaseModel):
    id: str
    data_hora: datetime
    antropometria: Antropometria


class ResultadoDoenca(BaseModel):
    versao_motor: Optional[str] = None
    doenca: str
    tipo: str
    categoria: Optional[str] = None
    descricao: str
    tratamento: str
    severidade: str
    porcentagem: float
    sintomas_correspondentes: List[str]
    sintomas_faltantes: List[str]
    pontuacao_bruta: float
    pontuacao_maxima: float


class ProvenienciaAvaliacao(BaseModel):
    formato: Literal["24.1"]
    origem: Literal["catalogo_local"]
    versao_motor: Optional[str] = None
    motor_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    catalogo_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    equivalencias_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    termos_presentes: int = Field(ge=0)
    grupos_presentes: int = Field(ge=0)
    termos_negados: int = Field(ge=0)
    grupos_negados: int = Field(ge=0)
    negados_normalizados: list[str] = Field(default_factory=list)


class ResumoDocumental(BaseModel):
    caracterizacoes_registradas: int = Field(ge=0)
    campos_contexto_registrados: int = Field(ge=0,le=9)
    medidas_registradas: list[Literal["peso","altura","temperatura","glicemia"]]
    regioes_mapa_registradas: int = Field(ge=0)


class InventarioDocumental(BaseModel):
    fichas_motor: int
    fichas_motor_com_fonte_explicita: int
    fichas_biblioteca: int
    biblioteca_com_fonte: int
    biblioteca_com_url: int
    biblioteca_com_origem: int
    biblioteca_com_data: int
    biblioteca_metadados_completos: int
    data_declarada_min: Optional[date] = None
    data_declarada_max: Optional[date] = None
    vinculo_motor_verificado: Literal[False] = False
    fontes_verificadas_externamente: Literal[False] = False


class UsoSintomas(BaseModel):
    pontuaram: list[str]
    em_fichas: list[str]
    sem_vinculo: list[str]
    proveniencia: Optional[ProvenienciaAvaliacao] = None
    resumo_documental: Optional[ResumoDocumental] = None

class DiagnosticoResultado(BaseModel):
    uso_sintomas: Optional[UsoSintomas] = None
    idade_no_atendimento: Optional[str] = None
    id: Optional[str] = None
    paciente_id: str
    paciente_nome: str
    sintomas_selecionados: List[str]
    mapa_corporal: List[RegiaoCorporal] = Field(default_factory=list)
    resultados: List[ResultadoDoenca]
    data_hora: datetime
    antropometria: Optional[Antropometria] = None
    caracterizacao_sintomas: List[CaracterizacaoSintoma] = Field(default_factory=list)
    contexto_clinico: Optional[ContextoClinico] = None
    glicemia: Optional[Glicemia] = None
    temperatura_c: Optional[float] = Field(None, gt=0, lt=60, allow_inf_nan=False)
    sintomas_negados: List[str] = Field(default_factory=list, max_length=200)


class DiagnosticoHistoricoItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    paciente_id: str
    paciente_nome: str
    top_resultado: Optional[str] = None
    top_porcentagem: Optional[float] = None
    data_hora: datetime
    regioes_mapa_corporal: int = 0


class AvaliacaoContinuity(BaseModel):
    id: str
    data_hora: datetime
    sintomas: list[str] = Field(default_factory=list)
    sintomas_negados: list[str] = Field(default_factory=list)
    regioes_mapa_corporal: int = 0
    antropometria: Optional[Antropometria] = None
    temperatura_c: Optional[float] = None
    glicemia: Optional[Glicemia] = None


class SintomaRecorrente(BaseModel):
    nome: str
    presentes: int
    negados: int


class ContinuidadePaciente(BaseModel):
    itens: list[AvaliacaoContinuity]
    total: int
    pagina: int
    limite: int
    amostra_recorrencia: int
    recorrentes: list[SintomaRecorrente]


class ComparacaoAvaliacoes(BaseModel):
    primeira: AvaliacaoContinuity
    segunda: AvaliacaoContinuity


CategoriaContexto = Literal["todas", "alergias", "medicamentos", "antecedentes", "exposicoes_habitos", "anotacoes"]
CampoContexto = Literal["alergias", "medicamentos_em_uso", "condicoes_preexistentes", "historico_familiar",
                        "cirurgias_anteriores", "historico_lesoes", "exposicoes", "habitos", "observacoes"]


class DeclaracaoContexto(BaseModel):
    campo: CampoContexto
    texto: str


class ContextoHistoricoItem(BaseModel):
    avaliacao_id: str
    data_hora: datetime
    campos: list[DeclaracaoContexto]


class HistoricoContextoPaciente(BaseModel):
    itens: list[ContextoHistoricoItem]
    categoria: CategoriaContexto
    total_avaliacoes: int
    avaliadas: int
    total_com_registro: int
    pagina: int
    limite: int


# ========== SINTOMAS / DOENÇAS (catálogo) ==========

class CatalogoSintomas(BaseModel):
    fisicos: List[str]
    mentais: List[str]


class EstatisticasResumo(BaseModel):
    pacientes_total: int
    pacientes_ativos: int
    diagnosticos_total: int
    doencas_total: int
    doencas_fisicas: int
    doencas_mentais: int
    sintomas_catalogados: int

class FichaBiblioteca(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    grupo: str
    agente: str
    descricao: str
    fonte: str
    origem: str
    data_consulta: date
