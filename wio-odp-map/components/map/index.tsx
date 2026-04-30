"use client";
import { useEffect, useState, type ComponentType } from "react";

export function MapView() {
  const [Component, setComponent] = useState<ComponentType | null>(null);

  useEffect(() => {
    let cancelled = false;
    import("./map-view").then((mod) => {
      if (!cancelled) setComponent(() => mod.default);
    });
    return () => {
      cancelled = true;
    };
  }, []);

  if (!Component) {
    return (
      <div className="map-pre-spinner">
        <div className="spinner" />
        <p>Loading map…</p>
      </div>
    );
  }

  return <Component />;
}
