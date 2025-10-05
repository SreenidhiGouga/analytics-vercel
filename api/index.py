from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import numpy as np
import json
import os

app = FastAPI()

# Enable CORS for any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST"],
    allow_headers=["*"],
)

# Load telemetry data once at startup
with open(os.path.join(os.path.dirname(__file__), "..", "q-vercel-latency.json"), "r") as f:
    telemetry = json.load(f)

class MetricsRequest(BaseModel):
    regions: List[str]
    threshold_ms: float

@app.get("/")
def read_root():
    return {"message": "FastAPI latency metrics service is live!"}

@app.post("/api/latency")
def compute_metrics(data: MetricsRequest):
    response = {}
    for region in data.regions:
        records = telemetry.get(region, [])
        if not records:
            response[region] = {"error": "region not found"}
            continue

        latencies = np.array([r["latency_ms"] for r in records])
        uptimes = np.array([r["uptime"] for r in records])

        response[region] = {
            "avg_latency": float(np.mean(latencies)),
            "p95_latency": float(np.percentile(latencies, 95)),
            "avg_uptime": float(np.mean(uptimes)),
            "breaches": int(np.sum(latencies > data.threshold_ms))
        }
    return response
