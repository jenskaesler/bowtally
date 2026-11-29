# -*- coding: utf-8 -*-
"""Mitglieder: sportliche Stammdaten

Revision ID: 0046_member_sports_data
Revises: 0045_member_membership_and_fees
Create Date: 2026-11-28
"""
import sqlalchemy as sa
from alembic import op

revision = "0046_member_sports_data"
down_revision = "0045_member_membership_and_fees"
branch_labels = None
depends_on = None

COLUMNS = [
    sa.Column("disciplines", sa.Text()),
    sa.Column("equipment", sa.Text()),
    sa.Column("competition_class", sa.Text()),
    sa.Column("team", sa.Text()),
    sa.Column("performance_level", sa.Text()),
    sa.Column("license_number", sa.Text()),
    sa.Column("competition_eligible", sa.Boolean(), nullable=False, server_default="0"),
    sa.Column("sport_active", sa.Boolean(), nullable=False, server_default="1"),
    sa.Column("coach", sa.Text()),
    sa.Column("referee_qualified", sa.Boolean(), nullable=False, server_default="0"),
    sa.Column("range_officer_qualified", sa.Boolean(), nullable=False, server_default="0"),
]


def upgrade():
    with op.batch_alter_table("members") as batch_op:
        for column in COLUMNS:
            batch_op.add_column(column)


def downgrade():
    with op.batch_alter_table("members") as batch_op:
        for column in reversed(COLUMNS):
            batch_op.drop_column(column.name)
