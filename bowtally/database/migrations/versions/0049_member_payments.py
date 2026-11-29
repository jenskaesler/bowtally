# -*- coding: utf-8 -*-
"""Mitglieder: einzelne Beitragszahlungen mit Status

Revision ID: 0049_member_payments
Revises: 0048_member_address_extra_and_fee_groups
Create Date: 2026-11-28
"""
import sqlalchemy as sa
from alembic import op

revision = "0049_member_payments"
down_revision = "0048_member_address_extra_and_fee_groups"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "member_payments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("member_id", sa.Integer(), sa.ForeignKey("members.id", ondelete="CASCADE"),
                  nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("amount", sa.Numeric(8, 2), nullable=False, server_default="0"),
        sa.Column("status", sa.Text(), nullable=False, server_default="offen"),
        sa.Column("period", sa.Text()),
        sa.Column("notes", sa.Text()),
    )
    op.create_index("ix_member_payments_member", "member_payments", ["member_id"])
    # the existing single date becomes the first payment entry
    op.execute("INSERT INTO member_payments (member_id, date, amount, status) "
               "SELECT id, last_payment_date, COALESCE(fee_amount, 0), 'bezahlt' FROM members "
               "WHERE last_payment_date IS NOT NULL")


def downgrade():
    op.drop_index("ix_member_payments_member", table_name="member_payments")
    op.drop_table("member_payments")
