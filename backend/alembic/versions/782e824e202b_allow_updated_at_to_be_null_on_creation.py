"""Allow updated_at to be null on creation

Revision ID: 782e824e202b
Revises: 72683ccbe572
Create Date: 2026-11-18 20:37:40.200942

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '782e824e202b'
down_revision: Union[str, Sequence[str], None] = '72683ccbe572'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    for table in ("users", "email_verifications"):
        op.alter_column(
            table,
            "updated_at",
            existing_type=postgresql.TIMESTAMP(timezone=True),
            nullable=True,
            server_default=None,
        )


def downgrade() -> None:
    for table in ("users", "email_verifications"):
        # Fill nulls before restoring NOT NULL.
        op.execute(
            sa.text(
                f'UPDATE "{table}" '
                'SET updated_at = created_at '
                'WHERE updated_at IS NULL'
            )
        )

        op.alter_column(
            table,
            "updated_at",
            existing_type=postgresql.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        )
