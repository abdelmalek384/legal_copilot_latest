CREATE TABLE research_reviews(
 id INTEGER PRIMARY KEY, firm_id INTEGER NOT NULL,
 case_id INTEGER REFERENCES cases(id) ON DELETE CASCADE,
 submitted_by INTEGER NOT NULL, payload TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected')),
 reviewed_by INTEGER, reason TEXT, knowledge_id INTEGER REFERENCES approved_research_knowledge(id),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, reviewed_at TEXT
);
CREATE INDEX pending_research ON research_reviews(firm_id,status,case_id,id);
