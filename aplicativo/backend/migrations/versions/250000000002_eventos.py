"""Atomic review event history; preserve existing review markers."""
from alembic import op
import sqlalchemy as sa

revision="250000000002"
down_revision="250000000001"
branch_labels=None
depends_on=None

def upgrade():
    op.create_table("eventos_revisao",
        sa.Column("id",sa.Integer(),primary_key=True,autoincrement=True),
        sa.Column("pendencia_id",sa.String(),sa.ForeignKey("pendencias_revisao.id",ondelete="CASCADE"),nullable=False),
        sa.Column("turno_id",sa.Integer(),sa.ForeignKey("turnos.id"),nullable=True),
        sa.Column("acao",sa.String(),nullable=False),sa.Column("anterior",sa.String(),nullable=True),
        sa.Column("estado",sa.String(),nullable=False),sa.Column("registrado_em",sa.DateTime(),nullable=False))
    op.create_index("ix_eventos_revisao_pendencia_id","eventos_revisao",["pendencia_id"])
    op.create_index("ix_eventos_revisao_turno_id","eventos_revisao",["turno_id"])
    op.execute("INSERT INTO eventos_revisao (pendencia_id,acao,estado,registrado_em) SELECT id,'importacao',estado,CURRENT_TIMESTAMP FROM pendencias_revisao")

def downgrade():
    op.drop_table("eventos_revisao")
