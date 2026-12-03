# -*- coding: utf-8 -*-
"""Add is_builtin column to membership_types for default membership types protection."""
import sqlalchemy as sa
from alembic import op

revision = "0055_membership_type_builtin"
down_revision = "0054_club_profile_board_members"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("membership_types") as batch_op:
        batch_op.add_column(sa.Column("is_builtin", sa.Boolean(), nullable=True, default=False, server_default="0"))


def downgrade():
    with op.batch_alter_table("membership_types") as batch_op:
        batch_op.drop_column("is_builtin")
