"""Initial tenant/site telemetry and audit schema.

Revision ID: 0001_platform_foundation
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_platform_foundation"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "tenants",
        sa.Column("id", sa.String(100), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "sites",
        sa.Column("id", sa.String(100), primary_key=True),
        sa.Column("tenant_id", sa.String(100), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("timezone", sa.String(80), nullable=False),
        sa.UniqueConstraint("tenant_id", "id", name="uq_site_tenant_id"),
    )
    op.create_index("ix_sites_tenant_id", "sites", ["tenant_id"])
    op.create_table(
        "telemetry",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("tenant_id", sa.String(100), nullable=False),
        sa.Column("site_id", sa.String(100), nullable=False),
        sa.Column("tag_id", sa.String(200), nullable=False),
        sa.Column("timestamp_utc", sa.String(40), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("unit", sa.String(40), nullable=False),
        sa.Column("quality_flag", sa.String(80), nullable=True),
        sa.Column("provenance", sa.String(30), nullable=False),
        sa.Column("source_id", sa.String(120), nullable=False),
        sa.Column("dataset_version", sa.String(120), nullable=True),
        sa.Column("ingested_at_utc", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_telemetry_tenant_site_time", "telemetry",
                    ["tenant_id", "site_id", "timestamp_utc"])
    op.create_table(
        "audit_events",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("event_time_utc", sa.DateTime(timezone=True), nullable=False),
        sa.Column("actor_id", sa.String(200), nullable=False),
        sa.Column("tenant_id", sa.String(100), nullable=False),
        sa.Column("site_id", sa.String(100), nullable=True),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("resource", sa.String(200), nullable=False),
        sa.Column("outcome", sa.String(30), nullable=False),
        sa.Column("details_json", sa.Text(), nullable=False),
    )
    # PostgreSQL-level append-only protection for audit events.
    op.execute("""
    CREATE OR REPLACE FUNCTION petromind_deny_audit_mutation()
    RETURNS trigger AS $$
    BEGIN
      RAISE EXCEPTION 'audit_events is append-only';
    END;
    $$ LANGUAGE plpgsql;
    """)
    op.execute("""
    CREATE TRIGGER petromind_audit_no_update_delete
    BEFORE UPDATE OR DELETE ON audit_events
    FOR EACH ROW EXECUTE FUNCTION petromind_deny_audit_mutation();
    """)

def downgrade():
    op.execute("DROP TRIGGER IF EXISTS petromind_audit_no_update_delete ON audit_events")
    op.execute("DROP FUNCTION IF EXISTS petromind_deny_audit_mutation()")
    op.drop_table("audit_events")
    op.drop_index("ix_telemetry_tenant_site_time", table_name="telemetry")
    op.drop_table("telemetry")
    op.drop_index("ix_sites_tenant_id", table_name="sites")
    op.drop_table("sites")
    op.drop_table("tenants")
