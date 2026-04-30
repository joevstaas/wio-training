declare module "wkx" {
  export class Geometry {
    static parse(value: string | Buffer): Geometry;
    toGeoJSON(): unknown;
  }
  const _default: { Geometry: typeof Geometry };
  export default _default;
}
