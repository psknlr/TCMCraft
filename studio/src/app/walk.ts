/** Walking about a room on foot: where one may stand, where one looks, and what lies within reach.
 * Keys follow ClinicalCraft's own: W A S D to walk, the mouse to look, E to use, T to talk; Shift hurries, C crouches. */
import type { Scene } from "../core/scene.ts";
import { clamp, damp, sub, type V3 } from "../core/math.ts";
import type { Two } from "../data/types.ts";

/** Something that can be used by whoever stands close enough to it. */
export interface Thing { id: string; at: V3; /** How near it must be looked at, in metres. */ r: number; name: Two; use: () => void; reach?: number }
/** One fine control of the act in hand: what it is called, its range, and the keys that lower and raise it. */
export interface Dial { id: string; name: Two; min: number; max: number; step: number; get: () => number; set: (v: number) => void; show: (v: number) => string; keys: [string, string] }

const CELL = 0.05;
/** The floor as a grid of small squares, each free or taken, read from the furniture itself. */
export class Floor {
  readonly lo: [number, number]; readonly nx: number; readonly ny: number; readonly taken: Uint8Array;
  constructor(box: [V3, V3], scenes: Scene[]) {
    this.lo = [box[0][0], box[0][1]]; this.nx = Math.ceil((box[1][0] - box[0][0]) / CELL); this.ny = Math.ceil((box[1][1] - box[0][1]) / CELL); this.taken = new Uint8Array(this.nx * this.ny);
    for (const s of scenes) for (const [x, y] of s.stands) { const i = Math.floor((x - this.lo[0]) / CELL), j = Math.floor((y - this.lo[1]) / CELL); if (i >= 0 && j >= 0 && i < this.nx && j < this.ny) this.taken[j * this.nx + i] = 1; }
  }
  free(x: number, y: number, r = 0.2): boolean {
    const a = (x - this.lo[0]) / CELL, b = (y - this.lo[1]) / CELL, k = r / CELL; if (a < k || b < k || a > this.nx - k || b > this.ny - k) return false;
    for (let j = Math.floor(b - k); j <= b + k; j++) for (let i = Math.floor(a - k); i <= a + k; i++) if (i >= 0 && j >= 0 && i < this.nx && j < this.ny && this.taken[j * this.nx + i] && Math.hypot(Math.max(i - a, a - i - 1, 0), Math.max(j - b, b - j - 1, 0)) < k) return false;
    return true;
  }
  /** The free place nearest to one that may be taken. */
  nearest(x: number, y: number): [number, number] {
    for (let d = 0; d < 4; d += 0.06) { const n = Math.max(1, Math.round(d * 24)); for (let i = 0; i < n; i++) { const a = (i / n) * 6.2832 - 1.5708, p = x + Math.cos(a) * d, q = y + Math.sin(a) * d; if (this.free(p, q)) return [p, q]; } }
    return [x, y];
  }
}
export class Walker {
  on = false; at: [number, number] = [0, 0]; /** 0 looks along +y, a quarter turn along +x. */ head = 0; tip = 0; private height = 1.6; low = false; /** In this room one may sit: `low` is then sitting down, and walking off gets up. */ seat = false; lens = 52; private zoom = 52; floor: Floor | null = null; room = "";
  /** What is held down: keys by their code. */ readonly keys = new Set<string>(); /** The thumb pad: right and forward, -1 to 1. */ pad: [number, number] = [0, 0]; private speed: [number, number] = [0, 0]; private bob = 0; still = false;
  private get low0(): number { return this.seat ? 1.24 : 1.12; }
  get eye(): V3 { return [this.at[0], this.at[1], this.height + (this.still ? 0 : Math.sin(this.bob * 2) * 0.012)]; }
  get dir(): V3 { const c = Math.cos(this.tip); return [Math.sin(this.head) * c, Math.cos(this.head) * c, Math.sin(this.tip)]; }
  get fov(): number { return this.zoom; }
  /** Enter a room, standing where the eye was or at a given spot. */
  enter(room: string, floor: Floor, at: [number, number], look: V3, seat = false): void { const fresh = room !== this.room; this.seat = seat; if (fresh || !seat) this.low = seat; if (fresh) this.height = seat ? this.low0 : 1.6; if (room !== this.room || !floor.free(...this.at)) this.at = floor.nearest(...at); this.floor = floor; this.room = room; this.face(look); this.keys.clear(); this.pad = [0, 0]; this.speed = [0, 0]; this.lens = seat && this.low ? 42 : 52; }
  face(p: V3): void { const d = sub(p, [this.at[0], this.at[1], this.low ? this.low0 : 1.6]); this.head = Math.atan2(d[0], d[1]); this.tip = clamp(Math.atan2(d[2], Math.hypot(d[0], d[1])), -1.4, 1.2); }
  look(dx: number, dy: number): void { const k = this.zoom / 52; this.head += dx * k; this.tip = clamp(this.tip - dy * k, -1.45, 1.25); }
  /** True while the feet move. */
  step(dt: number): boolean {
    const k = (c: string): number => (this.keys.has(c) ? 1 : 0), side = clamp(k("KeyD") - k("KeyA") + this.pad[0], -1, 1), on = clamp(k("KeyW") + k("ArrowUp") - k("KeyS") - k("ArrowDown") + this.pad[1], -1, 1), turn = k("ArrowRight") - k("ArrowLeft");
    this.head += turn * 1.9 * dt; if (this.seat && this.low && (side || on)) { this.low = false; this.lens = 52; } const l = Math.max(1, Math.hypot(side, on)), v = (k("ShiftLeft") || k("ShiftRight") ? 2.6 : 1.35) * (this.low ? 0.55 : 1), s = Math.sin(this.head), c = Math.cos(this.head);
    const want: [number, number] = [((s * on + c * side) / l) * v, ((c * on - s * side) / l) * v]; for (const i of [0, 1] as const) this.speed[i] = damp(this.speed[i], want[i], 11, dt);
    const [dx, dy] = [this.speed[0] * dt, this.speed[1] * dt], f = this.floor, n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / 0.04));
    for (let i = 0; i < n; i++) { if (!f || f.free(this.at[0] + dx / n, this.at[1])) this.at[0] += dx / n; else this.speed[0] = 0; if (!f || f.free(this.at[0], this.at[1] + dy / n)) this.at[1] += dy / n; else this.speed[1] = 0; }
    const going = Math.hypot(...this.speed); this.bob += going * dt * 3.4; this.height = damp(this.height, this.low ? this.low0 : 1.6, 6, dt); this.zoom = damp(this.zoom, this.lens, 10, dt); return going > 0.05;
  }
  /** What the eye, or a ray from it, rests on among things within reach. */
  pick(things: Thing[], dir: V3 = this.dir): Thing | null {
    const e = this.eye; let best: Thing | null = null, q = 1e9;
    for (const t of things) { const d = sub(t.at, e), l = Math.hypot(...d), along = d[0] * dir[0] + d[1] * dir[1] + d[2] * dir[2]; if (along <= 0 || l > (t.reach ?? 1.9)) continue; const off = Math.sqrt(Math.max(0, l * l - along * along)); if (off < Math.max(t.r, l * 0.05) && off / t.r + l * 0.2 < q) { q = off / t.r + l * 0.2; best = t; } }
    return best;
  }
}
