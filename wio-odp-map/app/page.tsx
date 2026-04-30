import { MapView } from "@/components/map";
import { DATASET_ID } from "@/lib/config";

export default function Page() {
  return (
    <main className="page">
      <header className="header">
        <h1>WIO Sainte Marie Channel</h1>
        <p>
          ODP dataset <code>{DATASET_ID}</code>
        </p>
      </header>
      <div className="map-container">
        <MapView />
      </div>
    </main>
  );
}
