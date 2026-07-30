"""add learning module and user match fields

Revision ID: 5b3137019e53
Revises: 33538fe35dc5
Create Date: 2026-07-29 12:00:50.330856

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5b3137019e53'
down_revision: Union[str, None] = '33538fe35dc5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add columns as nullable first, set defaults, then alter to NOT NULL
    # to handle existing rows without these columns.

    op.add_column('learning_modules', sa.Column('objective', sa.Text(), nullable=True))
    op.add_column('learning_modules', sa.Column('resources', sa.JSON(), nullable=True))
    op.add_column('learning_modules', sa.Column('practice', sa.JSON(), nullable=True))
    op.add_column('learning_modules', sa.Column('mini_project', sa.Text(), nullable=True))
    op.add_column('learning_modules', sa.Column('difficulty', sa.String(length=50), nullable=True))
    op.add_column('learning_modules', sa.Column('motivational_tip', sa.Text(), nullable=True))

    op.execute("UPDATE learning_modules SET objective = '', resources = '[]'::json, practice = '[]'::json, mini_project = '', difficulty = 'Beginner', motivational_tip = 'Keep improving your skills'")
    op.alter_column('learning_modules', 'objective', nullable=False)
    op.alter_column('learning_modules', 'resources', nullable=False)
    op.alter_column('learning_modules', 'practice', nullable=False)
    op.alter_column('learning_modules', 'mini_project', nullable=False)
    op.alter_column('learning_modules', 'difficulty', nullable=False)
    op.alter_column('learning_modules', 'motivational_tip', nullable=False)

    op.add_column('user_matches', sa.Column('missing_skills', sa.JSON(), nullable=True))
    op.add_column('user_matches', sa.Column('ai_reason', sa.Text(), nullable=True))

    op.execute("UPDATE user_matches SET missing_skills = '[]'::json, ai_reason = ''")
    op.alter_column('user_matches', 'missing_skills', nullable=False)
    op.alter_column('user_matches', 'ai_reason', nullable=False)


def downgrade() -> None:
    op.drop_column('user_matches', 'ai_reason')
    op.drop_column('user_matches', 'missing_skills')
    op.drop_column('learning_modules', 'motivational_tip')
    op.drop_column('learning_modules', 'difficulty')
    op.drop_column('learning_modules', 'mini_project')
    op.drop_column('learning_modules', 'practice')
    op.drop_column('learning_modules', 'resources')
    op.drop_column('learning_modules', 'objective')
