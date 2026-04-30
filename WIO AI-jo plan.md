# PRD: Create Spatial CSV Dataset (Polygon + Observations) for ODP Ingestion

## 1. Purpose
Create a single CSV file representing a spatial dataset to be uploaded to the Ocean Data Platform (ODP). The dataset must include:
- One polygon defining a study area in the Western Indian Ocean (WIO)
- Multiple point observations within that area

The output will be reviewed and edited by the user before ingestion into ODP and inclusion in a predefined data collection. Ingestion must be performed using the relevant ODP skills (no ad-hoc SDK code).

After ingestion, two artifacts must be produced from the same dataset:

1. A **Google Colab notebook** that fetches the dataset back from ODP and plots it on a map. The notebook is for course participants in the WIO network and must be didactic, heavily commented, and runnable end-to-end with zero local setup.
2. A **local interactive web app** built with Mapbox GL JS that visualizes the same dataset on an interactive map. The app must use a simple tech stack and run locally on macOS with one command.

---

## 2. Scope

### In Scope
- Generate a valid CSV file
- Include one polygon feature (first row)
- Include 10 point observation features (subsequent rows)
- Use WKT geometry format
- Include meaningful, semi-personal observation descriptions
- Run a data-quality / exploration pass on the CSV using the `odp-data-exploration` skill before ingest
- Pause for an explicit user review step where rows can be added, edited, or removed
- Ingest into ODP using the `odp-data-ingest` skill
- Add the resulting dataset to the predefined collection
- Produce a Google Colab notebook (`.ipynb`) that fetches the dataset from ODP and plots it on a map, built with the `odp-data-consume` skill
- Produce a local Mapbox-based web app that visualizes the same dataset, built with the `mapbox-odp-maps` skill and runnable locally on macOS

### Out of Scope
- Hand-rolled API calls or custom SDK scripts that bypass the ODP skills
- Fully automated end-to-end ingestion with no human review
- Deploying the web app to a hosted environment (local-only for this PRD)
- Authentication, multi-user features, or backend services beyond what the Mapbox + ODP fetch requires

---

## 3. Dataset Requirements

### 3.1 File Format
- Format: CSV
- Encoding: UTF-8
- Delimiter: Comma
- Header row required

### 3.2 Columns
| Column       | Type   | Description |
|--------------|--------|-------------|
| name         | string | Name of the feature |
| description  | string | Description of the feature or observation |
| geometry     | string | Geometry in WKT format |

---

## 4. Geometry Requirements

### 4.1 General
- Use WKT (Well-Known Text) format
- Coordinate order: longitude latitude
- Coordinate system: WGS84 (EPSG:4326)

### 4.2 Polygon (Row 1)
- Must be the first row in the CSV
- Geometry type: POLYGON
- Must be closed (first and last coordinate identical)

Example:
POLYGON((39.2 -6.0, 39.4 -6.0, 39.4 -6.2, 39.2 -6.2, 39.2 -6.0))

### 4.3 Observations (Rows 2–11)
- Geometry type: POINT
- Must fall within or near the polygon
- Total: 10 observations (initial draft — final count is decided by the user during review)

Example:
POINT(39.32 -6.12)

---

## 5. Content Requirements

### 5.1 Polygon Row
- name: Human-readable study area name
- description: Brief explanation of the study area

### 5.2 Observation Rows
Each observation must:
- Have a unique and descriptive name
- Include a short, natural-language description
- Feel slightly personal and field-based

---

## 6. Validation Criteria

- Valid CSV format
- Header row present
- First row is a valid polygon
- Polygon is closed
- All geometries valid WKT
- Coordinates in correct order (lon, lat)
- After user review: at least 1 polygon row + ≥ 1 observation row

---

## 7. Workflow

The workflow has five explicit phases. Each phase must complete before the next begins. Phase 4 and Phase 5 may be done in either order once Phase 3 is finished, but both must be completed.

### Phase 1 — Generate
1. Generate the CSV file according to sections 3–5.
2. Run the `odp-data-exploration` skill on the generated CSV to:
   - Confirm structural validity (columns, encoding, header)
   - Confirm WKT geometries parse and lie in the expected WIO region
   - Surface any issues to fix before review

### Phase 2 — User review (mandatory pause)
3. Present the CSV contents to the user (rendered as a table) and explicitly ask whether to:
   - Add new observation rows
   - Edit existing rows (name, description, geometry)
   - Remove rows
   - Approve as-is
