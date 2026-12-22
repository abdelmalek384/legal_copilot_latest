ALTER TABLE tasks ADD COLUMN follow_up_of_type TEXT CHECK(follow_up_of_type IS NULL OR follow_up_of_type IN ('hearing','meeting'));
ALTER TABLE tasks ADD COLUMN follow_up_of_id INTEGER;
CREATE INDEX idx_tasks_follow_up ON tasks(follow_up_of_type,follow_up_of_id);
