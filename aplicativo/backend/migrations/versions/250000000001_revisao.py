"""Manual documentary review markers, isolated from saved assessments."""
from alembic import op
import sqlalchemy as sa

revision="250000000001"
down_revision="200000000001"
branch_labels=None
depends_on=None

def upgrade():
    op.create_table("pendencias_revisao",
        sa.Column("id",sa.String(),primary_key=True),
        sa.Column("usuario_id",sa.String(),sa.ForeignKey("usuarios.id"),nullable=False),
        sa.Column("avaliacao_id",sa.String(),sa.ForeignKey("diagnosticos.id",ondelete="CASCADE"),nullable=False),
        sa.Column("categoria",sa.String(),nullable=False),sa.Column("estado",sa.String(),nullable=False),
        sa.Column("observacao",sa.Text(),nullable=True),sa.Column("criado_em",sa.DateTime(),nullable=False),
        sa.Column("atualizado_em",sa.DateTime(),nullable=False),sa.Column("revisado_em",sa.DateTime(),nullable=True),
        sa.Column("resolvido_em",sa.DateTime(),nullable=True),
        sa.UniqueConstraint("usuario_id","avaliacao_id","categoria",name="uq_revisao_avaliacao_categoria"))
    for col in ("usuario_id","avaliacao_id","estado"):
        op.create_index("ix_pendencias_revisao_"+col,"pendencias_revisao",[col])

def downgrade():
    op.drop_table("pendencias_revisao")
