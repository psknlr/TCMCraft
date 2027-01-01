/** The doctor's arm on foot. A hand's sleeve is one straight tube; here it runs straight to the elbow and then turns to
 * one's own shoulder, so that the arm belongs to whoever stands there. Redrawn as both move. */
import type { Stage } from "./stage.ts";
import type { Mesh } from "../core/scene.ts";
import type { Prop } from "../core/render.ts";
import { add, clamp, cross, dot, len, mad, mul, point, sub, unit, type V3 } from "../core/math.ts";

/** From the cuff to the elbow, and how far before and after it the sleeve bends, in metres. */
const FORE = 0.20, BEND = 0.085;
interface Tube { start: V3; way: V3; x: V3; z: V3; long: number; /** Each point: along, and across twice. */ at: Float32Array; face: Float32Array; pos: Float32Array; nor: Float32Array; uv: Float32Array; /** How fast the weave runs along the sleeve, for each of its two directions. */ weave: [number, number]; prop: Prop }
export class Arm {
  private readonly s: Stage; private readonly tubes = new Map<Mesh, Tube>(); private readonly base = new Map<Mesh, Float32Array>();
  constructor(s: Stage) { this.s = s; }
  private tube(m: Mesh, like: Prop): Tube {
    const v = m.verts!, N = m.normals!, n = v.length / 3, c: V3 = [0, 0, 0]; for (let i = 0; i < v.length; i++) c[i % 3] += v[i] / n;
    let way: V3 = [0, -1, 0]; for (let k = 0; k < 12; k++) { const o: V3 = [0, 0, 0]; for (let i = 0; i < v.length; i += 3) { const d: V3 = [v[i] - c[0], v[i + 1] - c[1], v[i + 2] - c[2]], q = dot(d, way); for (let j = 0; j < 3; j++) o[j] += d[j] * q; } way = unit(o); }
    if (way[1] > 0) way = mul(way, -1); // away from the fingers
    let lo = 9, hi = -9; for (let i = 0; i < v.length; i += 3) { const q = (v[i] - c[0]) * way[0] + (v[i + 1] - c[1]) * way[1] + (v[i + 2] - c[2]) * way[2]; lo = Math.min(lo, q); hi = Math.max(hi, q); }
    const start = mad(c, way, lo), x = unit(sub([1, 0, 0], mul(way, way[0]))), z = cross(x, way), at = new Float32Array(v.length), face = new Float32Array(v.length);
    for (let i = 0; i < v.length; i += 3) { const d: V3 = [v[i] - start[0], v[i + 1] - start[1], v[i + 2] - start[2]], f: V3 = [N[i], N[i + 1], N[i + 2]]; [way, x, z].forEach((a, k) => { at[i + k] = dot(d, a); face[i + k] = dot(f, a); }); }
    const weave = [0, 1].map((k) => { const u = m.uvs!, r: number[] = []; for (let i = 0; i < m.faces!.length; i += 3) { const a = m.faces![i], b = m.faces![i + 1], d = at[b * 3] - at[a * 3]; if (Math.abs(d) > 0.005) r.push((u[b * 2 + k] - u[a * 2 + k]) / d); } r.sort((a, b) => a - b); return r[r.length >> 1] ?? 0; }) as [number, number];
    const pos = new Float32Array(v.length), nor = new Float32Array(v.length); this.base.set(m, m.uvs!); return { start, way, x, z, long: hi - lo, at, face, pos, nor, uv: m.uvs!.slice(), weave, prop: this.s.prop(this.s.geo({ pos, nor, uv: m.uvs, idx: m.faces! }), like.look, undefined, true) };
  }
  /** Draws the sleeve `m` from where `like` holds it to the shoulder of that side. Not on foot, `like` itself is drawn. */
  join(m: Mesh | null, like: Prop | null, side: 1 | -1): void {
    const w = this.s.walker; for (const t of this.tubes.values()) t.prop.hidden = true; if (!m || !like || !w.on) return;
    let t = this.tubes.get(m); if (!t) this.tubes.set(m, (t = this.tube(m, like))); like.hidden = true; t.prop.hidden = false;
    const M = like.model, o = point(M, [0, 0, 0]), go = (v: V3): V3 => unit(sub(point(M, v), o)), a = point(M, t.start), way = go(t.way), x = go(t.x), z = go(t.z), e = w.eye, s = Math.sin(w.head), c = Math.cos(w.head);
    const end: V3 = [e[0] + c * 0.19 * side - s * 0.07, e[1] - s * 0.19 * side - c * 0.07, e[2] - 0.24], elbow = mad(a, way, FORE), on = unit(sub(end, elbow)), far = len(sub(end, elbow)), turn = cross(way, on), sin = len(turn), ang = Math.atan2(sin, dot(way, on)), axis: V3 = sin > 1e-4 ? mul(turn, 1 / sin) : x;
    const round = (v: V3, q: number): V3 => { const C = Math.cos(q), S = Math.sin(q), k = dot(axis, v) * (1 - C); return add(add(mul(v, C), mul(cross(axis, v), S)), mul(axis, k)); };
    const P = t.pos, N = t.nor, b0 = mad(elbow, way, -BEND), b1 = mad(elbow, on, BEND), rest = Math.max(0.1, t.long - FORE - BEND), last = new Map<number, [V3, V3, V3, V3]>();
    const ring = (l: number): [V3, V3, V3, V3] => { // where the middle is, and the three axes there
      const k = Math.round(l * 2500); let r = last.get(k); if (r) return r; const u = clamp((l - FORE + BEND) / (2 * BEND)), q = 1 - u;
      const p = l < FORE - BEND ? mad(a, way, l) : l > FORE + BEND ? mad(b1, on, ((l - FORE - BEND) / rest) * (far - BEND)) : add(add(mul(b0, q * q), mul(elbow, 2 * q * u)), mul(b1, u * u)), g = ang * u * u * (3 - 2 * u);
      r = [p, round(way, g), round(x, g), round(z, g)]; last.set(k, r); return r; };
    const k0 = (far - BEND) / rest - 1, U = this.base.get(m)!;
    for (let i = 0; i < P.length; i += 3) {
      const l = t.at[i], [p, d, X, Z] = ring(l), h = t.at[i + 1], j = t.at[i + 2], f = t.face, more = Math.max(0, l - FORE - BEND) * k0, s0 = l + more, q = Math.atan2(j, h);
      // it gathers at the elbow, deepest on the inside of the bend, and hangs in long soft folds above it
      const near = Math.exp(-(((s0 - FORE) / 0.07) ** 2)) * clamp(ang * 1.2), in0 = 0.5 - 0.5 * ((X[0] * Math.cos(q) + Z[0] * Math.sin(q)) * (way[0] - on[0]) + (X[1] * Math.cos(q) + Z[1] * Math.sin(q)) * (way[1] - on[1]) + (X[2] * Math.cos(q) + Z[2] * Math.sin(q)) * (way[2] - on[2])), a1 = 0.055 * near * (0.35 + clamp(1 - in0)), w1 = 150, a2 = 0.035 * clamp((s0 - FORE) / 0.1), w2 = 27, g1 = s0 * w1 + 1.3 * Math.sin(q * 2 + 0.7), g2 = s0 * w2 + 2.1 * Math.sin(q + 1.1) + q, big = 1 + a1 * Math.sin(g1) + a2 * Math.sin(g2), tip = -(a1 * w1 * Math.cos(g1) + a2 * w2 * Math.cos(g2)) * Math.hypot(h, j), n: V3 = [0, 0, 0];
      for (let k = 0; k < 3; k++) { P[i + k] = p[k] + (X[k] * h + Z[k] * j) * big; n[k] = d[k] * (f[i] + tip) + X[k] * f[i + 1] + Z[k] * f[i + 2]; } const e1 = len(n) || 1; for (let k = 0; k < 3; k++) N[i + k] = n[k] / e1;
      const c1 = (i / 3) * 2; for (const k of [0, 1]) t.uv[c1 + k] = U[c1 + k] + more * t.weave[k];
    }
    this.s.r.reshape(t.prop.geo, P, N, t.uv);
  }
}
