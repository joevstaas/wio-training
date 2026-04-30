# WIO Training

End-to-end teaching example for the Western Indian Ocean (WIO) course: a small spatial dataset published to the [Ocean Data Platform](https://www.hubocean.earth/) (ODP), then read back from ODP into two artefacts course participants can run themselves — a Google Colab notebook and a local web map.

The dataset covers the **Sainte Marie Channel** between Île Sainte-Marie and the Madagascar mainland: one study-area polygon plus ten field-style observations of humpback whales, dolphins, a green-turtle nest, reef mantas, a coral-reef transect, and a chat with local fishers.

## Project layout

| Path | What it is |
|---|---|
| [`WIO AI-jo plan.md`](./WIO%20AI-jo%20plan.md) | Product spec for the whole pipeline, plus a section of implementation notes captured during the first end-to-end run. **Start here.** |
| `wio_sainte_marie.csv` | The source dataset — 1 polygon + 10 observations, WKT geometry in EPSG:4326. |
| `wio_sainte_marie.qualitycheck.md` / `.py` | Pre-ingest data-quality report and the script that produced it. |
| `wio_sainte_marie.ingest.py` | Idempotent script that ingests the CSV into ODP and attaches it to the course collection. |
| `wio_odp_intro.ipynb` | Beginner-friendly Google Colab notebook: fetches the dataset back from ODP and plots it on a map. |
| `wio_odp_intro.build.py` | Helper that regenerates the notebook (edit cell text here, re-run, commit). |
| [`wio-odp-map/`](./wio-odp-map) | Local Next.js + Mapbox GL JS web app that renders the same dataset with click-popup observations. See its [README](./wio-odp-map/README.md). |

## The dataset on ODP

| | |
|---|---|
| Dataset ID | `544c324d-3bee-4bc4-bba7-2acc43b601de` |
| Collection | `ca60b59d-c66e-4a36-9acf-ffed03243ad9` |

## Quickstart

### Open the Colab notebook (no setup)

1. Go to <https://colab.research.google.com/>.
2. **File → Upload notebook** and pick `wio_odp_intro.ipynb`.
3. Run cells top to bottom. The notebook will ask for your ODP API key (paste once, or save as a Colab Secret named `ODP_API_KEY`).

### Run the local web app

```bash
cd wio-odp-map
npm install
cp .env.local.example .env.local
# fill in NEXT_PUBLIC_MAPBOX_TOKEN and ODP_API_KEY
npm run dev
```

Then open <http://localhost:3000>. Full setup details in [`wio-odp-map/README.md`](./wio-odp-map/README.md).

### Re-run the ingest (rarely needed)

```bash
echo 'ODP_API_KEY=sk_your_key_here' > .env
pip install odp-sdk pyarrow shapely python-dotenv
python3 wio_sainte_marie.ingest.py
```

The ingest is idempotent: if a dataset with the same name already exists it's reused, and the table alter step always runs (so the geometry classification stays activated).

## What you need to bring

| For | What |
|---|---|
| Running the notebook | An ODP API key. |
| Running the web app | An ODP API key + a free [Mapbox public token](https://account.mapbox.com/access-tokens/). |
| Re-running the ingest | An ODP API key with write access to the target collection. |

API keys live in `.env` files that are gitignored — see `.env.local.example` for the template.

## Documentation

- [Product spec + implementation notes](./WIO%20AI-jo%20plan.md) — the canonical reference for what's built and why.
- [Web-app README](./wio-odp-map/README.md) — Next.js setup, troubleshooting, project layout.
