# -*- coding: utf-8 -*-
"""Mitglieder: Vereinsmitgliedschaft und Beitragsdaten

Bestandsdaten: membership_status aus active/cancelled_on abgeleitet.

Revision ID: 0045_member_membership_and_fees
Revises: 0044_calendar_events
Create Date: 2026-11-28
"""
import sqlalchemy as sa
from alembic import op

revision = "0045_member_membership_and_fees"
down_revision = "0044_calendar_events"
branch_labels = None
depends_on = None

COLUMNS = [
    sa.Column("membership_status", sa.Text(), nullable=False, server_default="aktiv"),
    sa.Column("membership_type", sa.Text()),
    sa.Column("department", sa.Text()),
    sa.Column("association_name", sa.Text()),
    sa.Column("association_member_number", sa.Text()),
    sa.Column("dual_membership_note", sa.Text()),
    sa.Column("fee_group", sa.Text()),
    sa.Column("fee_amount", sa.Numeric(8, 2)),
    sa.Column("fee_exempt", sa.Boolean(), nullable=False, server_default="0"),
    sa.Column("fee_exempt_reason", sa.Text()),
    sa.Column("payment_method", sa.Text()),
    sa.Column("payment_interval", sa.Text()),
    sa.Column("last_payment_date", sa.Date()),
    sa.Column("payment_status", sa.Text(), nullable=False, server_default="offen"),
]


def upgrade():
    with op.batch_alter_table("members") as batch_op:
        for column in COLUMNS:
            batch_op.add_column(column)
    op.execute("UPDATE members SET membership_status = 'ausgetreten' "
               "WHERE active = 0 OR (cancelled_on IS NOT NULL AND cancelled_on <= date('now'))")


def downgrade():
    with op.batch_alter_table("members") as batch_op:
        for column in reversed(COLUMNS):
            batch_op.drop_column(column.name)
