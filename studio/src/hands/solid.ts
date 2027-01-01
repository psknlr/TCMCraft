/** Touching what is drawn: rays against meshes, a height map of a lying back, and cuts through the bones. */
import { cross, dot, len, sub, unit, type V3 } from "../core/math.ts";
import type { Mesh } from "../core/scene.ts";

export interface Hit { p: V3; n: V3; t: number; f: number }

/** The first face a ray meets. Faces are binned on a grid across the ray's main axis once for each mesh. */
export function hit(m: Mesh, from: V3, dir: V3, max = 9): Hit | null {
  const v = m.verts!, f = m.faces!, nn = m.normals!; let best = max, b = -1, bu = 0, bw = 0;
  const lo = m.lo, hi: V3 = [lo[0] + m.ext[0], lo[1] + m.ext[1], lo[2] + m.ext[2]];
  let t0 = 0, t1 = max; // the box first
  for (let k = 0; k < 3; k++) { const i = 1 / (dir[k] || 1e-9), a = (lo[k] - 0.004 - from[k]) * i, c = (hi[k] + 0.004 - from[k]) * i; t0 = Math.max(t0, Math.min(a, c)); t1 = Math.min(t1, Math.max(a, c)); }
  if (t0 > t1) return null;
  const [dx, dy, dz] = dir, [ox, oy, oz] = from;
  for (let i = 0; i < f.length; i += 3) {
    const a = f[i] * 3, c = f[i + 1] * 3, d = f[i + 2] * 3, ax = v[a], ay = v[a + 1], az = v[a + 2];
    const e1x = v[c] - ax, e1y = v[c + 1] - ay, e1z = v[c + 2] - az, e2x = v[d] - ax, e2y = v[d + 1] - ay, e2z = v[d + 2] - az;
    const px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, det = e1x * px + e1y * py + e1z * pz;
    if (det > -1e-14 && det < 1e-14) continue;
    const q = 1 / det, tx = ox - ax, ty = oy - ay, tz = oz - az, u = (tx * px + ty * py + tz * pz) * q;
    if (u < 0 || u > 1) continue;
    const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, w = (dx * qx + dy * qy + dz * qz) * q;
    if (w < 0 || u + w > 1) continue;
    const t = (e2x * qx + e2y * qy + e2z * qz) * q;
    if (t > 1e-5 && t < best) { best = t; b = i; bu = u; bw = w; }
  }
  if (b < 0) return null;
  const n: V3 = [0, 0, 0]; for (let k = 0; k < 3; k++) n[k] = nn[f[b] * 3 + k] * (1 - bu - bw) + nn[f[b + 1] * 3 + k] * bu + nn[f[b + 2] * 3 + k] * bw;
  return { p: [ox + dx * best, oy + dy * best, oz + dz * best], n: unit(n), t: best, f: b };
}

