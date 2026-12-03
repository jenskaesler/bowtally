# -*- coding: utf-8 -*-
"""Club board linked to members via FK instead of free text.

Adds one nullable FK column per board role to club_profile, all pointing at
members.id (SET NULL so deleting a member does not orphan the club profile).
"""
import sqlalchemy as sa
from alembic import op

revision = "0054_club_profile_board_members"
down_revision = "0053_membership_type_fee_group"
branch_labels = None
depends_on = None

_ROLE_COLUMNS = (
    "first_board_member_id",
    "second_board_member_id",
    "treasurer_member_id",
    "secretary_member_id",
    "sports_dir_member_id",
    "bow_ref_member_id",
)


def upgrade():
    with op.batch_alter_table("club_profile") as batch_op:
        for col in _ROLE_COLUMNS:
            batch_op.add_column(sa.Column(col, sa.Integer(), nullable=True))
            batch_op.create_foreign_key(f"club_profile_{col}_fkey", "members", [col], ["id"])


def downgrade():
    with op.batch_alter_table("club_profile") as batch_op:
        for col in _ROLE_COLUMNS:
            batch_op.drop_constraint(f"club_profile_{col}_fkey", type_="foreignkey")
            batch_op.drop_column(col)
