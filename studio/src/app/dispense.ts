/** The dispensary bench: read the sheet, open the drawer, weigh, check, release. */
import { h, T, choice } from "./ui.ts";
import { Work } from "./kit.ts";
import { Dispensing } from "../hands/dispensing.ts";
import { dish, grain, granule } from "./herbs.ts";
import { block, heap, joined, turned } from "./shapes.ts";
import { damp, frame, shift, type M4, type V3 } from "../core/math.ts";
import { picture } from "../core/gl.ts";
import type { Prop } from "../core/render.ts";
import type { Touch, View } from "./stage.ts";
import type { Dial, Thing } from "./walk.ts";
/** A liquid-crystal number: seven bars to a figure, drawn as a small picture. */
function figures(text: string): { width: number; height: number; data: Uint8Array } {
  const W = 256, H = 64, d = new Uint8Array(W * H * 4), on: Record<string, string> = { "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "" };
  for (let i = 0; i < W * H; i++) d.set([124, 140, 116, 255], i * 4);
  const bar = (x: number, y: number, w: number, h: number, c: number[]): void => { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) { const k = i + Math.round((H - j) * 0.10); if (k >= 0 && k < W) d.set([...c, 255], (j * W + k) * 4); } };
  let x = W - 60; const ink = [22, 28, 22], pale = [116, 131, 108]; bar(W - 34, 26, 16, 4, ink); bar(W - 38, 30, 4, 18, ink); bar(W - 34, 48, 16, 4, ink); bar(W - 22, 38, 4, 14, ink); bar(W - 28, 38, 8, 4, ink);
  for (const ch of [...text.padStart(6)].reverse()) { if (ch === ".") { bar(x + 28, 50, 6, 6, ink); continue; } const s: Record<string, [number, number, number, number]> = { a: [4, 8, 18, 5], b: [20, 11, 5, 19], c: [20, 33, 5, 19], d: [4, 50, 18, 5], e: [1, 33, 5, 19], f: [1, 11, 5, 19], g: [4, 29, 18, 5] }; for (const [k, q] of Object.entries(s)) bar(x + q[0], q[1], q[2], q[3], (on[ch] ?? "").includes(k) ? ink : pale); x -= 33; }
  return { width: W, height: H, data: d };
}
const FRONT: [number, number, number] = [0.377, 0.022, 0.195];
export class DispenseWork extends Work {
  de!: Dispensing; version = 0; private slots!: [string, V3][]; private drawer!: Prop[]; private pull = 0; private open: { name: string; at: V3 } | null = null; private pile!: Prop; private bits!: Prop; private plate!: Prop; private pouring = 0; private hot = ""; private lcd!: Prop; private shown = ""; private amount = 0;
  names(): string[] { return ["dispensary", "dispensary-back"]; }
  view(): View { return { at: [0, 0.35, 1.18], yaw: 0, pitch: 0.10, dist: 1.62, fov: 42, near: 0.05, limits: { yaw: [-0.45, 0.45], pitch: [-0.05, 0.45], dist: [0.35, 1.9] } }; }
  private rate = 1; private get scale(): V3 { return this.meta("pan") as V3; }
  foot() { return { at: [0, -1.35] as [number, number], face: [0, 1.1, 1.15] as V3 }; }
  things(): Thing[] { const s = this.scale; return [
    ...(this.de?.pan.herb && !this.de.put.has(this.de.pan.herb[0]) ? [{ id: "check", at: s, r: 0.16, name: T("Check it and tip it into the sachet", "核对并装袋"), use: () => this.take() }] : []),
    { id: "door", at: [-1.35, -1.86, 1.2] as V3, r: 0.7, name: T("Back to the waiting hall", "回候诊大厅"), use: () => this.d.go("hall") }]; }
  dials(): Dial[] { return this.open ? [{ id: "rate", name: T("How fast it pours", "倒药快慢"), min: 0.05, max: 2, step: 0.05, get: () => this.rate, set: (v) => { this.rate = v; }, show: (v) => `${(v * 2.6).toFixed(1)} g/s`, keys: ["KeyF", "KeyR"] }] : []; }
  hold(on: boolean): void { this.pour(on ? 1 : 0); if (!on) this.d.refresh(); }
  private days(): number { const m = /(\d+)天/.exec(this.d.facts.rx[this.version].dose.zh) ?? /(\d+)天/.exec(this.d.facts.id.includes("lbp") ? "7天" : "14天"); return m ? Number(m[1]) : 7; }
  begin(): void {
    this.slots = this.meta("slots"); this.start(0); const s = this.s, [W, D, H] = FRONT;
    const wood = { tile: "rosewood" }, front = s.geo(joined([block(W, D, H), block(W - 0.03, 0.004, H - 0.03)])), box = s.geo(joined([block(W - 0.03, 0.30, 0.008)].concat([-1, 1].map((k) => { const b = block(0.008, 0.30, H * 0.62); return { ...b, pos: (b.pos as number[]).map((v, i) => (i % 3 === 0 ? v + k * (W / 2 - 0.02) : i % 3 === 2 ? v + H * 0.31 : v)) }; })))), knob = s.geo(turned([[0, 0], [0.011, 0], [0.012, 0.004], [0.005, 0.008], [0.008, 0.016], [0, 0.018]], 20));
    this.drawer = [s.prop(front, wood, undefined, true), s.prop(box, wood, undefined, true), s.prop(knob, { tile: "brass" }, undefined, true)];
    this.pile = s.prop(s.geo(heap()), { tint: [0.4, 0.3, 0.2], rough: 0.9 }, undefined, true);
    this.plate = s.prop(s.geo(turned([[0, 0.002], [0.062, 0.002], [0.074, 0.010], [0.076, 0.012], [0.074, 0.013], [0.060, 0.005], [0, 0.005]], 48)), { tint: [0.80, 0.82, 0.80], rough: 0.12, coat: 0.5 }, shift([0.30, -0.62, 0.92]), true);
    this.bits = s.prop(s.geo(block(0.01, 0.01, 0.01)), { rough: 0.75 }, shift([0.30, -0.62, 0.924]), true);
    this.lcd = s.prop(s.geo({ pos: [-0.055, 0, -0.014, 0.055, 0, -0.014, 0.055, 0, 0.014, -0.055, 0, 0.014], nor: [0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1, 0], uv: [0, 0, 1, 0, 1, 1, 0, 1], idx: [0, 1, 2, 0, 2, 3] }), { rough: 0.2, coat: 0.6 }, shift([0, -0.7318, 0.953])); this.lcd.shadow = false; this.shown = "";
    s.r.shadow = { at: [0.1, -0.6, 0.93], from: [-0.4, 0.2, 1], size: 1.1 };
  }
  start(v: number): void { this.version = v; this.de = new Dispensing(this.d.facts.rx[v].herbs, this.days(), (id) => this.d.step(id)); }
  hint() { return this.open ? T("Hold Pour until the balance agrees with the sheet.", "按住“倒药”，至秤上读数与处方相符。") : T("Find each herb's drawer by its label.", "按标签找到药斗。"); }
  private at(p: Touch): [string, V3] | null { // the cabinet's front stands at one depth
    const y = this.slots[0][1][1] - 0.02, t = (y - p.from[1]) / p.dir[1]; if (t < 0) return null; const x = p.from[0] + p.dir[0] * t, z = p.from[2] + p.dir[2] * t; return this.slots.find(([, c]) => Math.abs(c[0] - x) < 0.188 && Math.abs(c[2] - z) < 0.1) ?? null;
  }
  move(p: Touch): void { const q = this.at(p); this.hot = q ? q[0] : ""; const c = this.s.canvas; if (c.style) c.style.cursor = q ? "pointer" : ""; }
  down(p: Touch): boolean { const q = this.at(p); if (!q || (this.s.walker.on && !this.sees(p, q[1]))) return false; if (!this.s.reaches(q[1], 1.5)) { this.d.say(T("Walk round the bench to the drawers.", "请绕过工作台走到药柜前。")); return false; } this.pick(q[0]); return true; }
  /** The bench does not stand between. */ private sees(p: Touch, c: V3): boolean { const k = (-0.95 - p.from[1]) / p.dir[1]; return p.from[1] > -0.29 || k < 0 || p.from[2] + p.dir[2] * k > 0.96 || Math.abs(p.from[0] + p.dir[0] * k) > 1.5 || c[2] > 3; }
  pick(name: string): void {
    const q = this.slots.find((s) => s[0] === name); if (!q) return; const r = this.de.open(name); this.d.say(r.say, r.tone);
    if (this.de.pan.name === name || !r.ok) { this.open = { name, at: q[1] }; this.pull = 0; this.show(name); if (r.ok) this.s.go({ ...this.view(), at: [0.10, -0.35, 1.02], pitch: 0.42, dist: 0.98 }); }
    this.d.refresh();
  }
  private show(name: string): void { const g = this.s; this.bits.geo = g.geo(dish(name)); this.bits.look = { rough: 0.72, picture: picture(g.gl, grain(name), { srgb: true }) }; this.bits.hidden = this.plate.hidden = false; this.pile.look = { tint: granule(name), rough: 0.95 }; }
  tick(dt: number): void {
    this.pull = damp(this.pull, this.open ? 0.16 : 0, 6, dt); const o = this.open;
    this.drawer.forEach((p, i) => { p.hidden = !o; if (o) p.model = i === 2 ? frame([1, 0, 0], [0, 0, 1], [0, -1, 0], [o.at[0], o.at[1] - this.pull - 0.024, o.at[2] - 0.028]) : shift([o.at[0], o.at[1] - this.pull - (i ? -0.15 : 0.012), o.at[2] - (i ? 0.075 : 0)]); });
    if (this.pouring) { this.de.pour(this.pouring * dt * (this.pouring > 0 ? 2.6 : 2.0) * (this.fine ? 0.25 : 1) * (this.pouring > 0 ? this.rate : 1)); const o = typeof document === "undefined" ? null : document.getElementById("grams"); if (o) o.textContent = `${this.de.pan.grams.toFixed(1)} g`; }
    const g = this.de.pan.grams, says = g.toFixed(1); if (says !== this.shown) { this.shown = says; const old = this.lcd.look.picture; this.lcd.look = { rough: 0.2, coat: 0.6, picture: picture(this.s.gl, figures(says) as never, { srgb: true }) }; if (old) this.s.gl.deleteTexture(old); } this.amount = damp(this.amount, g, 14, dt); this.pile.hidden = this.amount < 0.05; const k = Math.cbrt(this.amount / 15), pan = this.meta("pan") as V3; const m: M4 = shift(pan); m[0] = m[5] = 0.030 + 0.034 * k; m[10] = 0.004 + 0.016 * k; this.pile.model = m;
  }
  fine = false; pour(sign: number): void { if (sign && !this.s.reaches(this.scale, 1.75)) { this.d.say(T("Carry it to the balance on the bench.", "请拿到工作台的秤上称量。")); sign = 0; } this.pouring = sign; }
  private take(): void { const r = this.de.accept(); this.d.say(r.say, r.tone); if (r.ok) { this.open = null; this.bits.hidden = this.plate.hidden = true; this.s.go(this.view()); } this.d.refresh(); }
  panel(): Node[] {
    const { t } = this.d, d = this.de, rx = this.d.facts.rx, held = (id: string, sign: number, x: string): HTMLElement => { const b = h("button", { type: "button", id, text: x, disabled: !d.pan.herb || d.put.has(d.pan.herb[0]) }); const go = (e: Event): void => { e.preventDefault(); this.pour(sign); }, stop = (): void => { if (this.pouring) { this.pour(0); this.d.refresh(); } }; b.addEventListener("pointerdown", go); for (const n of ["pointerup", "pointerleave", "pointercancel", "blur"]) b.addEventListener(n, stop); b.addEventListener("keydown", (e) => { if ((e.key === " " || e.key === "Enter") && !e.repeat) go(e); }); b.addEventListener("keyup", stop); return b; };
    return [h("h2", { text: t(T("Dispensary", "药房")) }), rx.length > 1 ? choice(rx.map((r, i) => ({ v: String(i), t: r.act.endsWith("substitute") ? t(T("Version 2: 槲寄生", "第2版：槲寄生")) : r.act.endsWith("reduce") ? t(T("Version 2: less 炙甘草", "第2版：减炙甘草")) : t(T("Version 2: left out", "第2版：去药")) })), String(this.version), (v) => { this.start(Number(v)); this.open = null; this.bits.hidden = this.plate.hidden = true; this.d.refresh(); }, t(T("Prescription version", "处方版本"))) : h("span"),
      h("p", { class: "quiet", text: t(T("Concentrated granules, weighed as the crude herb they stand for, for one day.", "浓缩颗粒，以饮片当量计，为一日量。")) }),
      h("div", { class: "scale" }, h("output", { id: "grams", text: `${d.pan.grams.toFixed(1)} g` }), h("span", { text: d.pan.herb ? `${d.pan.name} · ${d.pan.herb[2]} g` : d.pan.name ? `${d.pan.name}` : t(T("Empty", "空")) })),
      h("div", { class: "row" }, held("pour", 1, t(T("Pour", "倒药"))), held("back", -1, t(T("Take back", "取回"))), h("label", { class: "tick" }, h("input", { id: "fine", type: "checkbox", checked: this.fine, onchange: (e: Event) => { this.fine = (e.target as HTMLInputElement).checked; } }), t(T("Slowly", "慢倒")))), h("button", { type: "button", class: "big", disabled: !d.pan.herb, text: t(T("Weight is right", "称量完成")), onclick: () => this.take() }),
      h("ol", { class: "sheet" }, d.list.map((x) => h("li", { class: d.put.has(x[0]) ? "in" : "" }, h("button", { type: "button", onclick: () => this.pick(x[0]) }, h("b", { text: x[0] }), h("i", { text: x[1] }), h("span", { text: `${x[2]} g` }))))),
      h("div", { class: "row" }, h("button", { type: "button", disabled: !d.left.length || d.put.size < 3, text: t(T("Let a colleague weigh the rest", "请同事称其余")), onclick: () => { d.help(); this.open = null; this.bits.hidden = this.plate.hidden = true; this.s.go(this.view()); this.d.say(T("The rest are weighed. Check them all yourself.", "其余已称好，请自行全部核对。")); this.d.refresh(); } }), h("button", { type: "button", text: t(T("Check against the sheet", "核对处方")), onclick: () => { const r = d.check(); this.d.say(r.say, r.tone); this.d.refresh(); } }), h("button", { type: "button", class: "big", disabled: d.released, text: t(T("Release", "发药")), onclick: () => { const r = d.release(); this.d.say(r.say, r.tone); this.d.refresh(); } })),
      d.released ? h("section", { class: "found" }, h("p", { text: t(this.d.facts.acts.dispense?.response) })) : h("span")];
  }
}
