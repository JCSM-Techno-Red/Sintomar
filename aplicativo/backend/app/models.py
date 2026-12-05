# -*- coding: utf-8 -*-
"""Modelos de banco de dados (SQLAlchemy ORM)."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column, String, Boolean, Date, DateTime, ForeignKey, Float, Text, Integer, UniqueConstraint
)
from sqlalchemy.orm import relationship

from app.crypto import EncryptedString
from app.database import Base


def gerar_id() -> str:
    return str(uuid.uuid4())


def agora() -> datetime:
    return datetime.now(timezone.utc)


class Usuario(Base):
    """Profissional que usa o sistema. Cada usuário só vê seus próprios
    pacientes e diagnósticos (isolamento multiusuário)."""
    __tablename__ = "usuarios"

    id = Column(String, primary_key=True, default=gerar_id)
    nome = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True, index=True)
    criado_em = Column(DateTime, default=agora)

    pacientes = relationship("Paciente", back_populates="usuario", cascade="all, delete-orphan")
    diagnosticos = relationship("Diagnostico", back_populates="usuario", cascade="all, delete-orphan")


class Paciente(Base):
    """Paciente cadastrado por um usuário (profissional)."""
    __tablename__ = "pacientes"

    id = Column(String, primary_key=True, default=gerar_id)
    usuario_id = Column(String, ForeignKey("usuarios.id"), nullable=False, index=True)

    # Dados pessoais
    nome = Column(String, nullable=False)
    # CRIPTOGRAFADOS EM REPOUSO (ver app/crypto.py): CPF, RG e data de
    # nascimento são dados diretamente identificadores. A busca por CPF
    # (antes feita com ILIKE no banco) passou a ser filtrada em Python
    # depois de carregar os pacientes do usuário — ver routers/pacientes.py.
    data_nascimento = Column(EncryptedString, nullable=True)  # DD/MM/AAAA
    sexo = Column(String, nullable=True)
    cpf = Column(EncryptedString, nullable=True)
    rg = Column(EncryptedString, nullable=True)
    estado_civil = Column(String, nullable=True)
    tipo_sanguineo = Column(String, nullable=True)

    # Contato — CRIPTOGRAFADOS
    telefone = Column(EncryptedString, nullable=True)
    celular = Column(EncryptedString, nullable=True)
    email = Column(EncryptedString, nullable=True)

    # Endereço — CRIPTOGRAFADO (LGPD: dado pessoal)
    cep = Column(EncryptedString, nullable=True)
    endereco = Column(EncryptedString, nullable=True)
    numero = Column(EncryptedString, nullable=True)
    bairro = Column(EncryptedString, nullable=True)
    cidade = Column(EncryptedString, nullable=True)
    estado = Column(EncryptedString, nullable=True)
    pais = Column(String, nullable=True, default="Brasil")

    # Emergência — CRIPTOGRAFADOS (dados pessoais de terceiro)
    contato_emergencia_nome = Column(EncryptedString, nullable=True)
    contato_emergencia_telefone = Column(EncryptedString, nullable=True)
    contato_emergencia_parentesco = Column(EncryptedString, nullable=True)

    # Dado clínico sensível — CRIPTOGRAFADO
    observacoes = Column(EncryptedString, nullable=True)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=agora)
    atualizado_em = Column(DateTime, default=agora, onupdate=agora)

    usuario = relationship("Usuario", back_populates="pacientes")
    diagnosticos = relationship("Diagnostico", back_populates="paciente", cascade="all, delete-orphan")


class Diagnostico(Base):
    """Registro histórico de um diagnóstico executado para um paciente."""
    __tablename__ = "diagnosticos"

    id = Column(String, primary_key=True, default=gerar_id)
    usuario_id = Column(String, ForeignKey("usuarios.id"), nullable=False, index=True)
    paciente_id = Column(String, ForeignKey("pacientes.id"), nullable=False, index=True)

    paciente_nome = Column(String, nullable=False)  # snapshot do nome no momento
    sintomas_selecionados = Column(Text, nullable=False)  # JSON: lista de strings
    resultados = Column(Text, nullable=False)  # JSON: lista de resultados (doença, %, etc.)
    top_resultado = Column(String, nullable=True)
    top_porcentagem = Column(Float, nullable=True)

    # Mapa Corporal Interativo: JSON com a lista de regiões marcadas pelo
    # paciente (região, lado, vista, intensidade, tipo, coordenadas, horário).
    # Nullable para manter compatibilidade com diagnósticos antigos, que não
    # possuíam essa funcionalidade.
    mapa_corporal = Column(Text, nullable=True)
    # Snapshot das medidas informadas nesta avaliação (JSON cifrado em repouso).
    antropometria = Column(EncryptedString, nullable=True)
    # Descrições de sintomas e contexto declarados nesta avaliação; JSON cifrado.
    registro_clinico = Column(EncryptedString, nullable=True)

    data_hora = Column(DateTime, default=agora)
    pendencias_revisao = relationship("PendenciaRevisao", cascade="all, delete-orphan")

    usuario = relationship("Usuario", back_populates="diagnosticos")
    paciente = relationship("Paciente", back_populates="diagnosticos")


class RegistroAuditoria(Base):
    """Trilha de auditoria de acesso a dados de pacientes: quem fez o
    quê, quando, de onde, e se teve sucesso — incluindo TENTATIVAS NÃO
    AUTORIZADAS (ex: tentar acessar um paciente de outro usuário).

    Propositalmente SEM ForeignKey em paciente_id: o registro de
    auditoria precisa sobreviver mesmo depois que o paciente é excluído
    (a ação "excluir" é, ela mesma, o que está sendo auditado). Por isso
    também guardamos `paciente_nome` como um "snapshot" no momento da
    ação, para o registro continuar legível mesmo sem o paciente existir
    mais.
    """
    __tablename__ = "auditoria_acessos"

    id = Column(String, primary_key=True, default=gerar_id)
    usuario_id = Column(String, ForeignKey("usuarios.id"), nullable=True, index=True)
    paciente_id = Column(String, nullable=True, index=True)
    paciente_nome = Column(String, nullable=True)

    acao = Column(String, nullable=False, index=True)
    endpoint = Column(String, nullable=False)
    metodo_http = Column(String, nullable=False)

    ip = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)

    sucesso = Column(Boolean, nullable=False, index=True)
    detalhe = Column(String, nullable=True)

    criado_em = Column(DateTime, default=agora, nullable=False, index=True)

    usuario = relationship("Usuario")


class RegistroBackup(Base):
    """Histórico de execuções de backup (diário, semanal ou manual).

    Serve tanto como log estruturado (consultável) quanto para a lógica
    de limpeza automática de backups antigos, que precisa saber quais
    arquivos existem e de que tipo/data são.
    """
    __tablename__ = "registros_backup"

    id = Column(String, primary_key=True, default=gerar_id)
    tipo = Column(String, nullable=False, index=True)  # diario | semanal | manual
    nome_arquivo = Column(String, nullable=False)
    caminho = Column(String, nullable=False)
    tamanho_bytes = Column(Integer, nullable=True)
    sucesso = Column(Boolean, nullable=False, index=True)
    integridade_verificada = Column(Boolean, nullable=False, default=False)
    mensagem = Column(Text, nullable=True)
    duracao_ms = Column(Integer, nullable=True)
    criado_em = Column(DateTime, default=agora, nullable=False, index=True)

class CondicaoReferencia(Base):
    """Ficha da biblioteca com fonte e data de consulta."""
    __tablename__ = "condicoes_referencia"

    id = Column(Integer, primary_key=True)
    nome = Column(String, nullable=False, unique=True)
    grupo = Column(String, nullable=False, index=True)
    agente = Column(String, nullable=False)
    descricao = Column(Text, nullable=False)
    fonte = Column(String, nullable=False)
    origem = Column(String, nullable=False)
    data_consulta = Column(Date, nullable=False)

class ReferenciaMedicamento(Base):
    __tablename__ = "referencias_medicamentos"
    sintoma = Column(String, primary_key=True)
    principio_ativo = Column(String, primary_key=True)
    contexto = Column(Text, nullable=False)
    fonte = Column(String, nullable=False)

class Turno(Base):
    __tablename__ = "turnos"
    id = Column(Integer, primary_key=True)
    usuario_id = Column(String, ForeignKey("usuarios.id"), nullable=False)
    inicio = Column(DateTime, default=agora, nullable=False)
    fim = Column(DateTime)
    pendencias = Column(EncryptedString)


class PendenciaRevisao(Base):
    """Manual documentary review marker; never a diagnosis/urgency rule."""
    __tablename__ = "pendencias_revisao"
    __table_args__ = (UniqueConstraint("usuario_id","avaliacao_id","categoria",name="uq_revisao_avaliacao_categoria"),)
    id = Column(String, primary_key=True, default=gerar_id)
    usuario_id = Column(String, ForeignKey("usuarios.id"), nullable=False, index=True)
    avaliacao_id = Column(String, ForeignKey("diagnosticos.id",ondelete="CASCADE"), nullable=False, index=True)
    categoria = Column(String, nullable=False)
    estado = Column(String, nullable=False, default="pendente", index=True)
    observacao = Column(EncryptedString, nullable=True)
    criado_em = Column(DateTime, nullable=False, default=agora)
    atualizado_em = Column(DateTime, nullable=False, default=agora)
    revisado_em = Column(DateTime, nullable=True)
    resolvido_em = Column(DateTime, nullable=True)
    eventos = relationship("EventoRevisao",cascade="all, delete-orphan")


class EventoRevisao(Base):
    __tablename__ = "eventos_revisao"
    id = Column(Integer,primary_key=True,autoincrement=True)
    pendencia_id = Column(String,ForeignKey("pendencias_revisao.id",ondelete="CASCADE"),nullable=False,index=True)
    turno_id = Column(Integer,ForeignKey("turnos.id"),nullable=True,index=True)
    acao = Column(String,nullable=False)
    anterior = Column(String,nullable=True)
    estado = Column(String,nullable=False)
    registrado_em = Column(DateTime,nullable=False,default=agora)
