# -*- coding: utf-8 -*-
"""Mitglieder: Adresszusatz; Beitragsgruppen als eigene Stammdaten

Bestandsdaten: vorhandene Beitragsgruppen-Texte werden als Gruppe angelegt.

Revision ID: 0048_member_address_extra_and_fee_groups
Revises: 0047_member_functions_and_photo_consent
Create Date: 2026-11-28
"""
import sqlalchemy as sa
from alembic import op

revision = "0048_member_address_extra_and_fee_groups"
down_revision = "0047_member_functions_and_photo_consent"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("members") as batch_op:
        batch_op.add_column(sa.Column("address_extra", sa.Text()))
    op.create_table(
        "fee_groups",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.Text(), nullable=False, unique=True),
        sa.Column("amount", sa.Numeric(8, 2), nullable=False, server_default="0"),
        sa.Column("interval", sa.Text()),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
    )
    op.execute("INSERT INTO fee_groups (name, amount) "
               "SELECT DISTINCT fee_group, COALESCE(MAX(fee_amount), 0) FROM members "
               "WHERE fee_group IS NOT NULL AND TRIM(fee_group) <> '' GROUP BY fee_group")


def downgrade():
    op.drop_table("fee_groups")
    with op.batch_alter_table("members") as batch_op:
        batch_op.drop_column("address_extra")
