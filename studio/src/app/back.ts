/** The bare back: feel for the bones, needle it, or work on it with the hands. */
import { h, T, choice, slider, type Slider } from "./ui.ts";
import { drawing, Work } from "./kit.ts";
import { type Needle, Session, type Spot, spots } from "../hands/needling.ts";
import { Tuina } from "../hands/tuina.ts";
import { Field, hit, slice } from "../hands/solid.ts";
import { add, along, clamp, cross, len, mad, mul, scaled, sub, turn, unit, type M4, type V3 } from "../core/math.ts";
import { hold, type Touch, type View } from "./stage.ts";
import { handle, shaft, swab, tube } from "./shapes.ts";
import type { Geo, Prop } from "../core/render.ts";
import type { Mesh } from "../core/scene.ts";
import type { Two } from "../data/types.ts";
import { door, trolley } from "./trolley.ts";
import { Arm } from "./arm.ts";
import type { Dial, Thing } from "./walk.ts";
import type { Deed } from "../hands/talk.ts";

const CART: V3 = [-1.30, -1.00, 0], DOOR: V3 = [1.35, -2.295, 0];

type Mark = { at: V3; n: V3; deep: V3 };
type Tool = "feel" | "swab" | "needle" | "out" | "press";
/** Where he is sore: in the tense muscle beside L3 to L5, more on the right, as the record says. */
export function sore(m: Record<string, Mark>, f: Field): { at: V3; n: V3 }[] {
  const y4 = m["sp-L4"].at[1], y5 = m["sp-L5"].at[1], c = m["sp-L4"].at[0], q = (x: number, y: number) => { const a = f.at(x, y); return { at: a.p, n: a.n }; };
  return [q(c - 0.047, y4 - 0.018), q(c - 0.023, y5 + 0.004), q(c + 0.047, y4 - 0.012)]; // over muscle, clear of the iliac crests
}
export abstract class BackWork extends Work {
  field!: Field; marksOf!: Record<string, Mark>; body!: Mesh; protected hands: Record<string, Prop[]> = {}; private readonly sleeves: Record<string, Mesh> = {}; private arm!: Arm; protected aim: { p: V3; n: V3 } | null = null; protected smooth: { p: V3; n: V3 } | null = null; protected mm = 1; see = 0; protected toward: V3 = [1, 0, 0];
  names(): string[] { return ["treat", "treat-tan", "hands"]; }
  keep(): string[] { return ["body", ...this.deep]; }
  private readonly deep = ["T10", "T11", "T12", "L1", "L2", "L3", "L4", "L5", "sacrum", "coccyx", "ilium.L", "ilium.R", "ischium.L", "ischium.R", "femur.L", "femur.R", "kidney.L", "kidney.R"];
  view(): View { const l = (this.meta("marks") as Record<string, Mark>)["sp-L4"].at; return { at: [l[0] - 0.02, l[1] + 0.02, l[2] - 0.02], yaw: -1.05, pitch: 0.86, dist: 0.95, fov: 32, limits: { yaw: [-2.6, 0.2], pitch: [0.28, 1.45], dist: [0.18, 1.5] } }; }
  begin(): void {
    this.body = this.mesh("body"); this.field = new Field(this.body); this.marksOf = this.meta("marks"); this.mm = this.meta("cun") * 1000;
    const H = this.scenes.at(-1)!; for (const x of H.meshes) x.hidden = true; this.arm = new Arm(this.s);
    for (const n of ["touch", "hold", "press", "roll"]) { const g = H.meshes.find((x) => x.name === n)!, c = H.meshes.find((x) => x.name === `${n}-sleeve`)!; this.sleeves[n] = c; this.hands[n] = [this.s.prop(this.s.meshGeo(g), { skin: `hands/${H.meta.skin.hand}` }, undefined, true), this.s.prop(this.s.meshGeo(c), { tile: "cotton", tint: [0.86, 0.88, 0.9], sheen: 0.2 }, undefined, true)]; }
    const l = this.marksOf["sp-L4"].at; this.s.r.shadow = { at: l, from: [-0.5, -0.15, 1], size: 0.75 }; this.cart = trolley(this.s, CART, 78); door(this.s, DOOR, Math.PI);
  }
  protected cart!: ReturnType<typeof trolley>;
  foot() { const l = (this.meta("marks") as Record<string, Mark>)["sp-L4"].at; return { at: [-0.72, l[1] - 0.05] as [number, number], face: l }; }
  deeds(): Deed[] { return ["breathe", "sit"]; }
  private lungs = 0;
  asked(x: Deed): boolean { if (x === "breathe") { this.lungs = this.s.time + 9; return true; } if (x === "sit") { this.d.go("look"); return true; } return false; }
  protected breathe(): void { const t = this.s.time; if (t < this.lungs) { const q = (9 - (this.lungs - t)) / 4.5; this.s.r.person.breath = 0.2 + 1.5 * (0.5 - 0.5 * Math.cos(q * 2 * Math.PI)); } }
  protected ways(): Thing[] { const c = this.d.facts.acts, n = this instanceof NeedleWork; return [
    { id: "door", at: [DOOR[0], DOOR[1] + 0.05, 1.2], r: 0.7, name: T("Back to the waiting hall", "回候诊大厅"), use: () => this.d.go("hall") },
    ...(n && c.tuina ? [{ id: "other", at: [-1.42, 0.42, 0.46] as V3, r: 0.26, name: T("Work with your hands instead: tuina", "改做推拿"), use: () => this.d.go("tuina") }] : !n && c["acu-insert"] ? [{ id: "other", at: [CART[0], CART[1], 0.86] as V3, r: 0.34, name: T("Needle instead", "改做针刺"), use: () => this.d.go("needle") }] : [])]; }
  /** What is carried, held up in view while it is not in use on him. */
  protected carry(): { p: V3; z: V3; y: V3 } | null { const w = this.s.walker; if (!w.on) return null; const d = w.dir, r: V3 = [Math.cos(w.head), -Math.sin(w.head), 0], u = cross(r, d); return { p: [0, 1, 2].map((i) => w.eye[i] + d[i] * 0.52 + r[i] * 0.17 - u[i] * 0.17) as V3, z: unit([u[0] * 0.8 - d[0] * 0.6, u[1] * 0.8 - d[1] * 0.6, u[2] * 0.8 - d[2] * 0.6]), y: unit([d[0] - r[0] * 0.35, d[1] - r[1] * 0.35, d[2] * 0.6 + 0.2]) }; }
  protected touchAt(p: Touch): { p: V3; n: V3 } | null { const q = this.field.ray(p.from, p.dir); return q && this.s.reaches(q.p, 1.3) ? q : null; }
  protected show(name: string | null, m?: M4): void { for (const [k, v] of Object.entries(this.hands)) for (const p of v) { p.hidden = k !== name; if (k === name && m) p.model = m; } this.arm.join(name ? this.sleeves[name] : null, name ? this.hands[name][1] : null, 1); }
  protected follow(dt: number): { p: V3; n: V3 } | null {
    this.s.r.shadow.size = this.s.walker.on ? 1.2 : 0.75; if (!this.aim) { this.smooth = null; return null; } const a = this.aim, s = this.smooth ?? a, k = 1 - Math.exp(-dt * 22);
    this.smooth = { p: mad(s.p, sub(a.p, s.p), k), n: unit(mad(s.n, sub(a.n, s.n), k)) }; const e = this.s.cam(this.s.view).eye, d = this.s.walker.on ? sub(this.smooth.p, [e[0], e[1], 0]) : sub(this.smooth.p, e); const q = Math.hypot(d[0], d[1]) || 1, c = 0.5, o = 0.866; this.toward = [(d[0] * c - d[1] * o) / q, (d[0] * o + d[1] * c) / q, 0]; return this.smooth; // the arm comes in from the worker's right, not from the camera
  }
  leave(): void { this.aim = null; this.show(null); }
  /** What the fingertips meet there. Bones are the atlas's, fitted under this skin. */
  feel(p: V3): { say: Two; key: string } {
    const m = this.marksOf, d = (k: string): number => len(sub(p, m[k].at)) * 1000; let best = "", e = 9; for (const k of Object.keys(m)) if (k.startsWith("sp-") && d(k) < e) { e = d(k); best = k; }
    if (best) return { key: best, say: T("A hard knob in the midline: the tip of a spine.", "正中线上的骨性突起：棘突。") };
    for (const s of ["L", "R"]) {
      if (d(`crest.${s}`) < 18) return { key: `crest.${s}`, say: T("The top of the hip bone. A line across from here meets the L4 spine.", "髂嵴最高点：两侧连线平第4腰椎棘突。") };
      if (d(`psis.${s}`) < 11) return { key: `psis.${s}`, say: T("A dimple over bone: the back corner of the hip bone.", "骨面上的小凹：髂后上棘。") };
      if (d(`troch.${s}`) < 26) return { key: `troch.${s}`, say: T("The greater trochanter, hard on the outer hip.", "股骨大转子：髋外侧骨性隆起。") };
      if (d(`knee.${s}`) < 14) return { key: `knee.${s}`, say: T("The middle of the crease, soft, between two tendons.", "腘横纹中点，两肌腱之间，柔软。") };
    }
    if (d("hiatus") < 16) return { key: "hiatus", say: T("A small gap at the foot of the sacrum: the hiatus.", "骶骨下端小凹：骶管裂孔。") };
    const c = m["sp-L4"].at, x = Math.abs(p[0] - c[0]) * 1000, inLow = p[1] > m["sp-L2"].at[1] - 0.03 && p[1] < m.hiatus.at[1];
    if (x < 9 && inLow) return { key: "gap", say: T("A soft gap between two spines.", "两棘突之间的软凹。") };
    if (x < 62 && inLow) return { key: "muscle", say: p[0] < c[0] ? T("A tight rope of muscle beside the spine, tighter on this side.", "椎旁肌紧张如索，此侧更明显。") : T("A tight rope of muscle beside the spine.", "椎旁肌紧张如索。") };
    return { key: "skin", say: T("Soft tissue.", "软组织。") };
  }
}

