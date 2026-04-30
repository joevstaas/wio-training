# Quality check — wio_sainte_marie.csv

Pre-ingest pass: Pass 1 (Inventory) + Pass 2 (Syntactic) + a light spatial sanity check that geometries lie in the Western Indian Ocean.

Reproducible script: `wio_sainte_marie.qualitycheck.py` (run with `python3 wio_sainte_marie.qualitycheck.py`).

## 1. Inventory

| Property | Value |
|---|---|
| `file` says | CSV text |
| Size | 1,705 bytes |
| Encoding | UTF-8, no BOM |
| Line endings | LF |
| Rows × cols | 11 × 3 |
| Columns | `name`, `description`, `geometry` |
| Bounding box (lon, lat) | 49.70 → 50.05, −17.40 → −16.80 |

11 rows = 1 polygon + 10 points, as the PRD requires.

## 2. Syntactic findings

**No issues.**

| Check | Result |
|---|---|
| Required columns present | yes (`name`, `description`, `geometry`) |
| Field-count consistency | every row has 3 fields |
| Full-duplicate rows | 0 |
| Duplicate names | 0 |
| Null cells | 0 in any column |
| WKT parse errors | 0 |
| First row is POLYGON | yes |
| Polygon valid | yes |
| Polygon closed (first coord == last) | yes |
| Polygon ring orientation | clockwise (see note below) |
| Rows 2–11 are POINT | yes (no exceptions) |

Note on ring orientation: the polygon ring is clockwise. For ODP's tabular-with-geometry path that's harmless — readers don't depend on winding here. If a downstream consumer ever needs strict GeoJSON-style outer-ring CCW, it's a one-line reverse. Not blocking ingest.

## 3. Spatial sanity (light)

| Check | Result |
|---|---|
| Coordinates inside lon ∈ [−180, 180], lat ∈ [−90, 90] | all 14 distinct coordinates pass |
| Coordinates inside rough WIO bbox (lon 20→80, lat −40→15) | all pass |
| All 10 points fall inside the polygon | yes |

Cross-check: bbox of all geometries (49.70→50.05, −17.40→−16.80) sits over the Sainte Marie Channel, Madagascar — [confirm on OSM](https://www.openstreetmap.org/?mlat=-17.10&mlon=49.86&zoom=10).

## 4. Recommended ODP ingest route

| Field | Recommendation |
|---|---|
| Dataset type | tabular + geometry (rows already carry WKT) |
| Volume class | trivial (< 10k rows) |
| CRS to declare on ingest | EPSG:4326 |
| Geometry column | `geometry` (WKT) |
| Blocking issues | none |
| Pre-ingest transformations | none required |

Hand off ingest mechanics to the `odp-data-ingest` skill (Phase 3).

## 5. Action list

| Prio | Rule | Effect |
|---|---|---|
| — | none | file is clean as-is |

## Next steps

- Approve the CSV as-is and proceed to Phase 3 (ingest)? (yes / no)
- If no: which row(s) do you want to add, edit, or remove?
- (Optional) reverse the polygon ring to outer-CCW before ingest? (yes / no — default no, since it's not required)
