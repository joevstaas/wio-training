import { NextResponse } from "next/server";
import type { Feature, FeatureCollection } from "geojson";
import { DATASET_ID } from "@/lib/config";
import { fetchTabular } from "@/lib/odp-client";
import { parseArrowIPC } from "@/lib/arrow-parser";
import { toGeoJsonGeometry } from "@/lib/geometry-utils";

export const dynamic = "force-dynamic";

export async function GET() {
  const apiKey = process.env.ODP_API_KEY;
  if (!apiKey) {
    return NextResponse.json(
      { error: "ODP_API_KEY is not set in .env.local" },
      { status: 500 }
    );
  }

  try {
    const buffer = await fetchTabular(DATASET_ID, apiKey);
    const rows = parseArrowIPC(buffer);

    const features: Feature[] = [];
    for (const row of rows) {
      const geometry = toGeoJsonGeometry(row.geometry);
      if (!geometry) continue;
      const properties: Record<string, unknown> = {};
      for (const [k, v] of Object.entries(row)) {
        if (k === "id" || k === "geometry") continue;
        properties[k] = v;
      }
      features.push({ type: "Feature", geometry, properties });
    }

    const collection: FeatureCollection = {
      type: "FeatureCollection",
      features,
    };
    return NextResponse.json(collection);
  } catch (err) {
    const message = err instanceof Error ? err.message : "Unknown error";
    return NextResponse.json({ error: message }, { status: 502 });
  }
}
