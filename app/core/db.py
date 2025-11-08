"""SQLite helpers for MVP."""
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
import json, os, pathlib

DB_PATH = os.getenv("DB_PATH", "app/data/salinity.db")

def get_engine() -> Engine:
    pathlib.Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    return create_engine(f"sqlite:///{DB_PATH}", future=True)

def upsert_job(engine: Engine, job: dict):
    sql = text("""
    INSERT INTO jobs (job_id, org_id, project_id, model, user, provider, region, gpu_type, gpu_count,
                      start_ts, end_ts, duration_s, utilization_avg, node_price_usd_per_h, est_cost_usd)
    VALUES (:job_id, :org_id, :project_id, :model, :user, :provider, :region, :gpu_type, :gpu_count,
            :start_ts, :end_ts, :duration_s, :utilization_avg, :node_price_usd_per_h, :est_cost_usd)
    ON CONFLICT(job_id) DO UPDATE SET
      org_id=excluded.org_id, project_id=excluded.project_id, model=excluded.model, user=excluded.user,
      provider=excluded.provider, region=excluded.region, gpu_type=excluded.gpu_type, gpu_count=excluded.gpu_count,
      start_ts=excluded.start_ts, end_ts=excluded.end_ts, duration_s=excluded.duration_s,
      utilization_avg=excluded.utilization_avg, node_price_usd_per_h=excluded.node_price_usd_per_h,
      est_cost_usd=excluded.est_cost_usd
    """)
    with engine.begin() as conn:
        conn.execute(sql, job)

def insert_receipt(engine: Engine, job_id: str, org_id: str, receipt_json: dict, hash_hex: str):
    sql = text("""
    INSERT INTO receipts (job_id, org_id, receipt_json, hash) VALUES (:job_id, :org_id, :receipt_json, :hash)
    ON CONFLICT(job_id) DO UPDATE SET receipt_json=excluded.receipt_json, hash=excluded.hash
    """)
    with engine.begin() as conn:
        conn.execute(sql, {
            "job_id": job_id,
            "org_id": org_id,
            "receipt_json": json.dumps(receipt_json, separators=(',', ':'), sort_keys=True),
            "hash": hash_hex
        })

def get_receipt(engine: Engine, job_id: str):
    sql = text("SELECT receipt_json FROM receipts WHERE job_id = :job_id")
    with engine.begin() as conn:
        row = conn.execute(sql, {"job_id": job_id}).fetchone()
        return json.loads(row[0]) if row else None

def log(engine: Engine, actor: str, action: str, meta: dict):
    sql = text("INSERT INTO audit_log (ts, actor, action, meta) VALUES (datetime('now'), :actor, :action, :meta)")
    with engine.begin() as conn:
        conn.execute(sql, {"actor": actor, "action": action, "meta": json.dumps(meta)})

def model_summary(engine: Engine, org_id: str, days: int = 30):
    sql = text("""
    SELECT model, sum(est_cost_usd) AS cost, count(*) AS runs
    FROM jobs
    WHERE org_id = :org_id AND datetime(start_ts) >= datetime('now', :window)
    GROUP BY model
    ORDER BY cost DESC
    """)
    with engine.begin() as conn:
        rows = conn.execute(sql, {"org_id": org_id, "window": f"-{days} days"}).mappings().all()
        return [dict(r) for r in rows]
