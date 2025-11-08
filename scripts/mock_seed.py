import os, random, datetime, httpx

API = os.getenv("API", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", "devkey")

MODELS = ["llama-3-8b-finetune","mistral-7b-instruct","clip-vision-enc","rerank-small"]
USERS = ["emmanuel","gailand","alice","bob"]
GPU_TYPES = ["A100-80GB","H100-80GB"]

def make_job(i: int):
    dur = random.randint(300, 3600)
    start = datetime.datetime.utcnow() - datetime.timedelta(minutes=random.randint(0,120))
    end = start + datetime.timedelta(seconds=dur)
    return {
        "job_id": f"run_{i:04d}",
        "org_id": "org_demo",
        "project_id": "p1",
        "model": random.choice(MODELS),
        "user": random.choice(USERS),
        "provider": "mock",
        "region": "us-east-1",
        "gpu_type": random.choice(GPU_TYPES),
        "gpu_count": random.choice([1,1,2]),
        "start_ts": start.replace(microsecond=0).isoformat() + "Z",
        "end_ts": end.replace(microsecond=0).isoformat() + "Z",
        "duration_s": dur,
        "utilization_avg": round(random.uniform(0.5, 0.98), 2),
    }

def main(n=25):
    with httpx.Client(timeout=10.0) as client:
        for i in range(1, n+1):
            job = make_job(i)
            r = client.post(f"{API}/v1/jobs/ingest", headers={"x-api-key": API_KEY}, json=job)
            r.raise_for_status()
            print("INGESTED", job["job_id"], "->", r.json()["cost"]["amount_usd"])

if __name__ == "__main__":
    main(25)
