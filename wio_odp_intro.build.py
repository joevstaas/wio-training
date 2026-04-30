#!/usr/bin/env python3
"""Build wio_odp_intro.ipynb — a beginner-friendly Colab notebook that
fetches the WIO Sainte Marie dataset from ODP and plots it on a map.

Run once: `python3 wio_odp_intro.build.py` -> writes wio_odp_intro.ipynb.
Edit cell text below and re-run to regenerate the notebook.
"""
from __future__ import annotations

import json
from pathlib import Path

DATASET_ID = "f80d34db-c75e-4fa9-8f1b-f25290890dfd"            # primary: "Task 1 AI-Jo"
FALLBACK_DATASET_ID = "544c324d-3bee-4bc4-bba7-2acc43b601de"   # original Sainte Marie dataset
OUT = Path(__file__).with_name("wio_odp_intro.ipynb")


def md(*lines: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": _split(lines),
    }


def code(*lines: str) -> dict:
    return {
        "cell_type": "code",
        "metadata": {},
        "execution_count": None,
        "outputs": [],
        "source": _split(lines),
    }


def _split(lines: tuple[str, ...]) -> list[str]:
    """Convert positional args (each one or more lines) into the list-of-lines
    format Jupyter expects: every entry except the last carries a trailing \\n."""
    text = "\n".join(lines)
    if not text:
        return []
    parts = text.split("\n")
    return [p + "\n" for p in parts[:-1]] + [parts[-1]]


