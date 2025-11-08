from app.core.receipt import canonical, sha256_hex, make_receipt, verify

def test_canonical():
    a = {"b":1,"a":2}
    b = {"a":2,"b":1}
    assert canonical(a) == canonical(b)
    assert sha256_hex(canonical(a)) == sha256_hex(canonical(b))

def test_verify_ok():
    job = {
        "job_id": "run_test",
        "org_id": "org_demo",
        "project_id": "p1",
        "model": "mistral-7b-instruct",
        "user": "tester",
        "provider": "mock",
        "region": "us-east-1",
        "gpu_type": "A100-80GB",
        "gpu_count": 1,
        "start_ts": "2025-10-25T17:00:11Z",
        "end_ts": "2025-10-25T17:10:11Z",
        "duration_s": 600,
        "utilization_avg": 0.9
    }
    r = make_receipt(job)
    ok, _ = verify(r)
    assert ok
