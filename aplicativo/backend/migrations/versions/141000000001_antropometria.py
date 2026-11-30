"""Antropometria opcional por avaliação; registros legados ficam nulos."""
from alembic import op
import sqlalchemy as sa

revision = "141000000001"
down_revision = "cc385120771a"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("diagnosticos", sa.Column("antropometria", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("diagnosticos", "antropometria")