4. Apply the user's edits and re-run `odp-data-exploration` if geometries or structure changed.
5. Do **not** proceed to Phase 3 until the user has explicitly approved the final CSV.

### Phase 3 — Ingest
6. Use the `odp-data-ingest` skill to upload the approved CSV to ODP.
7. Add the resulting dataset to collection:
   `ca60b59d-c66e-4a36-9acf-ffed03243ad9`
8. Report back the dataset ID and a link/reference for verification.

### Phase 4 — Build the Colab notebook
9. Use the `odp-data-consume` skill to determine the correct ODP SDK / STAC pattern for fetching the dataset that was just ingested.
10. Generate a `.ipynb` notebook (see section 8 for content requirements).
11. Embed the dataset ID from Phase 3 so the notebook works out of the box.
12. Verify the notebook is syntactically valid (cells parse, imports resolve).
13. Hand the `.ipynb` file to the user for upload to Google Colab.

### Phase 5 — Build the local Mapbox web app
14. Use the `mapbox-odp-maps` skill to scaffold the project (project layout, dependencies, dynamic imports, CSS loading, geometry conversion, layer management).
15. Wire the app to fetch the dataset from ODP using the patterns from `odp-data-consume`. The dataset ID from Phase 3 must be the default.
16. Implement the map view (see section 9 for content requirements).
17. Document local setup in a short `README.md`: how to install dependencies, where to put the Mapbox token, and the single command to start the dev server.
18. Verify the app starts on `localhost`, loads the dataset, and renders the polygon + points without console errors.

---

## 8. Colab Notebook Requirements

### 8.1 Audience and tone
- Target audience: WIO course participants with **little to no Python or programming background**.
- Tone: friendly, explanatory, never assumes prior knowledge.
- Every code cell is preceded by a markdown cell that explains, in plain English:
  - What this step does
  - Why we are doing it
  - What the user should expect to see in the output

### 8.2 Structure (cell order)
1. **Title + introduction** (markdown) — what ODP is, what the notebook will do, and a one-sentence summary of the dataset.
2. **How to run this notebook** (markdown) — "Click the ▶ button on the left of each cell, top to bottom. If something breaks, just re-run the cell."
3. **Install dependencies** (code) — `pip install` for the ODP SDK and plotting libraries, with comments explaining each package.
4. **Imports** (code) — with a comment next to each import describing what the library does.
5. **Authenticate / connect to ODP** (markdown + code) — explain that ODP is a remote service and we need a connection.
6. **Fetch the dataset** (markdown + code) — use the pattern recommended by the `odp-data-consume` skill; the dataset ID from Phase 3 is hard-coded in a clearly labeled variable at the top of the cell.
7. **Inspect the data** (markdown + code) — show the first few rows (`head()`) and describe what each column means.
8. **Plot on a map** (markdown + code) — render the polygon and the points on an interactive map (e.g. `folium` or `geopandas.explore`). The polygon and points must be visually distinguishable (different colors / styling), and points should show their `name` and `description` on hover or click.
9. **Try it yourself** (markdown) — a short "exercises" section suggesting small, safe modifications (e.g. change the map style, filter points by description keyword).
10. **Where to learn more** (markdown) — links to ODP docs and a one-line pointer back to this course.

### 8.3 Pedagogical rules
- No clever one-liners. Prefer multiple short, named steps over chained expressions.
- Variables get descriptive names (`study_area_polygon`, not `p`).
- No silent failures: if something can fail (missing auth, dataset not found), the cell prints a clear, beginner-friendly error message explaining what to check.
- No environment assumptions beyond a fresh Google Colab runtime — anything else must be installed in the dependencies cell.
- Output of every cell should be small enough to read on a laptop screen.

### 8.4 Deliverable
- A single `.ipynb` file in the project directory (suggested name: `wio_odp_intro.ipynb`).
- The file opens cleanly in Google Colab via "File → Upload notebook" with no edits required.

---

## 9. Local Web App Requirements

### 9.1 Tech stack
- Built with the `mapbox-odp-maps` skill (Mapbox GL JS + Next.js as recommended by that skill).
- Keep the stack minimal: no extra UI frameworks, no state-management libraries, no auth, no backend other than what `mapbox-odp-maps` and `odp-data-consume` patterns require.
- Mapbox access token loaded from a local `.env.local` file (never committed). The README must clearly state where to get a free token and where to paste it.
- Node.js LTS, package manager: `npm` (no monorepos, no workspaces).

