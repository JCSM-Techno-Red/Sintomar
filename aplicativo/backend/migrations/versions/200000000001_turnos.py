"""Turnos do profissional e pendências cifradas."""
from alembic import op
import sqlalchemy as sa

revision = "200000000001"
down_revision = "150000000001"
branch_labels = depends_on = None

def upgrade():
    op.create_table("turnos",sa.Column("id",sa.Integer,primary_key=True),sa.Column("usuario_id",sa.String,sa.ForeignKey("usuarios.id"),nullable=False),sa.Column("inicio",sa.DateTime,nullable=False),sa.Column("fim",sa.DateTime),sa.Column("pendencias",sa.Text))
    op.create_index("turno_aberto_unico","turnos",["usuario_id"],unique=True,sqlite_where=sa.text("fim IS NULL"))

def downgrade():
    op.drop_table("turnos")
