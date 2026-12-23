ALTER TABLE firm_research_config ADD COLUMN matter_processing_approved INTEGER NOT NULL DEFAULT 0
    CHECK(matter_processing_approved IN (0,1) AND
          (matter_processing_approved=0 OR (external_processing_approved=1 AND provider!='offline')));
