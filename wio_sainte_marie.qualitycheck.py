#!/usr/bin/env python3
"""Pre-ingest quality check for wio_sainte_marie.csv.

Runs Pass 1 (Inventory) + Pass 2 (Syntactic) + a light spatial sanity
check that the WKT geometries parse and lie in the Western Indian Ocean.
"""
from __future__ import annotations

import csv
import json
import subprocess
from pathlib import Path

PATH = Path(__file__).with_name("wio_sainte_marie.csv")

# ---- Pass 1: Inventory --------------------------------------------------
raw = PATH.read_bytes()
size = len(raw)
has_bom = raw.startswith(b"\xef\xbb\xbf")
has_crlf = b"\r\n" in raw

try:
    text = raw.decode("utf-8")
    encoding = "utf-8"
except UnicodeDecodeError as e:
    encoding = f"NOT utf-8: {e}"

file_cmd = subprocess.run(["file", str(PATH)], capture_output=True, text=True).stdout.strip()

import pandas as pd

df = pd.read_csv(PATH)
n_rows, n_cols = df.shape
columns = list(df.columns)

# ---- Pass 2: Syntactic --------------------------------------------------
required = ["name", "description", "geometry"]
missing_cols = [c for c in required if c not in columns]

# Field-count consistency (use csv module to look at every line independently)
field_count_issues = []
with open(PATH, newline="") as f:
    reader = csv.reader(f)
    header = next(reader)
    for i, row in enumerate(reader, start=2):
        if len(row) != len(header):
            field_count_issues.append((i, len(row)))

n_full_dups = int(df.duplicated().sum())
n_name_dups = int(df["name"].duplicated().sum())
nulls = {k: int(v) for k, v in df.isnull().sum().to_dict().items()}

# Geometry parsing
from shapely import wkt
from shapely.geometry.base import BaseGeometry

geoms: list[BaseGeometry | None] = []
geom_errors: list[tuple[int, str]] = []
for idx, row in df.iterrows():
    try:
        geoms.append(wkt.loads(row["geometry"]))
    except Exception as exc:
        geoms.append(None)
        geom_errors.append((int(idx), str(exc)))

first = geoms[0]
first_is_polygon = first is not None and first.geom_type == "Polygon"
poly_valid = bool(first.is_valid) if first_is_polygon else False
poly_closed = False
ring_ccw = None
if first_is_polygon:
    coords = list(first.exterior.coords)
    poly_closed = coords[0] == coords[-1]
    ring_ccw = bool(first.exterior.is_ccw)

non_point_rows = [
    i for i, g in enumerate(geoms[1:], start=1)
    if g is None or g.geom_type != "Point"
]

# ---- Light spatial sanity ----------------------------------------------
def all_xy(g: BaseGeometry | None):
    if g is None:
        return []
    if g.geom_type == "Point":
        return [(g.x, g.y)]
    if g.geom_type == "Polygon":
        return list(g.exterior.coords)
    return []

WIO_BBOX = (20.0, -40.0, 80.0, 15.0)  # rough Western Indian Ocean
oob = []
outside_wio = []
for idx, g in enumerate(geoms):
    for x, y in all_xy(g):
        if not (-180 <= x <= 180 and -90 <= y <= 90):
            oob.append((idx, x, y))
        if not (WIO_BBOX[0] <= x <= WIO_BBOX[2] and WIO_BBOX[1] <= y <= WIO_BBOX[3]):
            outside_wio.append((idx, x, y))

points_outside_polygon = []
if first_is_polygon and poly_valid:
    for i, g in enumerate(geoms[1:], start=1):
        if g is not None and g.geom_type == "Point" and not first.intersects(g):
            points_outside_polygon.append((i, g.x, g.y))

all_xs, all_ys = [], []
for g in geoms:
    for x, y in all_xy(g):
        all_xs.append(x); all_ys.append(y)
bbox = (min(all_xs), min(all_ys), max(all_xs), max(all_ys)) if all_xs else None

report = {
    "inventory": {
        "file_cmd": file_cmd,
        "size_bytes": size,
        "encoding": encoding,
        "has_bom": has_bom,
        "line_endings": "CRLF" if has_crlf else "LF",
        "rows": int(n_rows),
        "cols": int(n_cols),
        "columns": columns,
        "bbox_lon_lat": bbox,
    },
    "syntactic": {
        "missing_required_columns": missing_cols,
        "field_count_issues": field_count_issues,
        "full_duplicate_rows": n_full_dups,
        "duplicate_names": n_name_dups,
        "null_counts": nulls,
        "geometry_parse_errors": geom_errors,
        "first_row_is_polygon": first_is_polygon,
        "polygon_valid": poly_valid,
        "polygon_closed": poly_closed,
        "polygon_ring_ccw": ring_ccw,
        "non_point_rows_after_first": non_point_rows,
    },
    "spatial_sanity": {
        "wio_bbox_used": WIO_BBOX,
        "out_of_range_coords": oob,
        "coords_outside_wio_bbox": outside_wio,
        "points_outside_polygon": points_outside_polygon,
    },
}
print(json.dumps(report, indent=2))
