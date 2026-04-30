import { ODP_BASE_URL } from "./config";

export async function fetchTabular(
  datasetId: string,
  apiKey: string
): Promise<ArrayBuffer> {
  const res = await fetch(
    `${ODP_BASE_URL}/api/table/v2/sdk/select?table_id=${datasetId}`,
    {
      method: "POST",
      headers: {
        Authorization: `ApiKey ${apiKey}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({}),
      cache: "no-store",
    }
  );

  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`ODP API error ${res.status}: ${text || res.statusText}`);
  }

  return res.arrayBuffer();
}
