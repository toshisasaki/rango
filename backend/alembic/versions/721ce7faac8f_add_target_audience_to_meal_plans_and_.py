"""add target_audience to meal_plans and daily_visitors table

Revision ID: 721ce7faac8f
Revises: 80e527efed00
Create Date: 2026-07-26 14:46:18.269030

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '721ce7faac8f'
down_revision: Union[str, Sequence[str], None] = '80e527efed00'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('meal_plans', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('target_audience', sa.String(), nullable=False, server_default='all')
        )
        batch_op.drop_constraint(batch_op.f('uix_meal_plan_slot'), type_='unique')
        batch_op.create_unique_constraint(
            'uix_meal_plan_slot_audience', ['plan_date', 'meal_type', 'target_audience']
        )

    op.create_table(
        'daily_visitors',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('visit_date', sa.Date(), nullable=False),
        sa.Column('adult_visitors', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('child_visitors', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('baby_visitors', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('visit_date'),
    )
    op.create_index(op.f('ix_daily_visitors_id'), 'daily_visitors', ['id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_daily_visitors_id'), table_name='daily_visitors')
    op.drop_table('daily_visitors')

    with op.batch_alter_table('meal_plans', schema=None) as batch_op:
        batch_op.drop_constraint('uix_meal_plan_slot_audience', type_='unique')
        batch_op.create_unique_constraint(batch_op.f('uix_meal_plan_slot'), ['plan_date', 'meal_type'])
        batch_op.drop_column('target_audience')
