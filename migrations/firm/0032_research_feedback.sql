-- Prior approvals have neither evidence hashes nor a matter boundary.
UPDATE approved_research_knowledge SET status='invalidated';
ALTER TABLE approved_research_knowledge ADD COLUMN case_id INTEGER;
ALTER TABLE approved_research_knowledge ADD COLUMN original_question TEXT;
CREATE TABLE research_feedback(
 knowledge_id INTEGER NOT NULL REFERENCES approved_research_knowledge(id),
 user_id INTEGER NOT NULL,
 vote INTEGER NOT NULL CHECK(vote IN (-1,1)),
 PRIMARY KEY(knowledge_id,user_id)
);
