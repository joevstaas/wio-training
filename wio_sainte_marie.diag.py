#!/usr/bin/env python3
"""Diagnose the geometry column metadata for the WIO dataset on ODP."""
from __future__ import annotations

import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from odp.client import Client

DATASET_ID = "544c324d-3bee-4bc4-bba7-2acc43b601de"

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")
client = Client(api_key=os.environ["ODP_API_KEY"])
ds = client.dataset(DATASET_ID)

# Schema as stored on ODP
schema = ds.table.schema()
print("=== Stored schema (per-column metadata) ===")
if schema is None:
    print("(no schema)")
else:
    for f in schema:
        meta = {k.decode(): v.decode() for k, v in (f.metadata or {}).items()}
        print(f"  {f.name:12} type={f.type}  meta={meta}")
print()

# Stats — does the geometry column show as 'geometry'?
try:
    stats = ds.table.stats()
    print("=== Stats ===")
    print(json.dumps(stats.__dict__ if hasattr(stats, "__dict__") else stats, default=str, indent=2))
except Exception as e:
    print(f"stats failed: {e}")
print()

# OGC Features endpoint — does the dataset expose a /collections entry, and what is its spatial extent?
candidates = [
    f"/api/ogc/v1/collections/{DATASET_ID}",
    f"/api/ogc/v1/collections/{DATASET_ID}/items?limit=1",
]
for ep in candidates:
    try:
        r = client._request(
            requests.Request(method="GET", url=client.base_url + ep), retry=False
        )
        print(f"=== GET {ep} -> {r.status_code} ===")
        body = r.text
        try:
            print(json.dumps(json.loads(body), indent=2)[:1500])
        except Exception:
            print(body[:500])
        print()
    except Exception as e:
        print(f"GET {ep} failed: {e}\n")
