CREATE TABLE access_policies(
 user_id INTEGER PRIMARY KEY, scope TEXT NOT NULL CHECK(scope IN ('all','selected','assigned')),
 actions TEXT NOT NULL, version INTEGER NOT NULL CHECK(version>0)
);
CREATE TABLE access_cases(
 user_id INTEGER NOT NULL REFERENCES access_policies(user_id),
 case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
 PRIMARY KEY(user_id,case_id)
);
CREATE TABLE access_clients(
 user_id INTEGER NOT NULL REFERENCES access_policies(user_id),
 client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
 PRIMARY KEY(user_id,client_id)
);
CREATE VIEW effective_members AS
 SELECT m.* FROM members m JOIN cases c ON c.id=m.case_id
 LEFT JOIN access_policies p ON p.user_id=m.user_id
 WHERE p.user_id IS NULL OR p.scope IN ('assigned','all')
 OR EXISTS(SELECT 1 FROM access_cases a WHERE a.user_id=m.user_id AND a.case_id=m.case_id)
 OR EXISTS(SELECT 1 FROM access_clients a WHERE a.user_id=m.user_id AND a.client_id=c.client_id);

CREATE TABLE access_audit(
 id INTEGER PRIMARY KEY, firm_id INTEGER NOT NULL, actor INTEGER NOT NULL, target INTEGER NOT NULL,
 occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, before_json TEXT NOT NULL, after_json TEXT NOT NULL
);
CREATE TRIGGER access_audit_no_update BEFORE UPDATE ON access_audit
 BEGIN SELECT RAISE(ABORT,'access audit immutable'); END;
CREATE TRIGGER access_audit_no_delete BEFORE DELETE ON access_audit
 BEGIN SELECT RAISE(ABORT,'access audit immutable'); END;

-- These flags can only reduce the rights of an existing admin.
CREATE TABLE admin_limits(
 user_id INTEGER PRIMARY KEY, administration INTEGER NOT NULL CHECK(administration IN (0,1)),
 confidential INTEGER NOT NULL CHECK(confidential IN (0,1)),
 version INTEGER NOT NULL CHECK(version>0)
);

CREATE TRIGGER access_audit_scope BEFORE INSERT ON access_audit
 WHEN NOT EXISTS(SELECT 1 FROM tenant_database_binding WHERE singleton=1 AND firm_id=NEW.firm_id)
 BEGIN SELECT RAISE(ABORT,'access audit firm mismatch'); END;
CREATE INDEX access_audit_target ON access_audit(firm_id,target,id DESC);
