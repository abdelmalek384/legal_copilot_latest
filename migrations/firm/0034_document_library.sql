CREATE TABLE library_documents(
 id INTEGER PRIMARY KEY, firm_id INTEGER NOT NULL,
 client_id INTEGER REFERENCES clients(id), case_id INTEGER REFERENCES cases(id),
 category TEXT NOT NULL, name TEXT NOT NULL, body TEXT NOT NULL, search_text TEXT NOT NULL,
 created_by INTEGER NOT NULL, version INTEGER NOT NULL DEFAULT 1,
 CHECK(client_id IS NULL OR case_id IS NULL)
);
CREATE INDEX library_location ON library_documents(firm_id,client_id,case_id,category);
CREATE TABLE library_events(
 id INTEGER PRIMARY KEY, document_id INTEGER NOT NULL REFERENCES library_documents(id),
 version INTEGER NOT NULL, actor INTEGER NOT NULL, client_id INTEGER, case_id INTEGER,
 category TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(document_id,version)
);
