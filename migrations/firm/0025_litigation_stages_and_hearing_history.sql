-- Preserve case-level party roles without deriving them from the client profile.
-- @add-column-if-missing cases plaintiff
ALTER TABLE cases ADD COLUMN plaintiff TEXT NOT NULL DEFAULT '';

-- @add-column-if-missing cases defendant
ALTER TABLE cases ADD COLUMN defendant TEXT NOT NULL DEFAULT '';

CREATE TABLE case_litigation_stages (
    id INTEGER PRIMARY KEY,
    case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    stage_order INTEGER NOT NULL CHECK(stage_order > 0),
    stage_type TEXT NOT NULL CHECK(stage_type IN ('first_instance','appeal','cassation','other')),
    proceeding_name TEXT NOT NULL DEFAULT '',
    case_number TEXT NOT NULL DEFAULT '',
    case_year TEXT NOT NULL DEFAULT '',
    circuit TEXT NOT NULL DEFAULT '',
    court TEXT NOT NULL DEFAULT '',
    created_by INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(case_id, stage_order)
);
CREATE INDEX idx_case_litigation_stages_case_order
    ON case_litigation_stages(case_id, stage_order, id);

-- Historical sessions are retained with no assigned stage; stage assignment is
-- never inferred from legacy case metadata or hearing dates.
-- @add-column-if-missing sessions litigation_stage_id
ALTER TABLE sessions ADD COLUMN litigation_stage_id INTEGER REFERENCES case_litigation_stages(id) ON DELETE SET NULL;

-- @add-column-if-missing sessions decision
ALTER TABLE sessions ADD COLUMN decision TEXT NOT NULL DEFAULT '';

-- @add-column-if-missing sessions status
ALTER TABLE sessions ADD COLUMN status TEXT NOT NULL DEFAULT 'scheduled'
    CHECK(status IN ('scheduled','completed','adjourned','cancelled'));

-- @add-column-if-missing sessions created_by
ALTER TABLE sessions ADD COLUMN created_by INTEGER;

-- @add-column-if-missing sessions adjourned_to_session_id
ALTER TABLE sessions ADD COLUMN adjourned_to_session_id INTEGER REFERENCES sessions(id) ON DELETE SET NULL;

UPDATE sessions SET status='completed' WHERE done=1 AND status='scheduled';

CREATE TABLE case_hearing_history (
    id INTEGER PRIMARY KEY,
    case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    session_id INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    related_session_id INTEGER REFERENCES sessions(id) ON DELETE SET NULL,
    event_type TEXT NOT NULL CHECK(event_type IN ('created','details_updated','adjourned')),
    reason TEXT NOT NULL DEFAULT '',
    previous_date TEXT NOT NULL DEFAULT '',
    next_date TEXT NOT NULL DEFAULT '',
    previous_note TEXT NOT NULL DEFAULT '',
    next_note TEXT NOT NULL DEFAULT '',
    previous_decision TEXT NOT NULL DEFAULT '',
    next_decision TEXT NOT NULL DEFAULT '',
    actor_user_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX idx_case_hearing_history_case_id
    ON case_hearing_history(case_id, id DESC);
CREATE INDEX idx_case_hearing_history_session_id
    ON case_hearing_history(session_id, id DESC);

CREATE TRIGGER sessions_litigation_stage_scope_insert
BEFORE INSERT ON sessions
WHEN NEW.litigation_stage_id IS NOT NULL AND NOT EXISTS (
    SELECT 1 FROM case_litigation_stages s
    WHERE s.id=NEW.litigation_stage_id AND s.case_id=NEW.case_id
)
BEGIN
    SELECT RAISE(ABORT, 'session stage does not belong to case');
END;

CREATE TRIGGER sessions_litigation_stage_scope_update
BEFORE UPDATE OF case_id, litigation_stage_id ON sessions
WHEN NEW.litigation_stage_id IS NOT NULL AND NOT EXISTS (
    SELECT 1 FROM case_litigation_stages s
    WHERE s.id=NEW.litigation_stage_id AND s.case_id=NEW.case_id
)
BEGIN
    SELECT RAISE(ABORT, 'session stage does not belong to case');
END;

CREATE TRIGGER sessions_adjournment_scope_update
BEFORE UPDATE OF case_id, adjourned_to_session_id ON sessions
WHEN NEW.adjourned_to_session_id IS NOT NULL AND NOT EXISTS (
    SELECT 1 FROM sessions next
    WHERE next.id=NEW.adjourned_to_session_id AND next.case_id=NEW.case_id
)
BEGIN
    SELECT RAISE(ABORT, 'adjourned hearing does not belong to case');
END;

CREATE TRIGGER case_hearing_history_scope_insert
BEFORE INSERT ON case_hearing_history
WHEN NOT EXISTS (
    SELECT 1 FROM sessions s WHERE s.id=NEW.session_id AND s.case_id=NEW.case_id
) OR (
    NEW.related_session_id IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM sessions s WHERE s.id=NEW.related_session_id AND s.case_id=NEW.case_id
    )
)
BEGIN
    SELECT RAISE(ABORT, 'hearing history scope mismatch');
END;

CREATE TRIGGER case_hearing_history_no_update
BEFORE UPDATE ON case_hearing_history
BEGIN
    SELECT RAISE(ABORT, 'hearing history is immutable');
END;

CREATE TRIGGER case_hearing_history_no_delete
BEFORE DELETE ON case_hearing_history
WHEN EXISTS (SELECT 1 FROM sessions s WHERE s.id=OLD.session_id)
BEGIN
    SELECT RAISE(ABORT, 'hearing history is immutable');
END;