const tint = { steel: [0.60, 0.61, 0.62] as V3, copper: [0.62, 0.32, 0.12] as V3 };
export class NeedleWork extends BackWork {
  tool: Tool = "feel"; se!: Session; ref: { key: string; at: V3 } | null = null; tilt = 0; /** Which way it leans: 0 towards the feet, a quarter turn to his left. */ swing = 0; private spin = false; long = 40; sel: Needle | null = null; shown = false; private turns = 0; private last = ""; private grip = 0; private pressing = false;
  private g!: { handle: Geo; shaft: Geo; tube: Geo; swab: Geo }; private readonly sticks = new Map<number, Prop[]>(); private ghost: Prop[] = []; private ball!: Prop; private fig: ReturnType<typeof drawing> | null = null; private depth: Slider | null = null; private cut: { for: number; sig: string } = { for: 0, sig: "" };
  begin(): void {
    super.begin(); const pts = this.meta("points") as Record<string, { at: V3; n: V3 }>;
    this.se = new Session(spots(pts, sore(this.marksOf, this.field)), (id) => { this.d.step(id); if (id === "acu-prep") this.d.step("acu-position"); });
    const ray = (n: string[], at: V3, dir: V3): number => { let b = 999; for (const k of n) { const q = hit(this.mesh(k), at, dir, 0.16); if (q) b = Math.min(b, q.t * 1000); } return b; };
    this.se.kidney = (at, dir) => ray(["kidney.L", "kidney.R"], at, dir);
    this.se.bone = (at, dir) => ray(["L1", "L2", "L3", "L4", "L5", "sacrum", "ilium.L", "ilium.R", "ischium.R", "femur.L", "femur.R"], at, dir);
    this.g = { handle: this.s.geo(handle()), shaft: this.s.geo(shaft()), tube: this.s.geo(tube()), swab: this.s.geo(swab()) };
    this.ghost = [this.s.prop(this.g.shaft, { tint: tint.steel, rough: 0.2, metal: 1 }, undefined, true), this.s.prop(this.g.handle, { tint: tint.copper, rough: 0.3, metal: 1 }, undefined, true), this.s.prop(this.g.tube, { tint: [0.65, 0.75, 0.8], rough: 0.15, coat: 0.6 }, undefined, true)];
    this.ball = this.s.prop(this.g.swab, { tint: [0.86, 0.86, 0.84], rough: 1, sheen: 0.4 }, undefined, true);
    this.d.found(this.d.facts.first.skin);
  }
  hint() { const s = this.se?.stage; return s === "ready" ? T("Start with your hands, the needles and the sharps bin.", "先做手卫生，备针和锐器盒。") : this.tool === "feel" ? T("Feel along the back. Hip bones give you L4; count spines up from there.", "循按腰背：髂嵴定第4腰椎，再向上数棘突。") : this.tool === "needle" ? T("Touch a clean place to set the tube and tap the needle in.", "在已消毒处放置套管并叩针。") : this.tool === "swab" ? T("Swab each place before its needle.", "每个进针处先消毒。") : this.tool === "out" ? T("Touch each needle to take it out.", "逐一点按出针。") : T("Hold on the bleeding point.", "按住出血点。"); }
  /** The needle's line: upright to the skin, leaned by `tilt` degrees towards the feet. */
  private line(n: V3): V3 { const x0 = unit(cross(n, [0, 1, 0])), y0 = cross(n, x0), sw = (this.swing * Math.PI) / 180, x = unit(add(mul(x0, Math.cos(sw)), mul(y0, Math.sin(sw)))); const m = turn(x, (-this.tilt * Math.PI) / 180), d = mul(n, -1); return unit([m[0] * d[0] + m[4] * d[1] + m[8] * d[2], m[1] * d[0] + m[5] * d[1] + m[9] * d[2], m[2] * d[0] + m[6] * d[1] + m[10] * d[2]]); }
  private stick(q: { at: V3; dir: V3; depth: number; long: number }, p: Prop[]): void {
    const up = mul(q.dir, -1), out = (q.long - q.depth) / 1000, m = along(q.at, up), thick = Math.max(0.00015, len(sub(this.s.cam(this.s.view).eye, q.at)) * 0.00042), k = m.slice(); for (let i = 0; i < 3; i++) { k[i] *= thick; k[4 + i] *= thick; k[8 + i] *= out; }
    p[0].model = k; const g = along(mad(q.at, up, out), up); p[1].model = scaled(g, 1); p[0].hidden = p[1].hidden = false;
  }
  private dress(): void { // needles in the skin, and what is drawn on it
    const R = this.s.r; R.marks = [];
    for (const n of this.se.needles) { let p = this.sticks.get(n.id); if (!p) { p = [this.s.prop(this.g.shaft, { tint: tint.steel, rough: 0.2, metal: 1 }), this.s.prop(this.g.handle, { tint: tint.copper, rough: 0.3, metal: 1 })]; this.sticks.set(n.id, p); } if (n.out) p[0].hidden = p[1].hidden = true; else { this.stick(n, p); R.marks.push({ at: n.at, r: 0.011, c: [1.06, 0.80, 0.76], a: n.deqi ? 0.55 : 0.25 }); } }
    for (const [id, p] of this.sticks) if (!this.se.needles.some((n) => n.id === id)) p[0].hidden = p[1].hidden = true;
    if (this.se.bleed) { const s = this.se.spots.find((x) => x.id === this.se.bleed)!; R.marks.push({ at: s.at, r: 0.0022 + 0.0012 * (1 - this.se.pressed / 60), c: [0.35, 0.02, 0.02], a: 1 }); }
    if (this.shown) for (const s of this.se.left.slice(0, 6)) R.marks.push({ at: s.at, r: 0.0065, c: [0.05, 0.30, 0.26], a: -0.8 });
    if (this.ref) R.marks.push({ at: this.ref.at, r: 0.0045, c: [0.45, 0.12, 0.30], a: -0.7 });
  }
  things(): Thing[] {
    const s = this.se, c = this.cart, o: Thing[] = this.ways(), put = (id: string, k: keyof typeof c, name: Two, use: () => void): void => { o.push({ id, at: c[k], r: 0.09, name, use }); }, ready = (k: "hands" | "pack" | "bin"): void => { const r = s.prepare(k); this.tell(r.say, r.tone); this.last = ""; this.d.refresh(); };
    if (s.stage === "ready") { put("hands", "hands", T("Clean my hands", "手卫生"), () => ready("hands")); put("pack", "pack", T("Open ten sterile needles", "打开10支无菌针"), () => ready("pack")); put("bin", "bin", T("Bring the sharps bin to hand", "锐器盒就位"), () => ready("bin")); }
    if (s.stage === "insert") { if (this.tool !== "swab") put("swab", "swab", T("Pick up a swab", "取消毒棉球"), () => this.set("swab")); if (this.tool !== "needle") put("needle", "pack", T("Pick up a needle", "取针"), () => this.set("needle")); if (this.tool !== "feel") put("down", "bin", T("Put it down and use bare fingers", "放下，用手循按"), () => this.set("feel")); }
    return o;
  }
  dials(): Dial[] {
    const s = this.se, q = this.sel, mm = (v: number): string => `${v.toFixed(1)} mm`; if (!s || s.stage !== "insert") return [];
    if (q && !q.out && s.needles.includes(q)) return [{ id: "deep", name: T("Depth", "深度"), min: 3, max: q.long - 5, step: 0.5, get: () => q.depth, set: (v) => { const r = s.push(q, v); this.depth?.set(q.depth); this.tell(r.say, r.tone); this.section(); }, show: mm, keys: ["KeyF", "KeyR"] }];
    return this.tool === "needle" ? [{ id: "lean", name: T("Lean", "倾斜"), min: 0, max: 45, step: 1, get: () => this.tilt, set: (v) => { this.tilt = v; }, show: (v) => `${v.toFixed(0)}°`, keys: ["KeyF", "KeyR"] }, { id: "swing", name: T("Which way", "方向"), min: -180, max: 180, step: 5, get: () => this.swing, set: (v) => { this.swing = v; }, show: (v) => this.d.t(Math.abs(v) < 45 ? T("to the feet", "向足") : Math.abs(v) > 135 ? T("to the head", "向头") : v > 0 ? T("to his left", "向其左") : T("to his right", "向其右")), keys: ["KeyZ", "KeyX"] }] : [];
  }
  /** Held: turn the chosen needle, press on a bleeding point, or do what the tool does where you look. */
  hold(on: boolean): void { const q = this.sel; this.spin = on && !!q && !q.out && !q.deqi && this.se.stage === "insert"; if (this.spin) return; if (on && this.s.walker.on) this.down(this.s.touch(0.5, 0.5, 0, 0, true)); else if (!on) this.up(); }
  tick(dt: number): void {
    this.breathe(); if (this.spin && this.sel) { this.turns += dt * 1.1; const r = this.se.twirl(this.sel, this.turns); this.tell(r.say, r.tone); if (this.sel.deqi) { this.spin = false; this.sel = null; this.d.refresh(); } }
    const a = this.follow(dt); this.s.r.xray = this.see * 0.9; for (const g of this.ghost) g.hidden = true; this.ball.hidden = true; const pr = this.s.r.press; pr.depth = 0;
    if (a) {
      const y = this.toward;
      if (this.tool === "feel") { this.show("touch", hold(a.p, a.n, y, false, -0.0015)); pr.at = a.p; pr.radius = 0.014; pr.dir = mul(a.n, -1); pr.depth = 0.0035; }
      else if (this.tool === "swab") { const w: V3 = [a.p[0] + 0.006 * Math.cos(this.s.time * 9), a.p[1] + 0.006 * Math.sin(this.s.time * 9), a.p[2]], q = this.grip > 0 ? w : a.p; this.ball.hidden = false; this.ball.model = along(mad(q, a.n, 0.003), a.n); this.show("hold", hold(mad(q, a.n, 0.012), a.n, y)); }
      else if (this.tool === "needle" && this.se.stage === "insert") { const d = this.line(a.n), g = { at: a.p, dir: d, depth: 0, long: this.long }; this.stick(g, this.ghost); const m = along(a.p, mul(d, -1)), k = m.slice(); for (let i = 0; i < 3; i++) k[8 + i] *= (this.long + 18) / 1000; this.ghost[2].model = k; this.ghost[2].hidden = false; this.show("hold", hold(mad(a.p, mul(d, -1), 0.026), mul(d, -1), y)); }
      else if (this.tool === "press") { this.show("press", hold(a.p, a.n, y, false, this.pressing ? -0.002 : 0.004)); if (this.pressing) { pr.at = a.p; pr.radius = 0.016; pr.dir = mul(a.n, -1); pr.depth = 0.004; const r = this.se.press(a.p, dt * 10); this.tell(r.say, r.tone); if (!this.se.bleed) { this.pressing = false; this.d.refresh(); } } }
      else if (this.tool === "out") this.show("hold", hold(mad(a.p, a.n, 0.024), a.n, y));
      else this.show(null);
    } else {
      const c = this.tool === "swab" || (this.tool === "needle" && this.se.stage === "insert") || this.tool === "out" ? this.carry() : null; if (!c) this.show(null);
      else { this.show("hold", hold(c.p, c.z, c.y)); if (this.tool === "swab") { this.ball.hidden = false; this.ball.model = along(mad(c.p, c.z, -0.010), c.z); } else if (this.tool === "needle") this.stick({ at: mad(c.p, c.z, -0.026), dir: mul(c.z, -1), depth: 0, long: this.long }, this.ghost); }
    }
    this.grip = Math.max(0, this.grip - dt);
    if (this.se.stage === "retain" && this.running) { const was = Math.floor(this.se.minutes); this.se.pass(dt * 1.0); if (Math.floor(this.se.minutes) !== was) { const o = document.getElementById("clock"); if (o) o.textContent = this.clock(); if (this.se.minutes >= 20) { this.running = false; this.tell(T("Twenty minutes are up.", "20分钟到。"), "good"); this.d.refresh(); } } }
    this.dress();
  }
  running = false; private clock(): string { const m = this.se.minutes; return this.d.t(T(`${Math.floor(m)} of 20 minutes`, `已留${Math.floor(m)}分钟，共20分钟`)); }
  private tell(x: Two, tone?: "good" | "warn" | "bad"): void { if (x.en !== this.last) { this.last = x.en; this.d.say(x, tone); } }
  move(p: Touch): void {
    this.aim = this.touchAt(p); if (!this.aim) { this.show(null); return; }
    if (this.tool === "feel") {
      const f = this.feel(this.aim.p), a = this.aim.p; let say = f.say;
      const s = this.se.spots.find((x) => x.code.startsWith("A") && len(sub(a, x.at)) < 0.011); if (s) say = T("“There. That's the sore place.”", "“对，就是这里痛。”");
      if (this.ref) { const mid = this.marksOf["sp-L4"].at[0], c = (Math.abs(a[0] - mid) * 1000) / this.mm, up = (this.ref.at[1] - a[1]) * 1000; say = T(`${say.en} ${c.toFixed(1)} cun from the midline, ${Math.abs(up) < 4 ? "level with your mark" : `${Math.abs(up).toFixed(0)} mm ${up > 0 ? "above" : "below"} your mark`}.`, `${say.zh}旁开${c.toFixed(1)}寸，${Math.abs(up) < 4 ? "与标记平齐" : `在标记${up > 0 ? "上" : "下"}${Math.abs(up).toFixed(0)}毫米`}。`); }
      this.tell(say);
    }
  }
  down(p: Touch): boolean {
    const a = (this.aim = this.touchAt(p)); if (!a) return false;
    if (this.tool === "feel") { const f = this.feel(a.p); if (f.key.startsWith("sp-") || f.key.includes(".") || f.key === "hiatus") { this.ref = { key: f.key, at: this.marksOf[f.key].at }; this.tell(T("Marked. Now measure from here.", "已标记，由此量取。"), "good"); } this.move(p); return true; }
    if (this.tool === "swab") { const r = this.se.swab(a.p); this.grip = 0.8; this.tell(r.say, r.tone); this.d.refresh(); return true; }
    if (this.tool === "needle") {
      const near = this.se.inside.find((n) => len(sub(n.at, a.p)) < 0.012); if (near) { this.sel = near; this.d.refresh(); return true; }
      const r = this.se.insert(a.p, this.line(a.n), a.n, this.long); this.tell(r.say, r.tone); if (r.needle) { this.sel = r.needle; this.turns = 0; } this.d.refresh(); return true;
    }
    if (this.tool === "out") { const n = this.se.inside.map((q) => ({ q, e: len(sub(q.at, a.p)) })).sort((x, y) => x.e - y.e)[0]; if (n && n.e < 0.03) { const r = this.se.withdraw(n.q); this.tell(r.say, r.tone); if (this.se.bleed) this.tool = "press"; this.d.refresh(); } return true; }
    if (this.tool === "press") { this.pressing = true; return true; }
    return false;
  }
  up(): void { this.pressing = false; }
  /** A cut through him along the needle: skin, fat, muscle and the fitted bones. */
  private section(): void {
    const f = this.fig, q = this.sel; if (!f || !q) return; const sig = `${q.id}:${q.depth.toFixed(1)}`; if (sig === this.cut.sig) return; this.cut.sig = sig;
    const { g } = f, W = 300, H = 210, S = 2.0, u: V3 = [1, 0, 0], w = unit(sub(q.dir, mul(u, q.dir[0]))), X = (x: number): number => W / 2 + x * S, Y = (y: number): number => 34 + y * S; if (typeof g.fillRect !== "function") return;
    const spans = (seg: Float32Array): Map<number, number[]> => { const m = new Map<number, number[]>(); for (let i = 0; i < seg.length; i += 4) { let [x0, y0, x1, y1] = seg.subarray(i, i + 4); if (x0 > x1) [x0, y0, x1, y1] = [x1, y1, x0, y0]; for (let x = Math.ceil(x0 * S) ; x < x1 * S; x++) { const y = y0 + ((y1 - y0) * (x / S - x0)) / (x1 - x0 || 1); (m.get(x) ?? m.set(x, []).get(x)!).push(y); } } for (const v of m.values()) v.sort((a, b) => a - b); return m; };
    g.clearRect(0, 0, W, H); const skin = spans(slice(this.body, q.at, u, w, 0.11)), fat = q.spot?.startsWith("GB30") ? 24 : q.spot?.startsWith("BL40") ? 7 : 13;
    for (const [x, v] of skin) for (let i = 0; i + 1 < v.length; i += 2) { const a = v[i], b = v[i + 1], px = W / 2 + x, put = (from: number, to: number, c: string): void => { if (to > from) { g.fillStyle = c; g.fillRect(px, Y(from), 1.2, (to - from) * S); } }; put(a, b, "#8c3b34"); put(a, Math.min(b, a + fat), "#e6c27a"); put(a + fat, Math.min(b, a + fat + 1), "#f0e6d8"); put(a, Math.min(b, a + 2.2), "#d99f84"); }
    for (const s of this.scenes) for (const m of s.meshes) if (m.kind === "deep" && m.verts) { const c = m.name.startsWith("kidney") ? "#5c1420" : "#efe6cf"; for (const [x, v] of spans(slice(m, q.at, u, w, 0.11))) for (let i = 0; i + 1 < v.length; i += 2) { g.fillStyle = c; g.fillRect(W / 2 + x, Y(v[i]), 1.2, Math.max(1, (v[i + 1] - v[i]) * S)); } }
    const dx = q.dir[0] * q.depth, dy = Math.sqrt(1 - q.dir[0] ** 2) * q.depth, ox = q.dir[0] * (q.long - q.depth), oy = Math.sqrt(1 - q.dir[0] ** 2) * (q.long - q.depth), spot = this.se.spots.find((s) => s.id === q.spot)!;
    g.strokeStyle = "#1f7a68"; g.lineWidth = 5; g.globalAlpha = 0.6; g.beginPath(); g.moveTo(X(q.dir[0] * spot.depth[0]), Y(spot.depth[0])); g.lineTo(X(q.dir[0] * spot.depth[1]), Y(spot.depth[1])); g.stroke(); g.globalAlpha = 1;
    g.strokeStyle = "#101820"; g.lineWidth = 2; g.beginPath(); g.moveTo(X(-ox), Y(-oy)); g.lineTo(X(dx), Y(dy)); g.stroke(); g.fillStyle = "#101820"; g.beginPath(); g.arc(X(dx), Y(dy), 2.6, 0, 7); g.fill();
  }
  private set(tool: Tool): void { this.tool = tool; this.show(null); this.d.refresh(); }
  panel(): Node[] {
    const { t } = this.d, s = this.se, out: Node[] = [h("h2", { text: t(T("Acupuncture", "针刺")) })];
    if (s.stage === "ready") { const b = (k: "hands" | "pack" | "bin", x: Two): HTMLElement => h("button", { type: "button", "aria-pressed": String(s[k]), text: t(x), onclick: () => { const r = s.prepare(k); this.tell(r.say, r.tone); this.d.refresh(); } }); out.push(h("p", { text: t(T("He lies face down, a pillow under his abdomen, his face in the opening.", "患者俯卧，腹下垫枕，面部置于床洞。")) }), h("div", { class: "stack" }, b("hands", T("Clean my hands", "手卫生")), b("pack", T("Open ten sterile needles", "打开10支无菌针")), b("bin", T("Sharps bin to hand", "锐器盒就位")))); }
    const tools: [Tool, Two][] = s.stage === "ready" ? [["feel", T("Feel", "循按")]] : s.stage === "insert" ? [["feel", T("Feel", "循按")], ["swab", T("Swab", "消毒")], ["needle", T("Needle", "进针")]] : s.stage === "remove" ? [["out", T("Take out", "出针")]] : s.stage === "press" ? [["press", T("Press", "按压")]] : [];
    if (tools.length) { if (!tools.some((x) => x[0] === this.tool)) this.tool = tools[0][0]; out.push(choice(tools.map(([v, x]) => ({ v, t: t(x) })), this.tool, (v) => this.set(v), t(T("Tool", "工具")))); }
    if (s.stage === "insert" && this.tool === "needle") out.push(slider("tilt", t(T("Lean", "倾斜")), 0, 45, 1, this.tilt, (v) => `${v}°`, (v) => { this.tilt = v; }).el, choice([25, 40, 50, 75].map((v) => ({ v: String(v), t: `${v} mm` })), String(this.long), (v) => { this.long = Number(v); }, t(T("Needle length", "针长"))));
    const q = this.sel;
    if (q && !q.out && s.stage === "insert" && s.needles.includes(q)) {
      const sp = s.spots.find((x) => x.id === q.spot)!; this.fig ??= drawing(300, 210, t(T("Cut through the body along the needle", "沿针身的断面"))); this.cut.sig = "";
      this.depth = slider("depth", t(T("Depth", "深度")), 3, q.long - 5, 0.5, q.depth, (v) => `${v.toFixed(1)} mm`, (v) => { const r = s.push(q, v); this.depth!.set(q.depth); this.tell(r.say, r.tone); this.section(); });
      out.push(h("section", { class: "sel" }, h("h3", { text: t(sp.name) }), h("p", { class: "quiet", text: t(sp.where) }), this.fig.el, this.depth.el, h("div", { class: "row" }, h("button", { type: "button", class: "big", disabled: q.deqi, text: q.deqi ? t(T("Deqi", "已得气")) : t(T("Twirl", "捻转")), onclick: () => { this.turns += 0.8; const r = s.twirl(q, this.turns); this.tell(r.say, r.tone); if (q.deqi) this.d.refresh(); } }), h("button", { type: "button", text: t(T("Take it out", "退出")), onclick: () => { const r = s.abandon(q); this.sel = null; this.tell(r.say); this.d.refresh(); } }))));
      queueMicrotask(() => this.section());
    }
    if (s.stage === "retain") out.push(h("p", { id: "clock", class: "clock", text: this.clock() }), h("div", { class: "row" }, h("button", { type: "button", "aria-pressed": String(this.running), text: t(T("Let time pass", "计时留针")), onclick: () => { this.running = !this.running; this.d.refresh(); } }), h("button", { type: "button", text: t(T("Ask how he feels", "询问感受")), onclick: () => { const r = s.ask(); this.tell(r.say, r.tone); this.last = ""; } })), h("button", { type: "button", class: "big", text: t(T("Begin taking them out", "开始出针")), onclick: () => { const r = s.begin(); this.tell(r.say, r.tone); this.last = ""; if (r.ok) this.tool = "out"; this.d.refresh(); } }));
    if (s.stage === "note") out.push(h("button", { type: "button", class: "big", text: t(T("Record the session", "记录治疗")), onclick: () => { const r = s.record(); this.tell(r.say, r.tone); this.d.refresh(); } }));
    if (s.stage === "done") { const k = s.score(); out.push(h("section", { class: "found" }, h("h3", { text: t(T("Your session", "本次治疗")) }), h("p", { text: t(T(`Ten in, ten out. On average ${k.off.toFixed(1)} mm from the point, the furthest ${k.worst.toFixed(1)} mm.`, `进10支，出10支。平均偏离穴位${k.off.toFixed(1)}毫米，最远${k.worst.toFixed(1)}毫米。`)) }))); }
    if (s.stage !== "ready") out.push(h("ol", { class: "points" }, s.spots.map((x) => { const n = s.needles.find((y) => y.spot === x.id); return h("li", { class: n ? (n.out ? "out" : n.deqi ? "in" : "half") : "" }, h("button", { type: "button", text: t(x.name), title: t(x.where), onclick: () => { if (n && !n.out) this.sel = n; this.s.go({ ...this.s.view, at: [...x.at], dist: 0.55 }); this.tell(x.where); this.d.refresh(); } })); })));
    out.push(h("div", { class: "row" }, h("label", { class: "tick" }, h("input", { id: "see", type: "checkbox", checked: this.see > 0, onchange: (e: Event) => { this.see = (e.target as HTMLInputElement).checked ? 1 : 0; } }), t(T("Look through the skin", "透视骨骼"))), h("label", { class: "tick" }, h("input", { id: "help", type: "checkbox", checked: this.shown, onchange: (e: Event) => { this.shown = (e.target as HTMLInputElement).checked; } }), t(T("Show me the points", "显示穴位")))));
    return out;
  }
  spotOf(id: string): Spot { return this.se.spots.find((x) => x.id === id)!; }
}