/** The upper surface of someone lying down, as heights on a 3 mm grid: quick to touch while a hand moves. */
export class Field {
  readonly s = 0.003; readonly w: number; readonly h: number; readonly z: Float32Array; readonly lo: V3;
  constructor(m: Mesh) {
    this.lo = m.lo; this.w = Math.ceil(m.ext[0] / this.s) + 2; this.h = Math.ceil(m.ext[1] / this.s) + 2; this.z = new Float32Array(this.w * this.h).fill(-9);
    const v = m.verts!, f = m.faces!;
    for (let i = 0; i < f.length; i += 3) {
      const a = f[i] * 3, b = f[i + 1] * 3, c = f[i + 2] * 3, X = (k: number): number => (v[k] - this.lo[0]) / this.s, Y = (k: number): number => (v[k + 1] - this.lo[1]) / this.s;
      const x0 = X(a), y0 = Y(a), x1 = X(b), y1 = Y(b), x2 = X(c), y2 = Y(c), d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
      if (Math.abs(d) < 1e-9) continue;
      for (let y = Math.max(0, Math.ceil(Math.min(y0, y1, y2))); y <= Math.min(this.h - 1, Math.max(y0, y1, y2)); y++) for (let x = Math.max(0, Math.ceil(Math.min(x0, x1, x2))); x <= Math.min(this.w - 1, Math.max(x0, x1, x2)); x++) {
        const u = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / d, q = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / d;
        if (u < -1e-4 || q < -1e-4 || u + q > 1.0001) continue;
        const z = v[a + 2] * (1 - u - q) + v[b + 2] * u + v[c + 2] * q, k = y * this.w + x;
        if (z > this.z[k]) this.z[k] = z;
      }
    }
  }
  height(x: number, y: number): number {
    const a = (x - this.lo[0]) / this.s, b = (y - this.lo[1]) / this.s, i = Math.floor(a), j = Math.floor(b);
    if (i < 0 || j < 0 || i >= this.w - 1 || j >= this.h - 1) return -9;
    const u = a - i, w = b - j, k = j * this.w + i, z = this.z, q = [z[k], z[k + 1], z[k + this.w], z[k + this.w + 1]], m = Math.max(...q);
    if (Math.min(...q) < m - 0.05) return m;
    return (q[0] * (1 - u) + q[1] * u) * (1 - w) + (q[2] * (1 - u) + q[3] * u) * w;
  }
  at(x: number, y: number): { p: V3; n: V3 } { const e = 0.006, z = this.height(x, y); return { p: [x, y, z], n: unit([this.height(x - e, y) - this.height(x + e, y), this.height(x, y - e) - this.height(x, y + e), 2 * e]) }; }
  ray(from: V3, dir: V3, max = 4): { p: V3; n: V3 } | null {
    let t = 0, last = 0;
    for (; t < max; t += 0.006) { const x = from[0] + dir[0] * t, y = from[1] + dir[1] * t, z = from[2] + dir[2] * t, h = this.height(x, y); if (h > -8 && z < h && z > h - 0.05) { let a = last, b = t; for (let i = 0; i < 9; i++) { const m = (a + b) / 2; if (from[2] + dir[2] * m < this.height(from[0] + dir[0] * m, from[1] + dir[1] * m)) b = m; else a = m; } return this.at(from[0] + dir[0] * b, from[1] + dir[1] * b); } last = t; }
    return null;
  }
}

/** Where a plane cuts a mesh: line pieces in the plane's own millimetres (x along `u`, y along `w`, from `o`). */
export function slice(m: Mesh, o: V3, u: V3, w: V3, reach = 0.14): Float32Array {
  const n = cross(u, w), v = m.verts!, f = m.faces!, out: number[] = [], d0 = dot(n, o);
  const c: V3 = [m.lo[0] + m.ext[0] / 2, m.lo[1] + m.ext[1] / 2, m.lo[2] + m.ext[2] / 2];
  if (Math.abs(dot(n, c) - d0) > len(m.ext) / 2) return new Float32Array(0);
  const d = new Float32Array(v.length / 3); for (let i = 0; i < d.length; i++) d[i] = v[i * 3] * n[0] + v[i * 3 + 1] * n[1] + v[i * 3 + 2] * n[2] - d0;
  for (let i = 0; i < f.length; i += 3) {
    const q = [f[i], f[i + 1], f[i + 2]], s = [d[q[0]] > 0, d[q[1]] > 0, d[q[2]] > 0];
    if (s[0] === s[1] && s[1] === s[2]) continue;
    const p: number[] = [];
    for (let k = 0; k < 3; k++) { const a = q[k], b = q[(k + 1) % 3]; if (d[a] > 0 === d[b] > 0) continue; const t = d[a] / (d[a] - d[b]), r: V3 = [v[a * 3] + (v[b * 3] - v[a * 3]) * t - o[0], v[a * 3 + 1] + (v[b * 3 + 1] - v[a * 3 + 1]) * t - o[1], v[a * 3 + 2] + (v[b * 3 + 2] - v[a * 3 + 2]) * t - o[2]]; p.push(dot(r, u) * 1000, dot(r, w) * 1000); }
    if (p.length === 4 && Math.abs(p[0]) < reach * 1000 && Math.abs(p[2]) < reach * 1000) out.push(...p);
  }
  return new Float32Array(out);
}
export const gap = (a: V3, b: V3): number => len(sub(a, b));
