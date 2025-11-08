"""Receipt generation/verification (commented)."""
import json, hashlib, yaml
from typing import Dict

def canonical(obj: dict) -> bytes:
    # stable JSON representation to ensure same hash everywhere
    return json.dumps(obj, separators=(',', ':'), sort_keys=True).encode('utf-8')

def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def load_pricing(gpu_type: str, pricing_path: str = "pricing.yaml") -> Dict:
    data = yaml.safe_load(open(pricing_path))
    p = data["prices"].get(gpu_type)
    if not p:
        raise ValueError(f"Unknown gpu_type for pricing: {gpu_type}")
    return {
        "unit": p["unit"],
        "value": float(p["value"]),
        "as_of": data["as_of"],
        "source": data["source"],
    }

def compute_cost(node_price_usd_per_h: float, duration_s: int, gpu_count: int) -> float:
    # deterministic cost formula
    return node_price_usd_per_h * (duration_s / 3600.0) * gpu_count

def make_receipt(job: dict) -> dict:
    price_snapshot = job.get("price_snapshot") or load_pricing(job["gpu_type"])
    cost = job.get("est_cost_usd")
    if cost is None:
        cost = compute_cost(price_snapshot["value"], job["duration_s"], job.get("gpu_count", 1))

    base = {
        "schema": "salinity.receipt@0.1",
        "org_id": job["org_id"],
        "job_id": job["job_id"],
        "model": job["model"],
        "provider": {
            "name": job.get("provider", "mock"),
            "region": job.get("region"),
            "gpu_type": job["gpu_type"],
            "gpu_count": job.get("gpu_count", 1),
            "price_snapshot": price_snapshot,
        },
        "time": {"start": job["start_ts"], "end": job["end_ts"]},
        "usage": {"duration_s": job["duration_s"], "utilization_avg": job.get("utilization_avg", 1.0)},
        "cost": {"amount_usd": round(cost, 6), "method": "duration*price"},
        "audit": {"normalized_by": "v0.1", "collector": job.get("collector", "mock@0.1")},
    }
    digest = sha256_hex(canonical(base))
    base["hash"] = f"sha256:{digest}"
    return base

def verify(receipt: dict) -> (bool, str):
    r = dict(receipt)
    provided = r.get("hash", "")
    r.pop("hash", None)
    calc = f"sha256:{sha256_hex(canonical(r))}"
    return (calc == provided, calc)
