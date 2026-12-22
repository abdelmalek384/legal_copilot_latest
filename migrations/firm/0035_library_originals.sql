CREATE TABLE library_originals(
 object_id TEXT PRIMARY KEY NOT NULL CHECK(length(object_id)=32),
 document_id INTEGER NOT NULL UNIQUE REFERENCES library_documents(id) ON DELETE RESTRICT,
 firm_id INTEGER NOT NULL, storage_backend TEXT NOT NULL CHECK(storage_backend IN ('local','s3')),
 sha256 TEXT NOT NULL CHECK(length(sha256)=64), byte_size INTEGER NOT NULL CHECK(byte_size BETWEEN 1 AND 15000000),
 state TEXT NOT NULL DEFAULT 'ready' CHECK(state IN ('ready','quarantined')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TRIGGER library_original_scope BEFORE INSERT ON library_originals
WHEN NOT EXISTS (SELECT 1 FROM library_documents d JOIN tenant_database_binding b ON b.firm_id=d.firm_id
 WHERE d.id=NEW.document_id AND d.firm_id=NEW.firm_id)
 OR EXISTS (SELECT 1 FROM original_file_objects WHERE object_id=NEW.object_id)
BEGIN SELECT RAISE(ABORT,'invalid library original binding'); END;
CREATE TRIGGER original_distinct BEFORE INSERT ON original_file_objects
WHEN EXISTS (SELECT 1 FROM library_originals WHERE object_id=NEW.object_id)
BEGIN SELECT RAISE(ABORT,'duplicate original'); END;
CREATE TRIGGER immutable_library_original BEFORE UPDATE OF object_id,document_id,firm_id,sha256,byte_size,created_at ON library_originals
BEGIN SELECT RAISE(ABORT,'immutable library original'); END;
CREATE TRIGGER retain_library_original BEFORE DELETE ON library_originals
BEGIN SELECT RAISE(ABORT,'retained library original'); END;
CREATE TRIGGER immutable_library_content BEFORE UPDATE OF id,firm_id,name,body,search_text,created_by ON library_documents
BEGIN SELECT RAISE(ABORT,'immutable library content'); END;
CREATE TRIGGER retain_library_events BEFORE DELETE ON library_events
BEGIN SELECT RAISE(ABORT,'immutable library history'); END;
CREATE TRIGGER immutable_library_events BEFORE UPDATE ON library_events
BEGIN SELECT RAISE(ABORT,'immutable library history'); END;
CREATE TABLE original_case_moves(
 document_id INTEGER NOT NULL REFERENCES docs(id) ON DELETE RESTRICT,
 version INTEGER NOT NULL, source_case INTEGER NOT NULL, destination_case INTEGER NOT NULL,
 actor INTEGER NOT NULL, sha256 TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(document_id,version)
);
CREATE TRIGGER immutable_original_move BEFORE UPDATE ON original_case_moves
BEGIN SELECT RAISE(ABORT,'immutable transfer history'); END;
CREATE TRIGGER retain_original_move BEFORE DELETE ON original_case_moves
BEGIN SELECT RAISE(ABORT,'immutable transfer history'); END;
