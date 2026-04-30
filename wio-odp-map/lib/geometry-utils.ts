import wkx from "wkx";
import type { Geometry } from "geojson";

export function toGeoJsonGeometry(value: unknown): Geometry | null {
  if (value === null || value === undefined) return null;

  try {
    if (value instanceof Uint8Array) {
      return wkx.Geometry.parse(Buffer.from(value)).toGeoJSON() as Geometry;
    }

    if (typeof value === "string") {
      const trimmed = value.trim();
      if (/^(POINT|POLYGON|LINESTRING|MULTI|GEOMETRYCOLLECTION)/i.test(trimmed)) {
        return wkx.Geometry.parse(trimmed).toGeoJSON() as Geometry;
      }
      // hex-encoded WKB fallback
      return wkx.Geometry.parse(Buffer.from(trimmed, "hex")).toGeoJSON() as Geometry;
    }
  } catch {
    return null;
  }

  return null;
}
