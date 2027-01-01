/** The window onto the clinic: loads scenes, keeps the camera, hands pointer moves to whoever is at work. */
import { Renderer, type Cam, type Geo, type Look, type Prop, type Shape } from "../core/render.ts";
import { type Assets, Library, type Mesh, Scene } from "../core/scene.ts";
import { Floor, Walker } from "./walk.ts";
import { add, clamp, cross, damp, identity, len, mad, sub, unit, type M4, type V3, frame } from "../core/math.ts";

export interface View { at: V3; yaw: number; pitch: number; dist: number; fov?: number; aperture?: number; /** What is kept sharp, when it is not the middle of the view. */ sharp?: V3; near?: number; limits?: { yaw: [number, number]; pitch: [number, number]; dist: [number, number]; pan?: number } }
export interface Touch { from: V3; dir: V3; x: number; y: number; down: boolean; dx: number; dy: number }
export interface Station {
  /** Called every frame. */ tick?(dt: number, t: number): void;
  /** True when it takes the drag; otherwise the drag turns the view. */ down?(p: Touch): boolean;
  move?(p: Touch): void; up?(p: Touch): void; wheel?(d: number): boolean; leave?(): void; end?(): void;
}
export function net(base: string, got: (bytes: number) => void, zipped = ".bin"): Assets {
  const read = async (p: string): Promise<Uint8Array> => {
    const r = await fetch(base + p); if (!r.ok) throw new Error(`${p}: ${r.status}`);
    if (!r.body) { const b = new Uint8Array(await r.arrayBuffer()); got(b.length); return b; }
    const rd = r.body.getReader(), parts: Uint8Array[] = []; let n = 0;
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; got(value.length); }
    const o = new Uint8Array(n); let k = 0; for (const x of parts) { o.set(x, k); k += x.length; } return o;
  };
  return {
    json: async (p) => JSON.parse(new TextDecoder().decode(await read(p))),
    bin: async (p) => {
      const b = await read(p.replace(/\.bin\.gz$/, zipped));
      if (b[0] !== 0x1f || b[1] !== 0x8b) return b.buffer as ArrayBuffer; // the server unpacked it already
      return new Response(new Blob([b as BlobPart]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
    },
    image: async (p) => createImageBitmap(new Blob([(await read(p)) as BlobPart], { type: "image/webp" }), { premultiplyAlpha: "none", colorSpaceConversion: "none" }),
  };
}
export class Stage {
  readonly gl: WebGL2RenderingContext; readonly r: Renderer; readonly lib: Library; station: Station | null = null;
  view: View = { at: [0, 0, 1], yaw: 0, pitch: 0.2, dist: 1.4 }; private now: View = { ...this.view };
  onframe: ((ms: number, dt: number) => void) | null = null; time = 0; frameMs = 16; quality = 1; paused = false; still = false;
  /** On foot, when `walker.on`. */ readonly walker = new Walker(); /** A short press that no station took, while on foot. */ ontap: ((p: Touch) => void) | null = null; /** The pointer is held to the middle of the view. */ held = false;
  private readonly scenes = new Map<string, Promise<Scene>>(); private raf = 0; private last = 0; private gone = false;
  private readonly drag = new Map<number, { x: number; y: number }>(); private mode: "none" | "work" | "turn" | "pinch" = "none"; private pinch = 0;
  readonly canvas: HTMLCanvasElement; private readonly off: (() => void)[] = []; bytes = 0; onbytes: ((n: number) => void) | null = null;
  constructor(canvas: HTMLCanvasElement, assets: string | Assets, gl?: WebGL2RenderingContext, zipped?: string) {
    this.canvas = canvas;
    const g = gl ?? canvas.getContext("webgl2", { antialias: false, alpha: false, powerPreference: "high-performance", preserveDrawingBuffer: false });
    if (!g) throw new Error("webgl2");
    this.gl = g; this.lib = new Library(g, typeof assets === "string" ? net(assets, (n) => { this.bytes += n; this.onbytes?.(this.bytes); }, zipped) : assets); this.r = new Renderer(g, this.lib);
    this.still = typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
    this.listen();
  }
  /** Fetch scenes, each once. `keep` names the meshes hands will touch. */
  load(names: string[], keep: string[] = []): Promise<Scene[]> {
    void this.lib.want("tiles/leather_rel.webp", { wrap: true, aniso: 4 });
    return Promise.all(names.map((n) => { let p = this.scenes.get(n); if (!p) { p = new Scene().load(this.gl, this.lib, n, keep); this.scenes.set(n, p); p.catch(() => this.scenes.delete(n)); } return p; }));
  }
  show(scenes: Scene[], view: View, station: Station | null): void {
    this.station?.end?.(); this.r.scenes = scenes; this.r.props = []; this.r.marks = []; this.r.press = { ...this.r.press, depth: 0, line: undefined }; this.r.lamp.power = 0; this.r.tongue = null; this.r.xray = 0; this.r.wb = [1, 1, 1]; this.r.exposure = 1; this.r.vignette = 0.3;
    this.r.person = { breath: 0, blink: 0, speak: 0, gaze: [0, -1, 0], pupil: 0.32, turn: 0 };
    this.go(view, true); this.station = station;
  }
  /** Stand in this room on foot: near `from`, looking at `to`. The same room keeps one's place. */
  stand(from: [number, number], to: V3, seat = false): void {
    const a = this.r.scenes.find((s) => s.env && s.meshes.some((m) => m.kind === "static")); if (!a) { this.walker.on = false; return; }
    this.walker.enter(a.dir, new Floor(a.env!.box, this.r.scenes), from, to, seat); this.walker.on = true;
  }
  /** Whether a hand gets there from where one stands. */
  reaches(p: V3, far = 1.25): boolean { return !this.walker.on || Math.hypot(...sub(p, this.walker.eye)) < far; }
  go(v: View, cut = false): void { this.view = { ...v, at: [...v.at] }; if (cut || this.still) this.now = { ...this.view, at: [...v.at] }; }
  /** The view never backs out through a wall. */
  private within(at: V3, dir: V3, dist: number): number {
    const b = this.r.scenes.find((s) => s.env && s.meshes.some((m) => m.kind === "static"))?.env?.box as [V3, V3] | undefined; if (!b) return dist;
    for (const i of [0, 1]) { const q = at[i] + dir[i] * dist, lo = b[0][i] + 0.12, hi = b[1][i] - 0.12; if (q < lo && dir[i] < 0) dist = Math.max(0.1, (lo - at[i]) / dir[i]); else if (q > hi && dir[i] > 0) dist = Math.max(0.1, (hi - at[i]) / dir[i]); }
    return dist;
  }
  cam(v0: View): Cam {
    const w = this.walker; if (w.on && (v0 === this.view || v0 === this.now)) { const eye = w.eye, d = w.dir, s = v0.sharp, f = s ? (s[0] - eye[0]) * d[0] + (s[1] - eye[1]) * d[1] + (s[2] - eye[2]) * d[2] : 9; return { eye, at: add(eye, d), fov: (w.fov * Math.PI) / 180, near: 0.05, far: 14, focus: f, aperture: s && f > 0.2 && f < 1.3 ? 0.007 : 0 }; }
    const c = Math.cos(v0.pitch), dir: V3 = [Math.sin(v0.yaw) * c, -Math.cos(v0.yaw) * c, Math.sin(v0.pitch)], v = { ...v0, dist: this.within(v0.at, dir, v0.dist) }; const s = v.sharp, f = s ? v.dist - (s[0] - v.at[0]) * dir[0] - (s[1] - v.at[1]) * dir[1] - (s[2] - v.at[2]) * dir[2] : v.dist; return { eye: mad(v.at, dir, v.dist), at: v.at, fov: ((v.fov ?? 32) * Math.PI) / 180, near: v.near ?? 0.03, far: 14, focus: f, aperture: v.aperture ?? 0 }; }
  geo(s: Shape): Geo { return this.r.geo(s); }
  meshGeo(m: Mesh): Geo { return { vao: m.vao, count: m.count, lo: m.lo, ext: m.ext, type: m.type }; }
  prop(geo: Geo, look: Look, model: M4 = identity(), hidden = false): Prop { const p: Prop = { geo, look, model, hidden }; this.r.props.push(p); return p; }
  /** The size the picture is drawn at, in the canvas's own pixels. */
  resize(): void {
    const c = this.canvas, b = c.getBoundingClientRect(), d = Math.min(1.75, globalThis.devicePixelRatio || 1), w = Math.max(2, Math.round(b.width * d)), h = Math.max(2, Math.round(b.height * d));
    if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
    this.r.resize(w * this.quality, h * this.quality);
  }
  start(): void { if (!this.raf && !this.gone) { this.last = 0; const f = (t: number): void => { this.raf = this.gone || this.paused ? 0 : requestAnimationFrame(f); this.frame(t); }; this.raf = requestAnimationFrame(f); } }
  pause(on: boolean): void { this.paused = on; if (!on) this.start(); }
  frame(t: number): void {
    const real = this.last ? t - this.last : 16; this.last = t; const dt = Math.min(0.05, real / 1000); this.time += dt;
    if (real < 200) this.frameMs += (real - this.frameMs) * 0.05;
    this.adapt(real);
    const n = this.now, v = this.view, k = 7;
    n.yaw = damp(n.yaw, v.yaw, k, dt); n.pitch = damp(n.pitch, v.pitch, k, dt); n.dist = damp(n.dist, v.dist, k, dt); n.fov = damp(n.fov ?? 32, v.fov ?? 32, k, dt); n.near = v.near; n.aperture = v.aperture; n.sharp = v.sharp;
    for (let i = 0; i < 3; i++) n.at[i] = damp(n.at[i], v.at[i], k, dt);
    if (this.walker.on) { this.walker.still = this.still; this.walker.step(dt); }
    this.r.cam = this.cam(n);
    // breathing 14 a minute, a blink every few seconds
    const p = this.r.person, b = (this.time * 14) / 60; p.breath = this.still ? 0.3 : 0.5 - 0.5 * Math.cos(2 * Math.PI * (b % 1) ** 0.85);
    const shut = (s: number): number => s < 0.085 ? ease(s / 0.085) : s < 0.12 ? 1 : s < 0.34 ? 1 - ease((s - 0.12) / 0.22) : 0; // lids fall fast and lift slowly
    p.blink = this.still ? 0 : Math.max(shut(this.time % 3.9), shut((this.time + 1.7) % 9.3));
    this.station?.tick?.(dt, this.time);
    if (this.canvas.width) { this.resize(); this.r.draw(this.time); }
    this.onframe?.(this.frameMs, dt);
  }
  private slow = 0; private quick = 0;
  private adapt(ms: number): void { // draw fewer picture elements when the machine cannot keep up
    if (ms > 400) return;
    this.slow = ms > 27 ? this.slow + 1 : Math.max(0, this.slow - 2); this.quick = ms < 18 ? this.quick + 1 : 0;
    if (this.slow > 24 && this.quality > 0.5) { this.quality = Math.max(0.5, this.quality * 0.84); this.slow = 0; this.quick = -600; }
    else if (this.quick > 400 && this.quality < 1) { this.quality = Math.min(1, this.quality * 1.12); this.quick = 0; }
  }
  touch(x: number, y: number, dx = 0, dy = 0, down = false): Touch { const q = this.r.ray(x, y); return { ...q, x, y, down, dx, dy }; }
  private listen(): void {
    const c = this.canvas; if (!c.addEventListener) return;
    const on = (n: string, f: (e: any) => void, o?: AddEventListenerOptions): void => { c.addEventListener(n, f, o); this.off.push(() => c.removeEventListener(n, f, o)); };
    let tapped = { t: 0, d: 0 };
    const at = (e: PointerEvent): [number, number] => { const b = c.getBoundingClientRect(); return [(e.clientX - b.left) / b.width, (e.clientY - b.top) / b.height]; };
    on("contextmenu", (e: Event) => e.preventDefault());
    on("pointerdown", (e: PointerEvent) => {
      const [x, y] = at(e); c.setPointerCapture?.(e.pointerId); this.drag.set(e.pointerId, { x, y });
      if (this.drag.size === 2) { if (this.mode === "work") this.station?.up?.(this.touch(x, y)); this.mode = "pinch"; const [a, b] = [...this.drag.values()]; this.pinch = Math.hypot(a.x - b.x, a.y - b.y); return; }
      tapped = { t: performance.now(), d: 0 };
      if (this.held) { const q = this.touch(0.5, 0.5, 0, 0, true); this.mode = this.station?.down?.(q) ? "work" : "turn"; return; }
      this.mode = e.button === 2 || e.shiftKey || !this.station?.down?.(this.touch(x, y, 0, 0, true)) ? "turn" : "work";
    });
    on("pointermove", (e: PointerEvent) => {
      if (this.held) { this.walker.look((e.movementX ?? 0) * 0.0024, (e.movementY ?? 0) * 0.0024); this.station?.move?.(this.touch(0.5, 0.5, 0, 0, this.mode === "work")); return; }
      const [x, y] = at(e), p = this.drag.get(e.pointerId), dx = p ? x - p.x : 0, dy = p ? y - p.y : 0; if (p) { p.x = x; p.y = y; tapped.d += Math.abs(dx) + Math.abs(dy); }
      if (this.mode === "pinch" && this.drag.size === 2) { const [a, b] = [...this.drag.values()], d = Math.hypot(a.x - b.x, a.y - b.y); this.zoom(this.pinch / Math.max(d, 0.02)); this.pinch = d; this.turn(dx * 0.5, dy * 0.5); return; }
      if (this.mode === "turn" && p) this.turn(dx, dy); else this.station?.move?.(this.touch(x, y, dx, dy, this.mode === "work"));
    });
    const up = (e: PointerEvent): void => { const [x, y] = at(e); this.drag.delete(e.pointerId); if (this.mode === "turn" && this.walker.on && tapped.d < 0.02 && performance.now() - tapped.t < 450) this.ontap?.(this.held ? this.touch(0.5, 0.5) : this.touch(x, y)); if (this.mode === "work") this.station?.up?.(this.touch(x, y)); if (!this.drag.size) this.mode = "none"; };
    on("pointerup", up); on("pointercancel", up); on("pointerleave", () => { if (!this.drag.size) this.station?.leave?.(); });
    on("wheel", (e: WheelEvent) => { e.preventDefault(); if (!this.station?.wheel?.(Math.sign(e.deltaY))) this.zoom(Math.exp(Math.sign(e.deltaY) * 0.09)); }, { passive: false });
  }
  turn(dx: number, dy: number): void { if (this.walker.on) { this.walker.look(dx * -1.6, dy * -1.1); return; } const v = this.view, l = v.limits; v.yaw -= dx * 2.4; v.pitch += dy * 1.7; if (l) { v.yaw = clamp(v.yaw, ...l.yaw); v.pitch = clamp(v.pitch, ...l.pitch); } else v.pitch = clamp(v.pitch, -0.2, 1.4); }
  zoom(k: number): void { if (this.walker.on) { this.walker.lens = clamp(this.walker.lens * k, 14, 62); return; } const v = this.view, l = v.limits?.dist ?? [0.25, 3]; v.dist = clamp(v.dist * k, ...l); }
  /** Slide the view over the scene, in metres. */
  slide(d: V3): void { const v = this.view; for (let i = 0; i < 3; i++) v.at[i] += d[i]; }
  dispose(): void { this.gone = true; cancelAnimationFrame(this.raf); this.station?.end?.(); this.off.forEach((f) => f()); this.gl.getExtension("WEBGL_lose_context")?.loseContext(); }
}
const ease = (x: number): number => x * x * (3 - 2 * x);
/** Living eyes never rest on one point: small jumps a few times a second, in radians. */
export function flicker(t: number): [number, number] { const i = Math.floor(t * 2.3), r = (n: number): number => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s) - 0.5; }; return [r(i) * 0.035, r(i + 97) * 0.022]; }
/** A hand's place: z out of the skin, fingers pointing along `y` as nearly as the skin allows; `left` mirrors it. */
export function hold(p: V3, n: V3, y: V3, left = false, lift = 0): M4 { const z = unit(n), x0 = cross(y, z), x = unit(len(x0) < 1e-4 ? [1, 0, 0] : x0), Y = cross(z, x), q = mad(p, z, lift); return frame(left ? [-x[0], -x[1], -x[2]] : x, Y, z, q); }
export { sub };
