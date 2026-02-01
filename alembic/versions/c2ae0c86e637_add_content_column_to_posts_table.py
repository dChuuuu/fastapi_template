"""add content column to posts table

Revision ID: c2ae0c86e637
Revises: 139de5274b46
Create Date: 2026-01-28 10:50:40.077209

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c2ae0c86e637'
down_revision: Union[str, Sequence[str], None] = '139de5274b46'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('posts', sa.Column('content', sa.String(), nullable=False))
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('posts', 'content')
    pass
