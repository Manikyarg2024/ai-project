CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    source_path TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS processing_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    document_id TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    status TEXT NOT NULL,
    error_details TEXT
);

CREATE TABLE IF NOT EXISTS api_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id TEXT NOT NULL UNIQUE,
    endpoint TEXT NOT NULL,
    started_at TEXT NOT NULL,
    total_latency_ms INTEGER,
    model_version TEXT,
    prompt_version TEXT,
    outcome TEXT NOT NULL,
    error_category TEXT
);

CREATE TABLE IF NOT EXISTS retrieved_source_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id TEXT NOT NULL,
    source_id TEXT NOT NULL,
    score REAL NOT NULL,
    rank INTEGER NOT NULL,
    FOREIGN KEY (request_id) REFERENCES api_requests(request_id)
);