#!/usr/bin/env python3
"""Ingest wio_sainte_marie.csv into ODP as a tabular dataset with WKT geometry,
and attach it to the WIO course collection.

Idempotent: if a dataset with the same name already exists, it is reused.
"""
from __future__ import annotations

import csv
import os
import uuid
from pathlib import Path

import pyarrow as pa
import requests
from dotenv import load_dotenv
from odp.catalog_v2 import get_dataset_meta_by_name
from odp.client import Client

HERE = Path(__file__).parent
CSV_PATH = HERE / "wio_sainte_marie.csv"

DATASET_NAME = "WIO Sainte Marie Channel — Whales & Co."
DATASET_DESCRIPTION = (
    "Spatial dataset for the WIO course: Sainte Marie Channel study area "
    "(Madagascar) and 10 field-style observations spanning humpback whales, "
    "spinner and bottlenose dolphins, green turtles, reef mantas, coral reef "
    "transects, and an artisanal-fisheries encounter. Geometry is WKT in "
    "EPSG:4326 (one POLYGON, ten POINT)."
)
COLLECTION_UID = "ca60b59d-c66e-4a36-9acf-ffed03243ad9"


def main() -> None:
    load_dotenv(HERE / ".env")
    api_key = os.environ.get("ODP_API_KEY")
    if not api_key or api_key.startswith("PASTE_"):
        raise SystemExit("ODP_API_KEY missing or still set to placeholder in .env")

    client = Client(api_key=api_key)

    existing = get_dataset_meta_by_name(client, DATASET_NAME)
    if existing:
        dataset_id = existing.id
        created_now = False
    else:
        res = client._request(
            requests.Request(
                method="POST",
                url=client.base_url + "/api/catalog/v2/datasets",
                json={"name": DATASET_NAME, "description": DATASET_DESCRIPTION},
            ),
            retry=False,
        )
        res.raise_for_status()
        dataset_id = res.json()["id"]

        attach = client._request(
            requests.Request(
                method="POST",
                url=(
                    client.base_url
                    + f"/api/catalog/v2/data-collections/{COLLECTION_UID}/datasets/{dataset_id}"
                ),
            ),
            retry=False,
        )
        attach.raise_for_status()
        created_now = True

    ds = client.dataset(dataset_id)

    schema = pa.schema(
        [
            pa.field("id", pa.string(), nullable=False),
            pa.field(
                "name",
                pa.string(),
                nullable=True,
                metadata={"description": "Name of the feature"},
            ),
            pa.field(
                "description",
                pa.string(),
                nullable=True,
                metadata={"description": "Field-style description of the feature/observation"},
            ),
            pa.field(
                "geometry",
                pa.string(),
                nullable=True,
                metadata={
                    "isGeometry": "1",
                    "index": "1",
                    "class": "geometry",
                    "description": "WKT geometry in EPSG:4326 (POLYGON for the study area, POINT for observations)",
                },
            ),
        ]
    )
    ds.table.create(schema)
    # `create` stores the column metadata but does not activate the spatial
    # classification; without this `alter` the portal map view stays hidden.
    ds.table.alter(schema)

    rows = []
    with open(CSV_PATH, newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(
                {
                    "id": str(uuid.uuid4()),
                    "name": r["name"],
                    "description": r["description"],
                    "geometry": r["geometry"],
                }
            )

    with ds as tx:
        tx.insert(rows)

    with open(CSV_PATH, "rb") as f:
        file_id = ds.files.upload(CSV_PATH.name, f)

    print("=" * 60)
    print(f"Dataset ID    : {dataset_id}")
    print(f"Dataset name  : {DATASET_NAME}")
    print(f"Created now?  : {created_now}")
    print(f"Collection    : {COLLECTION_UID}")
    print(f"Rows inserted : {len(rows)}")
    print(f"Raw file ID   : {file_id}")


if __name__ == "__main__":
    main()
