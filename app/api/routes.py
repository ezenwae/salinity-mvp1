"""API routes (commented)."""
from fastapi import APIRouter, HTTPException, Header, Response
from typing import Optional
import os, io, csv, zipfile
from sqlalchemy import text

from app.core.models import JobRecord, VerifyResult
from app.core.db import get_engine, upsert_job, insert_receipt, get_receipt, model_summary, log
from app.core.receipt import make_receipt, verify

API_KEY = os.getenv("API_KEY", "devkey")
router = APIRouter()

@router.get("/healthz")
def healthz():
    return {"ok": True}

def require_key(x_api_key: Optional[str] = Header(None)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="unauthorized")

@router.post("/v1/jobs/ingest")
def ingest(job: JobRecord, x_api_key: Optional[str] = Header(None)):
    require_key(x_api_key)
    engine = get_engine()
    jobd = job.model_dump()
    receipt = make_receipt(jobd)
    jobd["est_cost_usd"] = receipt["cost"]["amount_usd"]
    jobd["node_price_usd_per_h"] = receipt["provider"]["price_snapshot"]["value"]
    upsert_job(engine, jobd)
    insert_receipt(engine, job.job_id, job.org_id, receipt, receipt["hash"])
    log(engine, actor=job.user or "system", action="ingest", meta={"job_id": job.job_id})
    return receipt

@router.get("/v1/jobs/{job_id}/receipt")
def get_job_receipt(job_id: str):
    engine = get_engine()
    r = get_receipt(engine, job_id)
    if not r:
        raise HTTPException(404, "receipt not found")
    return r

@router.post("/v1/verify", response_model=VerifyResult)
def verify_receipt(receipt: dict):
    ok, calc = verify(receipt)
    if not ok:
        return {"valid": False, "reasons": [f"hash mismatch: expected {calc}, got {receipt.get('hash')}"]}
    return {"valid": True, "reasons": []}

@router.get("/v1/summary")
def summary(org_id: str, days: int = 30):
    engine = get_engine()
    return {"org_id": org_id, "days": days, "by_model": model_summary(engine, org_id, days)}

@router.post("/v1/exports/investor-pack")
def export_pack(org_id: str, days: int = 30):
    engine = get_engine()
    rows = model_summary(engine, org_id, days)
    with engine.begin() as conn:
        recs = conn.execute(text("SELECT job_id, receipt_json FROM receipts WHERE org_id = :o"), {"o": org_id}).fetchall()
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as z:
        jobs_csv = io.StringIO()
        w = csv.writer(jobs_csv)
        w.writerow(["model", "total_cost_usd", "runs"])
        for r in rows:
            w.writerow([r["model"], f'{r["cost"]:.4f}', r["runs"]])
        z.writestr("jobs.csv", jobs_csv.getvalue())
        for job_id, js in recs:
            z.writestr(f"receipts/{job_id}.json", js)
        z.writestr("README.md", "How to verify: POST /v1/verify with any receipt JSON.")
    bio.seek(0)
    return Response(
        content=bio.read(),
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename=salinity_investor_pack_{org_id}.zip"},
    )
