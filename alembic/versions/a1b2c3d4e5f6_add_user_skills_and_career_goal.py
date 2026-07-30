"""add user skills and career_goal columns

Revision ID: a1b2c3d4e5f6
Revises: 5b3137019e53
Create Date: 2026-07-29 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = '5b3137019e53'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('skills', sa.JSON(), nullable=False, server_default='[]'))
    op.add_column('users', sa.Column('career_goal', sa.String(255), nullable=True))


def downgrade() -> None:
    op.drop_column('users', 'career_goal')
    op.drop_column('users', 'skills')
