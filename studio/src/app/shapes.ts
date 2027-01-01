/** Small things made in the page: needles, tubes, swabs, the scraper, heaps of granules, a drawer. */
import type { Shape } from "../core/render.ts";
import { cross, sub, unit, type V3 } from "../core/math.ts";

/** A turned shape round z: [radius, height] from the bottom. */
export function turned(p: [number, number][], seg = 18): Shape {
  const pos: number[] = [], nor: number[] = [], uv: number[] = [], idx: number[] = [];
  p.forEach(([r, z], j) => {
    const a = p[Math.max(0, j - 1)], b = p[Math.min(p.length - 1, j + 1)], dr = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dr, dz) || 1;
    for (let i = 0; i <= seg; i++) { const t = (i / seg) * Math.PI * 2; pos.push(Math.cos(t) * r, Math.sin(t) * r, z); nor.push((Math.cos(t) * dz) / l, (Math.sin(t) * dz) / l, -dr / l); uv.push(i / seg, j / (p.length - 1)); }
  });
  for (let j = 0; j < p.length - 1; j++) for (let i = 0; i < seg; i++) { const a = j * (seg + 1) + i, b = a + seg + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  return { pos, nor, uv, idx };
}
/** A box about its own middle, with flat faces. */
export function block(x: number, y: number, z: number): Shape {
  const pos: number[] = [], nor: number[] = [], uv: number[] = [], idx: number[] = [];
  const F: [V3, V3, V3][] = [[[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[-1, 0, 0], [0, -1, 0], [0, 0, 1]], [[0, 1, 0], [-1, 0, 0], [0, 0, 1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]];
  F.forEach(([n, a, b], f) => { for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(((n[0] + a[0] * u + b[0] * v) * x) / 2, ((n[1] + a[1] * u + b[1] * v) * y) / 2, ((n[2] + a[2] * u + b[2] * v) * z) / 2); nor.push(...n); uv.push((u + 1) / 2, (v + 1) / 2); } idx.push(f * 4, f * 4 + 1, f * 4 + 2, f * 4, f * 4 + 2, f * 4 + 3); });
  return { pos, nor, uv, idx };
}
/** Several shapes as one. */
export function joined(s: Shape[]): Shape {
  const o = { pos: [] as number[], nor: [] as number[], uv: [] as number[], idx: [] as number[] };
  for (const q of s) { const n = o.pos.length / 3; for (const v of q.pos) o.pos.push(v); for (const v of q.nor) o.nor.push(v); const u = q.uv ?? new Array((q.pos.length / 3) * 2).fill(0); for (const v of u) o.uv.push(v); for (const v of q.idx) o.idx.push(v + n); }
  return o;
}
export function moved(s: Shape, f: (p: V3) => V3): Shape {
  const pos: number[] = []; for (let i = 0; i < s.pos.length; i += 3) pos.push(...f([s.pos[i], s.pos[i + 1], s.pos[i + 2]]));
  const nor = new Array(pos.length).fill(0), at = (i: number): V3 => [pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]];
  for (let i = 0; i < s.idx.length; i += 3) { const [a, b, c] = [s.idx[i], s.idx[i + 1], s.idx[i + 2]], n = cross(sub(at(b), at(a)), sub(at(c), at(a))); for (const k of [a, b, c]) for (let j = 0; j < 3; j++) nor[k * 3 + j] += n[j]; }
  for (let i = 0; i < nor.length; i += 3) { const n = unit([nor[i], nor[i + 1], nor[i + 2]]); const w = (s.nor[i] as number) * n[0] + (s.nor[i + 1] as number) * n[1] + (s.nor[i + 2] as number) * n[2] < 0 ? -1 : 1; nor[i] = n[0] * w; nor[i + 1] = n[1] * w; nor[i + 2] = n[2] * w; }
  return { pos, nor, uv: s.uv, idx: s.idx };
}
const mm = 0.001;
/** A filiform needle's handle, wound wire, its foot at nought. */
export const handle = (): Shape => { const p: [number, number][] = [[0, 0], [0.28 * mm, 0]]; for (let i = 0; i < 40; i++) { const z = (0.6 + i * 0.52) * mm; p.push([0.46 * mm, z - 0.20 * mm], [0.60 * mm, z], [0.46 * mm, z + 0.20 * mm]); } p.push([0.42 * mm, 21.6 * mm], [0.75 * mm, 22 * mm], [0.75 * mm, 23.4 * mm], [0, 23.6 * mm]); return turned(p, 12); };
/** One metre of shaft, to be scaled. */
export const shaft = (): Shape => turned([[0, 0], [0.5, 0.006], [1, 0.012], [1, 1]], 8);
export const tube = (): Shape => turned([[1.35 * mm, 0], [1.35 * mm, 1], [1.05 * mm, 1], [1.05 * mm, 0]], 16);
export const swab = (): Shape => moved(turned([[0, -4 * mm], [6 * mm, -3.5 * mm], [9 * mm, 0], [8 * mm, 5 * mm], [4 * mm, 8 * mm], [0, 8.5 * mm]], 16), (p) => { const n = 1 + 0.12 * Math.sin(p[0] * 900 + p[2] * 700) * Math.cos(p[1] * 800); return [p[0] * n, p[1] * n, p[2] * n]; });
/** A stainless tongue scraper: a flat bow with its handle. */
export function scraper(): Shape {
  const a: Shape[] = [];
  for (let i = -6; i <= 6; i++) { const t = i / 6; a.push(moved(block(2.6 * mm, 0.7 * mm, 5 * mm), (p) => [p[0] + t * 14 * mm, p[1] - (1 - t * t) * 1.5 * mm, p[2]])); }
  a.push(moved(block(2.4 * mm, 0.8 * mm, 95 * mm), (p) => [p[0], p[1] - 2.2 * mm - 0, p[2] - 48 * mm]));
  return joined(a);
}
/** A heap of `k` 0..1 fullness on a pan 0.085 m across. */
export function heap(): Shape { const p: [number, number][] = []; for (let i = 0; i <= 14; i++) { const r = 1 - i / 14; p.push([r, Math.pow(1 - r, 0.8) * (1 - 0.25 * (1 - r) ** 3)]); } return moved(turned(p, 40), (q) => { const r = Math.hypot(q[0], q[1]), n = 1 + 0.05 * Math.sin(q[0] * 31 + q[1] * 17) * r + 0.04 * Math.sin(q[1] * 57 - q[0] * 23) * r; return [q[0] * n, q[1] * n, q[2] * (1 + 0.05 * Math.sin(q[0] * 40) * Math.sin(q[1] * 37))]; }); }
export const quad = (w: number, hh: number): Shape => ({ pos: [-w / 2, 0, -hh / 2, w / 2, 0, -hh / 2, w / 2, 0, hh / 2, -w / 2, 0, hh / 2], nor: [0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1, 0], uv: [0, 0, 1, 0, 1, 1, 0, 1], idx: [0, 1, 2, 0, 2, 3] });
