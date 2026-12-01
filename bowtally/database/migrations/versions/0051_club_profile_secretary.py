# -*- coding: utf-8 -*-
"""Club profile: add secretary and membership type fields

Revision ID: 0051_club_profile_secretary
Revises: 0050_member_additional_function
Create Date: 2026-12-01
"""
import sqlalchemy as sa
from alembic import op

revision = "0051_club_profile_secretary"
down_revision = "0050_member_additional_function"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("club_profile") as batch_op:
        batch_op.add_column(sa.Column("secretary_fname", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("secretary_lname", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("membership_type", sa.String(), nullable=True))


def downgrade():
    with op.batch_alter_table("club_profile") as batch_op:
        batch_op.drop_column("membership_type")
        batch_op.drop_column("secretary_lname")
        batch_op.drop_column("secretary_fname")
