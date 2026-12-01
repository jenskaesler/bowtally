# -*- coding: utf-8 -*-
"""Club profile: add secretary phone/email (fname/lname already exist from 0051)

Revision ID: 0052_club_profile_secretary_contact
Revises: 0051_club_profile_secretary
Create Date: 2026-12-01
"""
import sqlalchemy as sa
from alembic import op

revision = "0052_club_profile_secretary_contact"
down_revision = "0051_club_profile_secretary"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("club_profile") as batch_op:
        batch_op.add_column(sa.Column("secretary_phone", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("secretary_email", sa.String(), nullable=True))


def downgrade():
    with op.batch_alter_table("club_profile") as batch_op:
        batch_op.drop_column("secretary_email")
        batch_op.drop_column("secretary_phone")
