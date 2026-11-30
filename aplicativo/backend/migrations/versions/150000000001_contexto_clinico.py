"""Snapshot clínico opcional por avaliação, sem alterar os registros anteriores."""
from alembic import op
import sqlalchemy as sa

revision = "150000000001"
down_revision = "141000000001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("diagnosticos", sa.Column("registro_clinico", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("diagnosticos", "registro_clinico")
