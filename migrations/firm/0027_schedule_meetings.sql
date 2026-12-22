CREATE TABLE schedule_meetings (
 id INTEGER PRIMARY KEY,
 case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
 created_by INTEGER NOT NULL CHECK(created_by>0),
 assignee INTEGER,
 title TEXT NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 200),
 starts_at TEXT NOT NULL,
 ends_at TEXT NOT NULL,
 location TEXT NOT NULL DEFAULT '',
 notes TEXT NOT NULL DEFAULT '',
 status TEXT NOT NULL DEFAULT 'scheduled' CHECK(status IN ('scheduled','completed','cancelled')),
 priority TEXT NOT NULL DEFAULT 'normal' CHECK(priority IN ('low','normal','high','urgent')),
 related_hearing_id INTEGER REFERENCES sessions(id) ON DELETE SET NULL,
 created_at TEXT NOT NULL DEFAULT (datetime('now')),
 CHECK(ends_at>=starts_at)
);
CREATE INDEX idx_schedule_meetings_case_date ON schedule_meetings(case_id,starts_at,id);
CREATE TABLE schedule_contacts (
 id INTEGER PRIMARY KEY,
 case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
 name TEXT NOT NULL CHECK(length(trim(name)) BETWEEN 1 AND 200),
 role TEXT NOT NULL DEFAULT '',
 phone TEXT NOT NULL DEFAULT '',
 email TEXT NOT NULL DEFAULT '',
 notes TEXT NOT NULL DEFAULT '',
 created_by INTEGER NOT NULL CHECK(created_by>0),
 created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
