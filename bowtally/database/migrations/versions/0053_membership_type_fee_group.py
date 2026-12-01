# -*- coding: utf-8 -*-
"""Membership types and fee group relationship

Revision ID: 0053_membership_type_fee_group
Revises: 0052_club_profile_secretary_contact
Create Date: 2026-12-02
"""
import sqlalchemy as sa
from alembic import op

revision = "0053_membership_type_fee_group"
down_revision = "0052_club_profile_secretary_contact"
branch_labels = None
depends_on = None


def upgrade():
    # Create membership_types table
    op.create_table(
        "membership_types",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True, default=True),
        sa.Column("sort_order", sa.Integer(), nullable=True, default=0),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_membership_types_name"), "membership_types", ["name"], unique=True)

    # Add membership_type_id to fee_groups
    with op.batch_alter_table("fee_groups", schema=None) as batch_op:
        batch_op.add_column(sa.Column("membership_type_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            "fee_groups_membership_type_id_fkey",
            "membership_types",
            ["membership_type_id"],
            ["id"],
        )


def downgrade():
    with op.batch_alter_table("fee_groups", schema=None) as batch_op:
        batch_op.drop_constraint("fee_groups_membership_type_id_fkey", type_="foreignkey")
        batch_op.drop_column("membership_type_id")

    op.drop_table("membership_types")