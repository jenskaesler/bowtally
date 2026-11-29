# -*- coding: utf-8 -*-
"""Mitglieder: Funktionen (Ämter mit Zeitraum) und Fotoeinwilligung

Revision ID: 0047_member_functions_and_photo_consent
Revises: 0046_member_sports_data
Create Date: 2026-11-28
"""
import sqlalchemy as sa
from alembic import op

revision = "0047_member_functions_and_photo_consent"
down_revision = "0046_member_sports_data"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("members") as batch_op:
        batch_op.add_column(sa.Column("photo_consent", sa.Boolean(), nullable=False,
                                      server_default="0"))
    op.create_table(
        "member_functions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("member_id", sa.Integer(), sa.ForeignKey("members.id", ondelete="CASCADE"),
                  nullable=False),
        sa.Column("function", sa.Text(), nullable=False),
        sa.Column("area", sa.Text()),
        sa.Column("start_date", sa.Date()),
        sa.Column("end_date", sa.Date()),
        sa.Column("notes", sa.Text()),
    )


def downgrade():
    op.drop_table("member_functions")
    with op.batch_alter_table("members") as batch_op:
        batch_op.drop_column("photo_consent")