export class TuinaWork extends BackWork {
  tu!: Tuina; force = 0.5; /** Rolls a second. */ pace = 2; private phase = 0; private was: V3 | null = null; private speed = 0; private held = false; private last = "";
  begin(): void { super.begin(); this.tu = new Tuina((id) => this.d.step(id)); this.d.found(this.d.review ? this.d.facts.review.back : this.d.facts.first.back); }
  things(): Thing[] { return this.ways(); }
  dials(): Dial[] { return [{ id: "force", name: T("Pressure", "力度"), min: 0, max: 1, step: 0.03, get: () => this.force, set: (v) => { this.force = v; const i = document.getElementById("force") as HTMLInputElement | null; if (i) { i.value = String(v); i.dispatchEvent(new Event("input")); } }, show: (v) => `${this.d.t(v < 0.28 ? T("light", "轻") : v < 0.82 ? T("firm", "适中") : T("too hard", "过重"))} ${Math.round(v * 100)}`, keys: ["KeyF", "KeyR"] }, { id: "pace", name: T("Rolls a second", "每秒滚动"), min: 0.4, max: 4, step: 0.1, get: () => this.pace, set: (v) => { this.pace = v; }, show: (v) => v.toFixed(1), keys: ["KeyZ", "KeyX"] }]; }
  hold(on: boolean): void { if (on && this.s.walker.on) this.down(this.s.touch(0.5, 0.5, 0, 0, true)); else this.up(); }
  hint() { return T("Hold and roll along the muscles beside the spine, both sides, from the ribs to the hips.", "按住并沿两侧椎旁肌来回滚动，自肋下至髋部。"); }
  tick(dt: number): void {
    this.breathe(); this.phase += dt * this.pace * 6.283; if (this.held && this.s.held) this.aim = this.touchAt(this.s.touch(0.5, 0.5)); const a = this.follow(dt), pr = this.s.r.press; pr.depth = 0; if (!a) { this.show(null); return; }
    const v = this.was ? len(sub(a.p, this.was)) / Math.max(dt, 0.004) : 0; this.was = a.p; this.speed += (v - this.speed) * Math.min(1, dt * 6);
    const sway = Math.sin(this.phase) * (this.held ? 0.35 : 0.08), y = this.toward, k = turn(y, sway), n: V3 = unit([k[0] * a.n[0] + k[4] * a.n[1] + k[8] * a.n[2], k[1] * a.n[0] + k[5] * a.n[1] + k[9] * a.n[2], k[2] * a.n[0] + k[6] * a.n[1] + k[10] * a.n[2]]);
    this.show("roll", hold(a.p, n, y, false, this.held ? -0.003 - this.force * 0.004 : 0.006));
    if (this.held) {
      pr.at = a.p; pr.radius = 0.030; pr.dir = mul(a.n, -1); pr.depth = 0.003 + this.force * 0.010;
      const m = this.marksOf, mm = (a.p[0] - m["sp-L4"].at[0]) * 1000, y0 = m["sp-L2"].at[1], y1 = m["psis.L"].at[1], r = this.tu.work(Math.sign(mm), mm, (a.p[1] - y0) / (y1 - y0), this.force, this.speed > 0.02 && this.pace >= 0.8, dt * 0.75);
      if (r.say.en !== this.last) { this.last = r.say.en; this.d.say(r.say, r.tone); const o = document.getElementById("mins"); if (o) o.textContent = this.mins(); }
      if (this.tu.finished) this.d.refresh();
    }
    const R = this.s.r; R.marks = []; const c = this.marksOf["sp-L4"].at[0], y0 = this.marksOf["sp-L2"].at[1], y1 = this.marksOf["psis.L"].at[1];
    this.tu.done.forEach((q, i) => { if (q > 0.05) { const s = i < 4 ? 1 : -1, p = this.field.at(c + s * 0.042, y0 + ((i % 4) + 0.5) * ((y1 - y0) / 4)); R.marks.push({ at: p.p, r: 0.045, c: [1.05, 0.84, 0.80], a: Math.min(0.5, q * 0.22) }); } });
  }
  private mins(): string { return this.d.t(T(`${this.tu.minutes.toFixed(0)} of 15 minutes`, `已做${this.tu.minutes.toFixed(0)}分钟，共15分钟`)); }
  move(p: Touch): void { this.aim = this.touchAt(p); }
  down(p: Touch): boolean { this.aim = this.touchAt(p); this.held = !!this.aim; return this.held; }
  up(): void { this.held = false; }
  panel(): Node[] {
    const { t } = this.d, x = this.d.review ? this.d.facts.review.back : this.d.facts.first.back;
    return [h("h2", { text: t(T("Tuina", "推拿")) }), x ? h("section", { class: "found" }, h("h3", { text: t(x.how) }), h("p", { text: t(x.finding) })) : h("span"), slider("force", t(T("Pressure", "力度")), 0, 1, 0.01, this.force, (v) => t(v < 0.28 ? T("light", "轻") : v < 0.82 ? T("firm", "适中") : T("too hard", "过重")), (v) => { this.force = v; }).el, h("p", { id: "mins", class: "clock", text: this.mins() }), h("button", { type: "button", class: "big", text: t(T("Ask how the pressure feels", "询问力度")), onclick: () => { const r = this.tu.ask(); this.d.say(r.say, r.tone); this.last = ""; } }), this.tu.finished ? h("section", { class: "found" }, h("p", { text: t(this.d.facts.acts.tuina?.response ?? T("Done.", "完成。")) })) : h("span"), h("label", { class: "tick" }, h("input", { id: "see2", type: "checkbox", onchange: (e: Event) => { this.see = (e.target as HTMLInputElement).checked ? 1 : 0; this.s.r.xray = this.see * 0.9; } }), t(T("Look through the skin", "透视骨骼")))];
  }
}
export { clamp, add };
