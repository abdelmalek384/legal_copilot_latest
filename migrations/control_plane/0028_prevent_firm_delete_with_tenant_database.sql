-- Defense in depth: a firm with a tenant database must not be deleted by a
-- cascading or otherwise weakened catalog foreign key. Offboarding must first
-- disable and explicitly reconcile the tenant database.
CREATE TRIGGER IF NOT EXISTS firms_no_delete_with_tenant_database
BEFORE DELETE ON firms
WHEN EXISTS (
    SELECT 1 FROM tenant_database_catalog
    WHERE firm_id = OLD.id
)
BEGIN
    SELECT RAISE(ABORT, 'firm has a tenant database; explicit offboarding is required');
END;
