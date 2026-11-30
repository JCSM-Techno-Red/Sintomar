"""Biblioteca de condições de referência do Sintomar."""
import json
from datetime import datetime
from pathlib import Path

from alembic import op
import sqlalchemy as sa

revision = "b729cfe0a381"
down_revision = "1460f1b3f588"
branch_labels = None
depends_on = None


def upgrade():
    itens = json.loads((Path(__file__).resolve().parents[1] / "condicoes_iniciais.json").read_bytes())
    for item in itens:
        item["data_consulta"] = datetime.strptime(item["data_consulta"], "%d/%m/%Y").date()
    tabela = op.create_table(
        "condicoes_referencia",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nome", sa.String(), nullable=False, unique=True),
        sa.Column("grupo", sa.String(), nullable=False),
        sa.Column("agente", sa.String(), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=False),
        sa.Column("fonte", sa.String(), nullable=False),
        sa.Column("origem", sa.String(), nullable=False),
        sa.Column("data_consulta", sa.Date(), nullable=False),
    )
    op.create_index("ix_condicoes_referencia_grupo", tabela.name, ["grupo"])
    op.bulk_insert(tabela, itens)


def downgrade():
    op.drop_table("condicoes_referencia")
