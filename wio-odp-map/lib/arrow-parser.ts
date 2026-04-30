import * as Arrow from "apache-arrow";

export type Row = Record<string, unknown>;

export function parseArrowIPC(buffer: ArrayBuffer): Row[] {
  const table = Arrow.tableFromIPC(new Uint8Array(buffer));

  const rows: Row[] = [];
  for (let i = 0; i < table.numRows; i++) {
    const row: Row = {};
    for (const field of table.schema.fields) {
      const col = table.getChild(field.name);
      let value: unknown = col ? (col.get(i) ?? null) : null;
      if (typeof value === "bigint") value = Number(value);
      if (typeof value === "number" && Number.isNaN(value)) value = null;
      row[field.name] = value;
    }
    rows.push(row);
  }
  return rows;
}
