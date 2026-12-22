CREATE TABLE firm_research_config (
 firm_id INTEGER PRIMARY KEY CHECK(firm_id>0),
 provider TEXT NOT NULL DEFAULT 'offline' CHECK(provider IN ('offline','claude','gemini','local')),
 model TEXT NOT NULL DEFAULT '', endpoint TEXT NOT NULL DEFAULT '',
 encrypted_api_key TEXT NOT NULL DEFAULT '', external_processing_approved INTEGER NOT NULL DEFAULT 0 CHECK(external_processing_approved IN (0,1)),
 monthly_limit INTEGER NOT NULL DEFAULT 0 CHECK(monthly_limit>=0), monthly_used INTEGER NOT NULL DEFAULT 0 CHECK(monthly_used>=0), updated_at TEXT NOT NULL DEFAULT(datetime('now'))
);
