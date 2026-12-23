-- Existing memberships retain their role-based access. Invite acceptance opts into deny-by-default.
ALTER TABLE firm_memberships ADD COLUMN requires_access_policy INTEGER NOT NULL DEFAULT 0
    CHECK(requires_access_policy IN (0,1));
