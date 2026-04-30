"use client";
import { useEffect, useRef, useState } from "react";
import mapboxgl from "mapbox-gl";
import "mapbox-gl/dist/mapbox-gl.css";
import type { Feature, FeatureCollection } from "geojson";

const MAPBOX_TOKEN = process.env.NEXT_PUBLIC_MAPBOX_TOKEN;
const MAP_STYLE = "mapbox://styles/mapbox/outdoors-v12";

// Fallback view if the dataset has no geometry — Sainte Marie Channel.
const FALLBACK_CENTER: [number, number] = [49.875, -17.1];
const FALLBACK_ZOOM = 9.5;

export default function MapView() {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<mapboxgl.Map | null>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    if (!MAPBOX_TOKEN) {
      setStatus("error");
      setErrorMessage(
        "NEXT_PUBLIC_MAPBOX_TOKEN is not set in .env.local. Add a public Mapbox token (starts with pk.) and restart npm run dev."
      );
      return;
    }
    mapboxgl.accessToken = MAPBOX_TOKEN;

    const map = new mapboxgl.Map({
      container: containerRef.current,
      style: MAP_STYLE,
      center: FALLBACK_CENTER,
      zoom: FALLBACK_ZOOM,
    });
    mapRef.current = map;

    map.addControl(new mapboxgl.NavigationControl({ showCompass: true }), "top-right");
    map.addControl(new mapboxgl.ScaleControl({ unit: "metric" }), "bottom-left");

    map.on("error", (e) => {
      // eslint-disable-next-line no-console
      console.error("[Mapbox]", e?.error?.message ?? e);
    });

    map.on("load", async () => {
      try {
        const res = await fetch("/api/dataset");
        if (!res.ok) {
          const body = (await res.json().catch(() => ({}))) as { error?: string };
          throw new Error(body.error || `HTTP ${res.status}`);
        }
        const geojson = (await res.json()) as FeatureCollection;
        if (!mapRef.current) return;

        // Split features by geometry type so we can apply distinct styles.
        const polygons: Feature[] = [];
        const points: Feature[] = [];
        for (const f of geojson.features) {
          const t = f.geometry?.type;
          if (t === "Polygon" || t === "MultiPolygon") polygons.push(f);
          else if (t === "Point" || t === "MultiPoint") points.push(f);
        }

        mapRef.current.addSource("wio-polygon", {
          type: "geojson",
          data: { type: "FeatureCollection", features: polygons },
        });
        mapRef.current.addSource("wio-points", {
          type: "geojson",
          data: { type: "FeatureCollection", features: points },
        });

        mapRef.current.addLayer({
          id: "polygon-fill",
          type: "fill",
          source: "wio-polygon",
          paint: {
            "fill-color": "#3388ff",
            "fill-opacity": 0.18,
          },
        });
        mapRef.current.addLayer({
          id: "polygon-outline",
          type: "line",
          source: "wio-polygon",
          paint: {
            "line-color": "#1f5fbf",
            "line-width": 2,
          },
        });
        mapRef.current.addLayer({
          id: "points",
          type: "circle",
          source: "wio-points",
          paint: {
            "circle-color": "#ff6b35",
            "circle-radius": 7,
            "circle-stroke-width": 2,
            "circle-stroke-color": "#ffffff",
          },
        });

        mapRef.current.on("click", "points", (e) => {
          const feature = e.features?.[0];
          if (!feature || feature.geometry.type !== "Point") return;
          const props = (feature.properties ?? {}) as Record<string, unknown>;
          const name = String(props.name ?? "Observation");
          const description = String(props.description ?? "");
          const html = `
            <div style="font-family: system-ui, sans-serif; max-width: 260px;">
              <h3 style="margin: 0 0 4px; font-size: 14px; color: #1a1a2e;">${escapeHtml(name)}</h3>
              <p style="margin: 0; font-size: 12px; color: #444; line-height: 1.4;">${escapeHtml(description)}</p>
            </div>`;
          const [lng, lat] = feature.geometry.coordinates as [number, number];
          new mapboxgl.Popup({ closeButton: true, maxWidth: "280px" })
            .setLngLat([lng, lat])
            .setHTML(html)
            .addTo(mapRef.current!);
        });

        mapRef.current.on("mouseenter", "points", () => {
          mapRef.current!.getCanvas().style.cursor = "pointer";
        });
        mapRef.current.on("mouseleave", "points", () => {
          mapRef.current!.getCanvas().style.cursor = "";
        });

        // Fit to data bounds.
        const bounds = new mapboxgl.LngLatBounds();
        for (const f of geojson.features) {
          const g = f.geometry;
          if (!g) continue;
          if (g.type === "Point") {
            bounds.extend(g.coordinates as [number, number]);
          } else if (g.type === "Polygon") {
            for (const ring of g.coordinates) {
              for (const pt of ring) bounds.extend(pt as [number, number]);
            }
          } else if (g.type === "MultiPolygon") {
            for (const poly of g.coordinates) {
              for (const ring of poly) {
                for (const pt of ring) bounds.extend(pt as [number, number]);
              }
            }
          }
        }
        if (!bounds.isEmpty()) {
          mapRef.current.fitBounds(bounds, { padding: 60, maxZoom: 12, duration: 600 });
        }

        setStatus("ready");
      } catch (err) {
        const message = err instanceof Error ? err.message : "Unknown error";
        // eslint-disable-next-line no-console
        console.error("[Map] Failed to load dataset:", message);
        setStatus("error");
        setErrorMessage(message);
      }
    });

    return () => {
      mapRef.current?.remove();
      mapRef.current = null;
    };
  }, []);

  return (
    <div className="map-wrapper">
      <div ref={containerRef} className="map-canvas" />
      {status === "loading" && (
        <div className="map-overlay">
          <div className="spinner" />
          <p>Loading dataset from ODP…</p>
        </div>
      )}
      {status === "error" && (
        <div className="map-overlay error">
          <p>
            <strong>Could not load the map</strong>
          </p>
          <p style={{ fontSize: 13 }}>{errorMessage}</p>
          <p style={{ fontSize: 12, marginTop: 8 }}>
            Things to check: <code>.env.local</code> contains both{" "}
            <code>NEXT_PUBLIC_MAPBOX_TOKEN</code> and <code>ODP_API_KEY</code>,
            then restart <code>npm run dev</code>.
          </p>
        </div>
      )}
    </div>
  );
}

function escapeHtml(s: string): string {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}
