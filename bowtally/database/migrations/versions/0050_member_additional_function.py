# -*- coding: utf-8 -*-
"""Mitglieder: Kennzeichen "Zusatzfunktion" (schaltet die Funktionen-Liste frei)

Bestandsdaten: Mitglieder mit eingetragenen Funktionen erhalten das Kennzeichen.

Revision ID: 0050_member_additional_function
Revises: 0049_member_payments
Create Date: 2026-11-29
"""
import sqlalchemy as sa
from alembic import op

revision = "0050_member_additional_function"
down_revision = "0049_member_payments"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("members") as batch_op:
        batch_op.add_column(sa.Column("additional_function", sa.Boolean(), nullable=False,
                                      server_default="0"))
    op.execute("UPDATE members SET additional_function = 1 "
               "WHERE id IN (SELECT DISTINCT member_id FROM member_functions)")


def downgrade():
    with op.batch_alter_table("members") as batch_op:
        batch_op.drop_column("additional_function")
