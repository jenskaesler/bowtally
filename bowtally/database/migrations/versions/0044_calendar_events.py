# -*- coding: utf-8 -*-
"""Kalendertermine aus ICS-Import (keine Turniere)

Neue, leere Tabelle; keine Datenmigration.

Revision ID: 0044_calendar_events
Revises: 0043_announcement_links
Create Date: 2026-11-28
"""
import sqlalchemy as sa
from alembic import op

revision = "0044_calendar_events"
down_revision = "0043_announcement_links"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "calendar_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("uid", sa.Text()),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date()),
        sa.Column("location", sa.Text()),
        sa.Column("created_at", sa.DateTime()),
    )
    op.create_index("ix_calendar_events_date", "calendar_events", ["date"])


def downgrade():
    op.drop_index("ix_calendar_events_date", table_name="calendar_events")
    op.drop_table("calendar_events")
