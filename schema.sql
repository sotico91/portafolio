-- Profile view counter: one total row + daily unique-visitor keys (hashed, never raw IPs)
CREATE TABLE IF NOT EXISTS counter (id INTEGER PRIMARY KEY CHECK (id = 1), n INTEGER NOT NULL DEFAULT 0);
INSERT OR IGNORE INTO counter (id, n) VALUES (1, 0);
CREATE TABLE IF NOT EXISTS visits (key TEXT PRIMARY KEY, day TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS visits_day ON visits (day);
