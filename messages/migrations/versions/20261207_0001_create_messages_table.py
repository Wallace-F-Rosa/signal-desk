"""create messages table

Revision ID: 20261207_0001
Revises:
Create Date: 2026-12-07

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20261207_0001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "messages",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.String(length=32),
            server_default="sent",
            nullable=False,
        ),
        sa.CheckConstraint("length(trim(text)) > 0", name="messages_text_not_blank"),
    )
    op.create_index(
        "ix_messages_created_at_id",
        "messages",
        ["created_at", "id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_messages_created_at_id", table_name="messages")
    op.drop_table("messages")
