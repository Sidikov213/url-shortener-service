from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "1a2b3c4d5e6f"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "links",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("original_url", sa.Text(), nullable=False),
        sa.Column("short_id", sa.String(length=8), nullable=False),
        sa.Column("clicks", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )

    op.create_unique_constraint("uq_links_short_id", "links", ["short_id"])


def downgrade() -> None:
    op.drop_constraint("uq_links_short_id", "links", type_="unique")
    op.drop_table("links")

