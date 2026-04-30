# WIO ODP Map

A minimal Next.js + Mapbox GL JS web app that fetches the WIO Sainte Marie Channel dataset from the Ocean Data Platform (ODP) and renders it on an interactive map.

The default dataset is `544c324d-3bee-4bc4-bba7-2acc43b601de` — one study-area polygon plus ten field-style observations (whales, dolphins, turtle, mantas, reef, fishers).

## Prerequisites

- macOS with **Node.js LTS** (18 or 20+)
- A free **Mapbox** account — grab a public token at <https://account.mapbox.com/access-tokens/>
- An **ODP API key** (ask your ODP admin)

## Setup

```bash
cd wio-odp-map
npm install
cp .env.local.example .env.local
```

Open `.env.local` and fill in:

- `NEXT_PUBLIC_MAPBOX_TOKEN` — your Mapbox public token (starts with `pk.`)
- `ODP_API_KEY` — your ODP API key (starts with `sk_`)

Then:

```bash
npm run dev
```

Open <http://localhost:3000>.

You should see the Sainte Marie Channel polygon (light blue, with outline) and ten orange observation points. Click any point for its name and description.

## Changing the dataset

The dataset ID is a single config constant — change it once, save, and the dev server hot-reloads:

```ts
// lib/config.ts
export const DATASET_ID = "544c324d-3bee-4bc4-bba7-2acc43b601de";
```

Replace it with any ODP dataset of the same shape: a tabular dataset with `name`, `description`, and a WKT/WKB `geometry` column.

## How it works

```
Browser
  └→ /api/dataset                              (Next.js route handler)
      └→ ODP /api/table/v2/sdk/select          (Apache Arrow IPC binary)
          └→ apache-arrow → row dicts
              └→ wkx (WKT/WKB → GeoJSON)
                  └→ FeatureCollection JSON
  ←─ FeatureCollection JSON
  └→ mapbox-gl renders polygon + points
```

The ODP API key stays on the server. The browser only ever sees the public Mapbox token and the GeoJSON.

## Project layout

```
app/
  layout.tsx                  minimal root layout
  page.tsx                    one-page UI: header + map
  globals.css                 vanilla CSS, no UI framework
  api/dataset/route.ts        server-side ODP fetch + GeoJSON conversion
components/map/
  index.tsx                   client-only wrapper (manual import, avoids next/dynamic)
  map-view.tsx                mapbox-gl map, polygon + points layers, popups
lib/
  config.ts                   DATASET_ID, ODP_BASE_URL
  odp-client.ts               POST /api/table/v2/sdk/select
  arrow-parser.ts             apache-arrow IPC → row dicts
  geometry-utils.ts           WKT/WKB → GeoJSON via wkx
types/
  wkx.d.ts                    minimal type declarations for wkx
```

## Troubleshooting

- **Map area blank / "Could not load the map"** → check both env vars are in `.env.local`, then **stop and restart** `npm run dev`. Next.js only reads `.env.local` at startup.
- **Polygon shows but points don't (or vice versa)** → open the browser DevTools console; the API route's error message is printed verbatim.
- **`MapboxAccessTokenError`** → the token is missing the `pk.` prefix or is wrong. Get a fresh one from your Mapbox account page.
- **`502 ODP API error 401`** → ODP API key is missing or invalid.
