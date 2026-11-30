"""Referências documentais por sintoma, independentes das avaliações."""
from alembic import op
import sqlalchemy as sa

revision = "cc385120771a"
down_revision = "b729cfe0a381"
branch_labels = None
depends_on = None


def upgrade():
    tabela = op.create_table(
        "referencias_medicamentos",
        sa.Column("sintoma", sa.String(), primary_key=True),
        sa.Column("principio_ativo", sa.String(), primary_key=True),
        sa.Column("contexto", sa.Text(), nullable=False),
        sa.Column("fonte", sa.String(), nullable=False),
    )
    referencias = [
        (["febre", "dor de cabeça", "dor de dente", "dor de garganta"],
         ["Paracetamol"], "Referência para alívio de dor ou febre em adultos. Confira se outro produto em uso já contém paracetamol.",
         "https://www.nhs.uk/medicines/paracetamol-for-adults/"),
        (["urticária", "prurido ocular", "espirros", "espirros frequentes", "rinorreia"],
         ["Loratadina"], "Referência para manifestações alérgicas. A indicação depende da causa do sintoma.",
         "https://www.nhs.uk/medicines/loratadine/about-loratadine/"),
        (["azia", "azia frequente após refeições"],
         ["Carbonato de cálcio", "Hidróxido de magnésio"], "Exemplos de antiácidos para alívio temporário da azia. Sintomas frequentes merecem avaliação.",
         "https://www.nhs.uk/medicines/antacids/"),
        (["flatulência"], ["Simeticona"], "Referência para desconforto associado a gases.",
         "https://medlineplus.gov/druginfo/meds/a682683.html"),
    ]
    op.bulk_insert(tabela, [
        dict(sintoma=sintoma, principio_ativo=ativo, contexto=contexto, fonte=fonte)
        for sintomas, ativos, contexto, fonte in referencias
        for sintoma in sintomas for ativo in ativos
    ])


def downgrade():
    op.drop_table("referencias_medicamentos")
