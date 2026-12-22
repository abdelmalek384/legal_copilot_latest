CREATE TABLE user_schedule_preferences (
    -- User identities live in the control database, not the firm database.
    user_id INTEGER PRIMARY KEY CHECK(user_id > 0),
    preferred_view TEXT NOT NULL DEFAULT 'calendar' CHECK(preferred_view IN ('calendar','cards','list')),
    density TEXT NOT NULL DEFAULT 'comfortable' CHECK(density IN ('compact','comfortable')),
    font_size INTEGER NOT NULL DEFAULT 16 CHECK(font_size BETWEEN 12 AND 24),
    sidebar_expanded INTEGER NOT NULL DEFAULT 1 CHECK(sidebar_expanded IN (0,1)),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
-- Priority is persisted for schedule filtering while preserving existing tasks.
ALTER TABLE tasks ADD COLUMN priority TEXT NOT NULL DEFAULT 'normal'
    CHECK(priority IN ('low','normal','high','urgent'));
ALTER TABLE sessions ADD COLUMN priority TEXT NOT NULL DEFAULT 'normal'
    CHECK(priority IN ('low','normal','high','urgent'));
CREATE TABLE user_saved_schedule_views (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL CHECK(user_id > 0),
    name TEXT NOT NULL CHECK(length(trim(name)) BETWEEN 1 AND 100),
    filters_json TEXT NOT NULL DEFAULT '{}',
    pinned INTEGER NOT NULL DEFAULT 0 CHECK(pinned IN (0,1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(user_id, name)
);
CREATE INDEX idx_user_saved_schedule_views_owner ON user_saved_schedule_views(user_id,pinned DESC,name,id);

CREATE TABLE schedule_preparation (
    id INTEGER PRIMARY KEY,
    case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    activity_type TEXT NOT NULL CHECK(activity_type IN ('task','hearing','deadline')),
    activity_id INTEGER NOT NULL,
    owner_user_id INTEGER NOT NULL CHECK(owner_user_id > 0),
    personal_notes TEXT NOT NULL DEFAULT '',
    shared_notes TEXT NOT NULL DEFAULT '',
    checklist_json TEXT NOT NULL DEFAULT '[]',
    document_ids_json TEXT NOT NULL DEFAULT '[]',
    contact_ids_json TEXT NOT NULL DEFAULT '[]',
    reminder_json TEXT NOT NULL DEFAULT '{}',
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(activity_type,activity_id,owner_user_id)
);
CREATE INDEX idx_schedule_preparation_case ON schedule_preparation(case_id,activity_type,activity_id);
