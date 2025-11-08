"""Pydantic models for Salinity MVP."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, List

class JobRecord(BaseModel):
    """One compute job / training run / inference batch.

    This is the input into /v1/jobs/ingest.
    We keep it explicit so data from different providers can be normalized to this.
    """
    job_id: str
    org_id: str
    project_id: Optional[str] = None
    model: str
    user: Optional[str] = None
    provider: str = "mock"
    region: Optional[str] = None
    gpu_type: str
    gpu_count: int = 1
    start_ts: str
    end_ts: str
    duration_s: int
    utilization_avg: float = 1.0
    node_price_usd_per_h: Optional[float] = None
    est_cost_usd: Optional[float] = None

class Receipt(BaseModel):
    """Immutable, verifiable view of a job."""
    schema: str = "salinity.receipt@0.1"
    org_id: str
    job_id: str
    model: str
    provider: Dict
    time: Dict
    usage: Dict
    cost: Dict
    audit: Dict
    hash: str

class VerifyResult(BaseModel):
    valid: bool
    reasons: Optional[List[str]] = Field(default_factory=list)
