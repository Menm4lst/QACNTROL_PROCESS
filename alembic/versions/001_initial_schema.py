"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2026-01-19 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=100), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('role', sa.Enum('Admin', 'Tester', 'Viewer', name='userrole'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)

    # Create apps table
    op.create_table(
        'apps',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('path', sa.String(length=500), nullable=False),
        sa.Column('directory_group', sa.Enum('AESA', 'PESOS', name='directorygroup'), nullable=False),
        sa.Column('importance_tier', sa.Enum('Essential', 'Important', 'Normal', name='importancetier'), nullable=False),
        sa.Column('status', sa.Enum('Pending', 'OK', 'FAIL', 'Blocked', name='appstatus'), nullable=False),
        sa.Column('lifecycle', sa.Enum('Active', 'Deprecated', 'Retired', 'Archived', name='lifecycle'), nullable=False),
        sa.Column('license_required', sa.Boolean(), nullable=False),
        sa.Column('license_notes', sa.Text(), nullable=True),
        sa.Column('kb_link', sa.String(length=500), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('last_tested_at', sa.Date(), nullable=True),
        sa.Column('revalidate_every_days', sa.Integer(), nullable=False),
        sa.Column('next_due_at', sa.Date(), nullable=True),
        sa.Column('retired_at', sa.Date(), nullable=True),
        sa.Column('retired_reason', sa.String(length=255), nullable=True),
        sa.Column('retired_detail', sa.Text(), nullable=True),
        sa.Column('replacement_app_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['replacement_app_id'], ['apps.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_apps_id'), 'apps', ['id'], unique=False)
    op.create_index(op.f('ix_apps_name'), 'apps', ['name'], unique=False)
    op.create_index(op.f('ix_apps_path'), 'apps', ['path'], unique=True)
    op.create_index(op.f('ix_apps_directory_group'), 'apps', ['directory_group'], unique=False)
    op.create_index(op.f('ix_apps_importance_tier'), 'apps', ['importance_tier'], unique=False)
    op.create_index(op.f('ix_apps_status'), 'apps', ['status'], unique=False)
    op.create_index(op.f('ix_apps_lifecycle'), 'apps', ['lifecycle'], unique=False)
    op.create_index(op.f('ix_apps_last_tested_at'), 'apps', ['last_tested_at'], unique=False)
    op.create_index(op.f('ix_apps_next_due_at'), 'apps', ['next_due_at'], unique=False)

    # Create test_runs table
    op.create_table(
        'test_runs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('app_id', sa.Integer(), nullable=False),
        sa.Column('tested_at', sa.DateTime(), nullable=False),
        sa.Column('tester', sa.String(length=100), nullable=False),
        sa.Column('environment', sa.String(length=255), nullable=True),
        sa.Column('result', sa.Enum('OK', 'FAIL', 'Blocked', name='testresult'), nullable=False),
        sa.Column('detail', sa.Text(), nullable=False),
        sa.Column('evidence', sa.String(length=500), nullable=True),
        sa.Column('kb_version', sa.String(length=100), nullable=True),
        sa.ForeignKeyConstraint(['app_id'], ['apps.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_test_runs_id'), 'test_runs', ['id'], unique=False)
    op.create_index(op.f('ix_test_runs_app_id'), 'test_runs', ['app_id'], unique=False)
    op.create_index(op.f('ix_test_runs_tested_at'), 'test_runs', ['tested_at'], unique=False)
    op.create_index(op.f('ix_test_runs_result'), 'test_runs', ['result'], unique=False)

    # Create audit_log table
    op.create_table(
        'audit_log',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('actor', sa.String(length=100), nullable=False),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('entity_type', sa.String(length=50), nullable=False),
        sa.Column('entity_id', sa.Integer(), nullable=True),
        sa.Column('details', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_audit_log_id'), 'audit_log', ['id'], unique=False)
    op.create_index(op.f('ix_audit_log_actor'), 'audit_log', ['actor'], unique=False)
    op.create_index(op.f('ix_audit_log_action'), 'audit_log', ['action'], unique=False)
    op.create_index(op.f('ix_audit_log_created_at'), 'audit_log', ['created_at'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_audit_log_created_at'), table_name='audit_log')
    op.drop_index(op.f('ix_audit_log_action'), table_name='audit_log')
    op.drop_index(op.f('ix_audit_log_actor'), table_name='audit_log')
    op.drop_index(op.f('ix_audit_log_id'), table_name='audit_log')
    op.drop_table('audit_log')
    
    op.drop_index(op.f('ix_test_runs_result'), table_name='test_runs')
    op.drop_index(op.f('ix_test_runs_tested_at'), table_name='test_runs')
    op.drop_index(op.f('ix_test_runs_app_id'), table_name='test_runs')
    op.drop_index(op.f('ix_test_runs_id'), table_name='test_runs')
    op.drop_table('test_runs')
    
    op.drop_index(op.f('ix_apps_next_due_at'), table_name='apps')
    op.drop_index(op.f('ix_apps_last_tested_at'), table_name='apps')
    op.drop_index(op.f('ix_apps_lifecycle'), table_name='apps')
    op.drop_index(op.f('ix_apps_status'), table_name='apps')
    op.drop_index(op.f('ix_apps_importance_tier'), table_name='apps')
    op.drop_index(op.f('ix_apps_directory_group'), table_name='apps')
    op.drop_index(op.f('ix_apps_path'), table_name='apps')
    op.drop_index(op.f('ix_apps_name'), table_name='apps')
    op.drop_index(op.f('ix_apps_id'), table_name='apps')
    op.drop_table('apps')
    
    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')