### 9.2 Run-locally requirements
- Setup is exactly: `npm install` → add token to `.env.local` → `npm run dev` → open `http://localhost:3000`.
- Works on a fresh macOS install with Node.js LTS already present. No Docker, no system-level installs, no global CLI tools beyond Node + npm.
- Dataset ID from Phase 3 is hard-coded as a default in a clearly labeled config constant so the app works out of the box; the user can change it without hunting through the codebase.

### 9.3 Map content
- Centered on the study-area polygon at an appropriate zoom level on first load.
- Renders the polygon as a filled, semi-transparent layer with a visible outline.
- Renders the point observations on top, visually distinct from the polygon.
- Clicking a point opens a popup showing its `name` and `description`.
- Sensible Mapbox base style (e.g. `streets-v12` or `outdoors-v12`).
- Loading and error states are handled with simple, visible UI feedback (a spinner / message — no silent failures).

### 9.4 Code quality
- Follow the conventions in the `mapbox-odp-maps` skill, especially around dynamic imports, CSS loading, and geometry conversion — these are the common pitfalls that skill exists to avoid.
- One page is enough; no router complexity needed.
- A short `README.md` covers: prerequisites, setup, how to run, where to put the Mapbox token, and how to change the dataset ID.

### 9.5 Deliverable
- A self-contained project folder in the working directory (suggested name: `wio-odp-map/`).
- Runs locally on macOS via `npm run dev` and renders the polygon + points without console errors.

---

## 10. Skills To Use

- `odp-data-exploration` — for the pre-ingest QC pass on the CSV (Phase 1 step 2, and re-run after edits in Phase 2).
- `odp-data-ingest` — for the upload and collection assignment (Phase 3). Do not substitute this with hand-written SDK code.
- `odp-data-consume` — for designing the fetch logic in both the Colab notebook (Phase 4) and the web app (Phase 5). The data-loading code must follow the patterns from this skill.
- `mapbox-odp-maps` — for scaffolding and implementing the local web app (Phase 5). The map setup, dynamic imports, CSS loading, geometry conversion, and layer management must follow this skill's patterns.

---

## 11. Success Criteria

- The CSV passes `odp-data-exploration` checks
- The user has explicitly approved the final CSV after the review step
- `odp-data-ingest` completes successfully
- Polygon renders correctly in ODP
- Points display correctly in ODP
- Dataset is attached to the target collection and is understandable and reusable
- The Colab notebook runs end-to-end on a fresh Google Colab runtime with no manual edits, and renders the polygon + points on a map
- A non-programmer can follow the notebook from top to bottom and understand what each cell does
- The local web app starts with `npm install && npm run dev`, opens at `http://localhost:3000`, and renders the polygon + points on a Mapbox map without console errors
- Clicking a point shows its name and description; the polygon is visually distinct from the points

---

## 12. Implementation notes (from the first end-to-end run, 2026-04-30)

These are gotchas that weren't obvious from the skill docs and that would otherwise need rediscovering on every future run. They supplement (not replace) the skill files.

### 12.1 Artifacts produced by this run

| Artifact | Path |
|---|---|
| Source CSV (1 polygon + 10 observations, Sainte Marie Channel) | `wio_sainte_marie.csv` |
| QC report + reproducible script | `wio_sainte_marie.qualitycheck.md`, `wio_sainte_marie.qualitycheck.py` |
| Idempotent ingest script (reuses dataset by name) | `wio_sainte_marie.ingest.py` |
| ODP dataset ID | `544c324d-3bee-4bc4-bba7-2acc43b601de` |
| ODP collection (target) | `ca60b59d-c66e-4a36-9acf-ffed03243ad9` |
| Colab notebook + rebuild helper | `wio_odp_intro.ipynb`, `wio_odp_intro.build.py` |
| Local Next.js + Mapbox web app | `wio-odp-map/` |
| Project secrets (gitignored) | `.env`, `wio-odp-map/.env.local` |

### 12.2 ODP ingest — `create()` is not enough; you must also `alter()`

The `odp-data-ingest` skill says to set `isGeometry: 1`, `index: 1`, and `class: geometry` as PyArrow field metadata. **`ds.table.create(schema)` stores that metadata but does not activate the spatial classification on the server.** Symptom: ingest succeeds, the table is browsable in the portal, but the **map view never appears** — only the tabular preview. Diagnostic: column-level `class` reads as `null` in `ds.table.analyze()` even though the schema metadata is present, and `gis_properties.is_ogc_features: true` is set on the dataset.