cells: list[dict] = [
    md(
        "# WIO Ocean Data — A Gentle Tour",
        "",
        "Welcome! This notebook is for participants of the Western Indian Ocean (WIO) course.",
        "",
        "We'll connect to the **Ocean Data Platform (ODP)**, ask it for a small dataset about whales, dolphins, turtles, and reefs around Île Sainte-Marie (Madagascar), and draw an interactive map.",
        "",
        "**What ODP is.** The Ocean Data Platform is an online place where ocean datasets are stored. With the right key, anyone can ask ODP for data and use it for science, teaching, or storytelling.",
        "",
        "**The dataset.** One study-area polygon and ten field-style observations from the Sainte Marie Channel — humpback whales, spinner and bottlenose dolphins, a green turtle nest, reef mantas, a coral reef transect, and a chat with local fishers.",
        "",
        "**What this notebook does.** Connects to ODP → asks for the dataset → shows it as a table → draws an interactive map.",
    ),
    md(
        "## How to run this notebook",
        "",
        "The notebook is made of *cells*. Some are text (like this one), some are code.",
        "",
        "To run a code cell, click the small **▶ play button** on its left. The cell runs and Colab moves to the next one.",
        "",
        "**Go from top to bottom, in order.** Each cell builds on the ones before it.",
        "",
        "If something looks broken — that's normal. Re-run the cell. If it still doesn't work, use the menu **Runtime → Restart runtime** and start again from the top.",
    ),
    md(
        "## Step 1 — Install the libraries we need",
        "",
        "Colab starts as a fresh Python environment. Before we can do anything, we install a few helper libraries:",
        "",
        "- **odp-sdk** — talks to the Ocean Data Platform",
        "- **shapely** — understands shapes (polygons, points)",
        "- **folium** — draws interactive maps in the notebook",
        "- **pandas** — handles tables (like Excel, but inside Python)",
        "",
        "The `!pip install` line tells Colab to install them. You'll see some text scroll by — that's normal. Wait until it stops.",
    ),
    code(
        "!pip install --quiet odp-sdk shapely folium pandas",
        "print('Libraries installed.')",
    ),
    md(
        "## Step 2 — Bring the libraries into our notebook",
        "",
        "`import` is how Python brings in a library you've installed. Each line below loads one tool.",
    ),
    code(
        "import pandas as pd                # tables",
        "import folium                      # interactive maps",
        "from shapely import wkt            # convert text like 'POINT(49.86 -17.10)' into a real point",
        "from odp.client import Client      # the ODP client",
        "",
        "print('Imports ready.')",
    ),
    md(
        "## Step 3 — Connect to the Ocean Data Platform",
        "",
        "ODP is a remote service. To talk to it, you need an **API key** — like a password just for programs.",
        "",
        "Your course instructor should have given you one. **Don't share it publicly.**",
        "",
        "You can either:",
        "- Paste it once when the cell below asks you to (simplest), **or**",
        "- Save it as a *Colab Secret* named `ODP_API_KEY` (the key icon in the left sidebar). The notebook will pick it up automatically every time you open it.",
    ),
    code(
        "from getpass import getpass",
        "",
        "# Try Colab's Secrets store first (most convenient if you've set it up)",
        "odp_api_key = None",
        "try:",
        "    from google.colab import userdata",
        "    odp_api_key = userdata.get('ODP_API_KEY')",
        "    print('Found your ODP API key in Colab Secrets.')",
        "except Exception:",
        "    pass  # no Colab Secrets — we'll ask interactively",
        "",
        "# Fall back to asking interactively",
        "if not odp_api_key:",
        "    print('Paste your ODP API key below, then press Enter.')",
        "    print(\"(The key will be hidden as you paste it — that's a safety feature.)\")",
        "    odp_api_key = getpass('ODP API key: ')",
        "",
        "odp = Client(api_key=odp_api_key)",
        "print(f'Connected to ODP at {odp.base_url}')",
    ),
    md(
        "## Step 4 — Ask ODP for our dataset",
        "",
        "Every dataset on ODP has a unique ID. The cell below uses the ID for our WIO Sainte Marie dataset.",
        "",
        "If you ever want to look at a different dataset, just change the value of `DATASET_ID`.",
    ),
    code(
        f'DATASET_ID = "{DATASET_ID}"  # primary',
        "",
        "# FALLBACK — the original public version of the same data. If the primary",
        "# dataset above ever becomes unavailable, change DATASET_ID to this value.",
        f'FALLBACK_DATASET_ID = "{FALLBACK_DATASET_ID}"',
        "",
        "try:",
        "    dataset = odp.dataset(DATASET_ID)",
        "",
        "    # ODP sends data in batches. For a small dataset like ours there's usually just one,",
        "    # but the loop below handles datasets of any size.",
        "    all_rows = []",
        "    for batch in dataset.table.select().dataframes():",
        "        for _, row in batch.iterrows():",
        "            all_rows.append({",
        "                'name': row['name'],",
        "                'description': row['description'],",
        "                'geometry': row['geometry'],  # may be a shapely shape OR a WKT string",
        "            })",
        "",
        "    print(f'Got {len(all_rows)} rows from ODP.')",
        "except Exception as fetch_error:",
        "    print('Something went wrong while fetching the dataset.')",
        "    print(f'  Technical detail: {fetch_error}')",
        "    print()",
        "    print('Things to check:')",
        "    print('  - Did you paste your API key correctly in Step 3?')",
        "    print('  - Is the DATASET_ID above the right one? (Ask your instructor if unsure.)')",
        "    print(\"  - Does your account have access to the dataset's collection?\")",
        "    raise",
    ),
    md(
        "## Step 5 — Look at the data",
        "",
        "Before we draw anything, let's see what came back. We'll show it as a small table.",
        "",
        "The **first row** is the study area polygon — a shape covering the channel between Île Sainte-Marie and the mainland. The remaining ten rows are individual **observations**.",
    ),
    code(
        "# Make a pandas table from our rows",
        "table = pd.DataFrame(all_rows)",
        "",
        "# Shorten the geometry text so the table fits the screen.",
        "# (Geometries print as 'POINT (...)' or 'POLYGON (...)' — that's the WKT form.)",
        "preview = table.copy()",
        "preview['geometry'] = preview['geometry'].apply(lambda g: str(g)[:60] + '…')",
        "preview",
    ),
    md(
        "## Step 6 — Draw the map",
        "",
        "Now the fun part. We turn each row's geometry text into a real shape, then draw them on an interactive map:",
        "",
        "- The **study area** is a light-blue rectangle covering the channel.",
        "- Each **observation** is an orange marker. Click a marker to read its name and description.",
        "",
        "The map appears right below the cell — you can zoom and drag it like Google Maps.",
    ),
    code(
        "# The ODP SDK can return geometries either as shapely shapes (already parsed)",
        "# or as WKT strings. This helper handles both cases.",
        "from shapely.geometry.base import BaseGeometry",
        "",
        "def to_shape(value):",
        "    if isinstance(value, BaseGeometry):",
        "        return value",
        "    return wkt.loads(value)",
        "",
        "shapes = [to_shape(row['geometry']) for row in all_rows]",
        "",
        "# The first row is the study area; the rest are observation points",
        "study_area = shapes[0]",
        "observation_shapes = shapes[1:]",
        "observation_rows = all_rows[1:]",
        "",
        "# Center the map on the middle of the polygon",
        "center_lat = study_area.centroid.y",
        "center_lon = study_area.centroid.x",
        "",
        "# We use CartoDB Positron tiles (clean light grey) because OpenStreetMap's tile",
        "# servers block requests from Colab. Positron works out of the box.",
        "wio_map = folium.Map(",
        "    location=[center_lat, center_lon],",
        "    zoom_start=10,",
        "    tiles='CartoDB positron',",
        ")",
        "",
        "# Draw the study-area polygon",
        "folium.GeoJson(",
        "    study_area.__geo_interface__,",
        "    name='Study area',",
        "    style_function=lambda feature: {",
        "        'fillColor': '#3388ff',",
        "        'color': '#1f5fbf',",
        "        'weight': 2,",
        "        'fillOpacity': 0.20,",
        "    },",
        "    tooltip=all_rows[0]['name'],",
        ").add_to(wio_map)",
        "",
        "# Draw a marker for each observation, with a popup showing its name and description",
        "for shape, info in zip(observation_shapes, observation_rows):",
        "    popup_html = f\"<b>{info['name']}</b><br>{info['description']}\"",
        "    folium.Marker(",
        "        location=[shape.y, shape.x],",
        "        popup=folium.Popup(popup_html, max_width=320),",
        "        icon=folium.Icon(color='orange', icon='info-sign'),",
        "    ).add_to(wio_map)",
        "",
        "# The last line in a cell is what gets shown — this renders the map",
        "wio_map",
    ),
    md(
        "## Try it yourself",
        "",
        "Now that the notebook runs end-to-end, here are some small experiments. Each one is a little change to the code above. If something breaks, just re-run from the top.",
        "",
        "1. **Change the map background.** In Step 6, replace `tiles='CartoDB positron'` with `tiles='CartoDB dark_matter'` (dark theme) or `tiles='CartoDB voyager'` (more colour, with labels). Re-run that cell.",
        "",
        "2. **Change the marker colour.** In Step 6, change `color='orange'` to `'red'`, `'green'`, or `'purple'`. Re-run.",
        "",
        "3. **Show only humpback observations.** Add these two lines just before the `for shape, info in zip(...)` loop in Step 6:",
        "   ```python",
        "   observation_rows = [r for r in observation_rows if 'humpback' in r['description'].lower()]",
        "   observation_shapes = [to_shape(r['geometry']) for r in observation_rows]",
        "   ```",
        "   Re-run the cell. The map should only show humpback observations.",
        "",
        "4. **Print the study-area corners.** Add a new code cell with `print(study_area.bounds)`. The four numbers are `(min_lon, min_lat, max_lon, max_lat)`.",
        "",
        "5. **Add your own marker.** Add a new cell after Step 6:",
        "   ```python",
        "   folium.Marker(location=[-17.05, 49.85], popup='My favourite spot',",
        "                 icon=folium.Icon(color='purple')).add_to(wio_map)",
        "   wio_map",
        "   ```",
        "   Pick a latitude / longitude inside the study area.",
    ),
    md(
        "## Where to learn more",
        "",
        "- **HUB Ocean / ODP** — [hubocean.earth](https://www.hubocean.earth/) (about the foundation behind ODP)",
        "- **ODP API** — [api.hubocean.earth](https://api.hubocean.earth) (the technical interface this notebook talks to)",
        "- **Folium maps** — [python-visualization.github.io/folium](https://python-visualization.github.io/folium/) (lots more map examples)",
        "- **WIO course materials** — see your course handbook",
        "",
        "If anything didn't work or felt confusing, tell your course instructor — your feedback makes the next cohort better.",
    ),
]

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.10",
        },
        "colab": {"provenance": [], "toc_visible": True},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

OUT.write_text(json.dumps(notebook, indent=1, ensure_ascii=False))
print(f"wrote {OUT}  ({OUT.stat().st_size} bytes, {len(cells)} cells)")
