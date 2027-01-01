"""rename summary facts to notes

Revision ID: b47e0c5d21f8
Revises: 8d1f3b6a92ce
Create Date: 2026-12-31 22:00:00.000000
"""

from collections.abc import Sequence

from alembic import op

revision: str = "b47e0c5d21f8"
down_revision: str | Sequence[str] | None = "8d1f3b6a92ce"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


# Es un avance intermedio y cambia de formato: se vacía. El resumen terminado está en "content".


def upgrade() -> None:
    op.alter_column("summary", "facts", new_column_name="notes")
    op.execute("UPDATE summary SET notes = '[]'")


def downgrade() -> None:
    op.alter_column("summary", "notes", new_column_name="facts")
    op.execute("UPDATE summary SET facts = '[]'")
