"""add payment columns to orders

The Orders model already has these fields; this makes sure the table has them.
Uses IF NOT EXISTS so it is safe if they were added by hand.

Revision ID: a7b8c9d0e1f2
Revises: f1a2b3c4d5e6
Create Date: 2026-12-17

"""
from typing import Sequence, Union

from alembic import op


revision: str = 'a7b8c9d0e1f2'
down_revision: Union[str, Sequence[str], None] = 'f1a2b3c4d5e6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_status VARCHAR NOT NULL DEFAULT 'N'")
    op.execute("ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_ref_id VARCHAR NULL")
    op.execute("ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_date DATE NULL")


def downgrade() -> None:
    op.execute("ALTER TABLE orders DROP COLUMN IF EXISTS payment_date")
    op.execute("ALTER TABLE orders DROP COLUMN IF EXISTS payment_ref_id")
    op.execute("ALTER TABLE orders DROP COLUMN IF EXISTS payment_status")
