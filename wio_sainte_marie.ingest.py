#!/usr/bin/env python3
"""Ingest wio_sainte_marie.csv into ODP as one or more tabular datasets.

The same rows are written to each dataset in DATASETS below; this is how we
publish the same content under different names / data collections (e.g. one
public-facing course dataset and one task-tracking copy).

Idempotent: if a dataset with the same name already exists, its existing
table is reused rather than recreated.
"""
from __future__ import annotations

import csv
import os
import uuid
from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import requests
from dotenv import load_dotenv
from odp.catalog_v2 import get_dataset_meta_by_name
from odp.client import Client

HERE = Path(__file__).parent
CSV_PATH = HERE / "wio_sainte_marie.csv"


@dataclass(frozen=True)
class DatasetSpec:
    name: str
    description: str
    collection_id: str


DATASETS: list[DatasetSpec] = [
    DatasetSpec(
        name="WIO Sainte Marie Channel — Whales & Co.",
        description=(
            "Spatial dataset for the WIO course: Sainte Marie Channel study area "
            "(Madagascar) and 10 field-style observations spanning humpback whales, "
            "spinner and bottlenose dolphins, green turtles, reef mantas, coral reef "
            "transects, and an artisanal-fisheries encounter. Geometry is WKT in "
            "EPSG:4326 (one POLYGON, ten POINT)."
        ),
        collection_id="ca60b59d-c66e-4a36-9acf-ffed03243ad9",
    ),
    DatasetSpec(
        name="Task 1 AI-Jo",
        description=(
            "Task 1 deliverable for the AI-Jo track of the WIO course. Same content "
            "as the public Sainte Marie Channel dataset (1 study-area polygon + 10 "
            "field-style observations, WKT in EPSG:4326), surfaced under the task "
            "collection so it can be reviewed alongside the other Task 1 outputs."
        ),
        collection_id="3c89e6b1-6bae-4b4f-83c3-4cbcec908e09",
    ),
]


def schema() -> pa.Schema:
    return pa.schema(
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


def read_rows() -> list[dict]:
    rows: list[dict] = []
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
    return rows


def ingest_one(client: Client, spec: DatasetSpec) -> dict:
    existing = get_dataset_meta_by_name(client, spec.name)
    if existing:
        dataset_id = existing.id
        created_now = False
    else:
        res = client._request(
            requests.Request(
                method="POST",
                url=client.base_url + "/api/catalog/v2/datasets",
                json={"name": spec.name, "description": spec.description},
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
                    + f"/api/catalog/v2/data-collections/{spec.collection_id}/datasets/{dataset_id}"
                ),
            ),
            retry=False,
        )
        attach.raise_for_status()
        created_now = True

    ds = client.dataset(dataset_id)
    s = schema()

    table_exists = ds.table.schema() is not None
    if not table_exists:
        ds.table.create(s)
    # `create` stores the column metadata but does not activate the spatial
    # classification; without this `alter` the portal map view stays hidden.
    # We always re-apply alter so reruns keep the classification active even
    # if someone has touched the schema in the portal in the meantime.
    ds.table.alter(s)

    if not table_exists:
        rows = read_rows()
        with ds as tx:
            tx.insert(rows)
        with open(CSV_PATH, "rb") as f:
            file_id = ds.files.upload(CSV_PATH.name, f)
        rows_inserted: int | str = len(rows)
    else:
        # Existing table: leave the data alone. Re-running the ingest is
        # for refreshing the schema / geometry classification, not the rows.
        file_id = None
        rows_inserted = "(unchanged)"

    return {
        "name": spec.name,
        "dataset_id": dataset_id,
        "created_now": created_now,
        "table_existed": table_exists,
        "collection_id": spec.collection_id,
        "rows_inserted": rows_inserted,
        "file_id": file_id,
    }


def main() -> None:
    load_dotenv(HERE / ".env")
    api_key = os.environ.get("ODP_API_KEY")
    if not api_key or api_key.startswith("PASTE_"):
        raise SystemExit("ODP_API_KEY missing or still set to placeholder in .env")

    client = Client(api_key=api_key)

    print("=" * 60)
    for spec in DATASETS:
        result = ingest_one(client, spec)
        print(f"Dataset name  : {result['name']}")
        print(f"Dataset ID    : {result['dataset_id']}")
        print(f"Created now?  : {result['created_now']}")
        print(f"Table existed : {result['table_existed']}")
        print(f"Collection    : {result['collection_id']}")
        print(f"Rows inserted : {result['rows_inserted']}")
        print(f"Raw file ID   : {result['file_id']}")
        print("=" * 60)


if __name__ == "__main__":
    main()
