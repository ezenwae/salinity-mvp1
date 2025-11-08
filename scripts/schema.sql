-- SQLite schema for Salinity MVP (commented)
CREATE TABLE IF NOT EXISTS jobs (
  job_id TEXT PRIMARY KEY,
  org_id TEXT NOT NULL,
  project_id TEXT,
  model TEXT NOT NULL,
  user TEXT,
  provider TEXT,
  region TEXT,
  gpu_type TEXT,
  gpu_count INTEGER,
  start_ts TEXT,
  end_ts TEXT,
  duration_s INTEGER,
  utilization_avg REAL,
  node_price_usd_per_h REAL,
  est_cost_usd REAL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS receipts (
  job_id TEXT PRIMARY KEY,
  org_id TEXT NOT NULL,
  receipt_json TEXT NOT NULL,
  hash TEXT NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL,
  actor TEXT,
  action TEXT,
  meta TEXT
);
