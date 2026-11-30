# -*- coding: utf-8 -*-
"""Configurações centrais da aplicação MedDiag Web."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent  # diretório backend/
load_dotenv(BASE_DIR / ".env")

APP_DIR = Path(__file__).resolve().parent

# --- Banco de dados ---
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{BASE_DIR / 'sintomar-local.db'}")

# --- Base de sintomas/doenças ---
SINTOMAS_JSON_PATH = APP_DIR / "Sintomas.json"

# --- Diagnóstico ---
PORCENTAGEM_MINIMA = 5.0
LIMITE_RESULTADOS = 15

# --- CORS ---
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://127.0.0.1:5175").split(",")

# --- Criptografia de dados sensíveis em repouso ---
# Chave(s) Fernet usada(s) para criptografar campos sensíveis do paciente
# (CPF, RG, telefone, endereço, observações clínicas, etc.) antes de
# gravar no banco. Gere uma chave de produção com:
#     python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
#
# Suporta ROTAÇÃO DE CHAVE: aceita múltiplas chaves separadas por vírgula.
# A PRIMEIRA da lista é usada para criptografar dados novos; TODAS são
# tentadas ao descriptografar (permite trocar a chave sem invalidar dados
# já gravados — basta manter a chave antiga na lista até re-gravar tudo).
#
ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY", "").strip()
if not ENCRYPTION_KEY:
    raise RuntimeError("Chave ausente. Restaure backend/.env do backup correspondente ao banco.")

# --- Backups automáticos ---
# Diretório onde os arquivos de backup são gravados (criado automaticamente
# se não existir). Por padrão, uma pasta "backups" dentro do backend/.
BACKUP_DIR = os.environ.get("BACKUP_DIR", str(BASE_DIR / "backups"))

# Quantos backups de cada tipo manter (os mais antigos além disso são
# apagados automaticamente a cada novo backup do mesmo tipo). Backups
# manuais têm uma retenção maior por padrão, já que costumam ser feitos
# antes de uma operação arriscada (ex: uma migration) e vale a pena
# guardar por mais tempo.
BACKUP_RETENCAO_DIARIO = int(os.environ.get("BACKUP_RETENCAO_DIARIO", "7"))
BACKUP_RETENCAO_SEMANAL = int(os.environ.get("BACKUP_RETENCAO_SEMANAL", "4"))
BACKUP_RETENCAO_MANUAL = int(os.environ.get("BACKUP_RETENCAO_MANUAL", "10"))

# Agendador em processo (APScheduler) — opcional. Se você preferir usar
# cron do sistema operacional chamando `python scripts/run_backup.py`,
# deixe BACKUP_SCHEDULER_ENABLED=false (padrão) para não rodar os dois
# ao mesmo tempo.
BACKUP_SCHEDULER_ENABLED = os.environ.get("BACKUP_SCHEDULER_ENABLED", "false").lower() == "true"
BACKUP_HORARIO_DIARIO = os.environ.get("BACKUP_HORARIO_DIARIO", "02:00")  # HH:MM, hora do servidor
BACKUP_DIA_SEMANAL = os.environ.get("BACKUP_DIA_SEMANAL", "sun")  # mon,tue,wed,thu,fri,sat,sun