**Fix:** call `ds.table.alter(schema)` with the same schema immediately after `ds.table.create(schema)`. `alter` re-registers the table on the server and is what activates the geometry classification (and computes the spatial bbox). This is now baked into `wio_sainte_marie.ingest.py`.

### 12.3 Tile provider — OpenStreetMap blocks Colab

Colab's notebook iframe doesn't send a `Referer` that OSM's volunteer tile servers accept. Symptom: every tile shows a "403 / Access blocked / Referer is required by tile usage policy of OpenStreetMap's volunteer-run servers" warning instead of map imagery.

**Fix:** for any folium map embedded in Colab, default to `tiles='CartoDB positron'` (clean light grey) — or `'CartoDB dark_matter'` / `'CartoDB voyager'`. CartoDB tiles have no Referer requirement and work out of the box.

### 12.4 ODP Python SDK auto-decodes geometry to shapely; the REST endpoint returns WKT

Once `class: geometry` is activated on a column, the **Python SDK** transparently decodes the geometry column to **shapely shapes** when iterating `cursor.dataframes()` — not to WKT strings. Code that does `wkt.loads(row['geometry'])` will throw `TypeError: Expected bytes or string, got Polygon`.

**Fix in Python:**
```python
from shapely.geometry.base import BaseGeometry

def to_shape(value):
    return value if isinstance(value, BaseGeometry) else wkt.loads(value)
```

The **REST endpoint** (`POST /api/table/v2/sdk/select?table_id=…`), used by the Next.js web app, still returns the geometry as a WKT string inside Apache Arrow IPC binary, so `wkx.Geometry.parse(...)` works directly there. The shapely auto-decode is a Python-SDK-only behaviour.

### 12.5 Colab authentication — Secrets first, getpass fallback

The friendliest pattern for non-programmer participants is **Colab Secrets first, `getpass` fallback**:

```python
try:
    from google.colab import userdata
    api_key = userdata.get('ODP_API_KEY')
except Exception:
    api_key = getpass('ODP API key: ')
```

Returning users only paste the key once (when setting up the secret); first-timers can paste interactively without having to learn the secrets UI.

### 12.6 Next.js + Mapbox — repeating skill points worth re-emphasising

- `next.config.ts` MUST set `transpilePackages: ["mapbox-gl"]` and `serverExternalPackages: ["apache-arrow"]`.
- Do NOT use `next/dynamic` with `ssr: false` — Next 15/16 + Turbopack throws a false-positive "Missing html/body tags" error. Use a manual `useEffect` + `import()` wrapper instead.
- Mixed geometry types in one FeatureCollection (1 POLYGON + 10 POINT) need **two separate sources/layers**. Mapbox doesn't style a single layer across geometry types. The web app splits features by `geometry.type` after fetch and creates `wio-polygon` + `wio-points` sources.
- ODP auth header is `Authorization: ApiKey {key}` — **not** `Bearer {key}`.
- ODP tabular endpoint is `POST /api/table/v2/sdk/select?table_id={id}`; the response is Apache Arrow IPC binary, not JSON.
- `.env.local` is read by Next.js **only at dev-server startup**. After editing, stop and restart `npm run dev`.

### 12.7 Port 3000 may already be in use

Next.js silently falls back to 3001 (or higher) if 3000 is busy, which contradicts the README ("opens at `http://localhost:3000`"). Before running `npm run dev`, check with `lsof -i :3000 -P -n`. If a stale `next dev` from a previous session holds it, kill that PID before starting.

### 12.8 Updated workflow deltas (against section 7)

- **Phase 3, step 6** — after `ds.table.create(schema)`, also call `ds.table.alter(schema)` with the same schema. Without this the dataset ingests but the portal map view stays hidden (see 12.2).
- **Phase 4, step 12** — in addition to syntactic validation of the `.ipynb`, **smoke-test the data path locally** (fetch + map build) using the same code the notebook runs. Three real bugs surfaced this way that would otherwise have hidden behind the interactive Colab auth: tile-provider 403 (12.3), shapely-vs-WKT type mismatch (12.4), and pandas `.str.slice` on a non-string column.
- **Phase 5, step 18** — also `curl http://localhost:3000/api/dataset` to confirm the server-side ODP fetch works *before* worrying about the Mapbox token. The token only matters for tile rendering; the data path works without it. The full home page should also return HTTP 200 in dev mode (compile errors show up there).
