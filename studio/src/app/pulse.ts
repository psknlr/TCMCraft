/** Three fingers on the right wrist. */
import { h, T, choice, slider } from "./ui.ts";
import { drawing, Work } from "./kit.ts";
import { type Beat, beatOf, felt, PLACES, WORDS } from "../hands/pulse.ts";
import { hit } from "../hands/solid.ts";
import { add, clamp, cross, dot, mad, mul, sub, unit, type V3 } from "../core/math.ts";
import { hold, type Touch, type View } from "./stage.ts";
import type { Prop } from "../core/render.ts";
import type { Mesh } from "../core/scene.ts";
import { Arm } from "./arm.ts";
import { Sitter } from "./sitter.ts";
import { consultAsked, consultDeeds, consultThings } from "./look.ts";
import type { Dial, Thing } from "./walk.ts";
import type { Deed } from "../hands/talk.ts";

/** How far in from the wrist's thumb side the artery runs, as a part of its width: 9 to 11 mm on these three wrists. In 19
 * dissected hands its palmar branch left it 9.4 mm (SD 1.1) from the styloid (Kasikcioglu 2024, doi 10.1007/s00276-024-03554-z). */
const INSET = 0.2;
export class PulseWork extends Work {
  press = 0.35; across = 5; along = 6; beat!: Beat; taps: number[] = []; picked = new Map<string, string>(); private a!: V3; private r!: V3; private g!: V3; private hand!: Prop; private cuff!: Prop; private arm!: Arm; private sleeve!: Mesh; private at0: V3 = [0, 0, 0]; private n0: V3 = [0, 0, 1];
  private readonly trace: number[][] = [[], [], []]; private fig: ReturnType<typeof drawing> | null = null; private said = false; now = 0;
  names(): string[] { return ["consult", "consult-back", `consult-${this.d.facts.who}`, "hands"]; }
  keep(): string[] { return ["body"]; }
  view(): View { this.where(); return { at: mad(this.g, this.a, 0.01), yaw: 0.95, pitch: 0.78, dist: 0.38, fov: 30, aperture: 0.006, limits: { yaw: [-0.9, 1.7], pitch: [0.3, 1.3], dist: [0.2, 0.8] } }; }
  private readonly who = new Sitter();
  foot() { this.where(); return { at: [-0.3, -1.3] as [number, number], face: this.g, seat: true }; }
  things(): Thing[] { return consultThings(this, "pulse"); }
  asked(x: Deed): boolean { return consultAsked(this, this.who, x); }
  deeds(): Deed[] { return consultDeeds(this).filter((x) => x !== "wrist"); }
  dials(): Dial[] { const t = this.d.t; return this.near ? [
    { id: "press", name: T("Pressure", "指力"), min: 0, max: 1, step: 0.03, get: () => this.press, set: (v) => this.set(v), show: (v) => `${t(v < 0.34 ? T("light", "浮") : v < 0.67 ? T("middle", "中") : T("deep", "沉"))} ${Math.round(v * 100)}`, keys: ["KeyF", "KeyR"] },
    { id: "along", name: T("Along the arm", "沿前臂"), min: -30, max: 34, step: 1, get: () => this.along, set: (v) => { this.along = v; }, show: (v) => `${v.toFixed(0)} mm`, keys: ["KeyZ", "KeyX"] },
    { id: "across", name: T("Across the wrist", "横向"), min: -24, max: 12, step: 1, get: () => this.across, set: (v) => { this.across = v; }, show: (v) => `${v.toFixed(0)} mm`, keys: ["BracketLeft", "BracketRight"] },
  ] : []; }
  /** Close enough to the wrist to have a hand on it. */ private get near(): boolean { return this.s.reaches(this.g, 1.5); }
  get exam() { return this.d.review ? this.d.facts.review.pulse : this.d.facts.first.pulse; }
  /** The line of the artery, read from this wrist: guan lies level with the bony rise of the radius, 20 mm up from the
   * wrist joint, and the artery runs a fifth of the wrist's width in from its thumb side (see INSET). */
  private where(): void {
    const m = this.meta("marks"), w = m["wrist.R"] as V3, body = this.mesh("body"), v = body.verts!; this.a = unit(sub(m["lowerarm01.R"] as V3, w));
    const k = sub(m["finger2-1.R"] as V3, m["finger5-1.R"] as V3); this.r = unit(sub(k, mul(this.a, dot(k, this.a)))); const up = cross(this.a, this.r), z: V3 = up[2] < 0 ? mul(up, -1) : up;
    const at = (s: number): { p: V3; n: V3; inset: number; width: number } => { let lo = 1, hi = -1;
      for (let i = 0; i < v.length; i += 3) { const q: V3 = [v[i] - w[0], v[i + 1] - w[1], v[i + 2] - w[2]]; if (Math.abs(dot(q, this.a) - s) > 0.003 || dot(q, q) > 0.01) continue; const x = dot(q, this.r); lo = Math.min(lo, x); hi = Math.max(hi, x); }
      const x = hi - (hi - lo) * INSET, q = hit(body, add(add(add(w, mul(this.a, s)), mul(this.r, x)), mul(z, 0.08)), mul(z, -1), 0.2);
      return { p: q ? q.p : add(add(w, mul(this.a, s)), mul(z, 0.02)), n: q ? q.n : z, inset: hi - x, width: hi - lo }; };
    const cun = at(0.020 - 0.0114), guan = at(0.020), chi = at(0.020 + 0.0149); this.g = guan.p; this.where3 = [cun, guan, chi]; const l = unit(sub(chi.p, cun.p)); this.a = l;
    const n = unit(add(add(cun.n, guan.n), chi.n)); this.n0 = unit(sub(n, mul(l, dot(n, l)))); const r = cross(this.n0, l); this.r = dot(r, this.r) < 0 ? mul(r, -1) : r;
  }
  /** Cun, guan and chi on the skin, and how far each is from the thumb side: for the picture and the tests. */
  where3: { p: V3; n: V3; inset: number; width: number }[] = [];
  begin(): void {
    this.where(); this.beat = beatOf(this.exam?.finding.zh ?? ""); const H = this.scenes.at(-1)!, m = H.meshes.find((x) => x.name === "feel")!, c = H.meshes.find((x) => x.name === "feel-sleeve")!;
    this.hand = this.s.prop(this.s.meshGeo(m), { skin: `hands/${H.meta.skin.hand}` }); this.cuff = this.s.prop(this.s.meshGeo(c), { tile: "cotton", tint: [0.86, 0.88, 0.9], sheen: 0.2 }); for (const x of H.meshes) x.hidden = true; this.sleeve = c; this.arm = new Arm(this.s);
    this.s.r.shadow = { at: this.g, from: [-0.3, -0.35, 1], size: 0.34 };
  }
  hint() { return T("Drag your fingers over the wrist until all three beat. Then press lighter and deeper.", "拖动手指，直到三指都感到搏动，再轻重取之。"); }
  private spot(k: number): V3 { return add(add(this.g, mul(this.a, (this.along - k) / 1000)), mul(this.r, this.across / 1000)); }
  tick(dt: number, t: number): void {
    this.now = t; const on = this.near; this.s.r.shadow.size = this.s.walker.on ? 0.8 : 0.34; this.hand.hidden = this.cuff.hidden = !on; this.who.tick(this.s, this.meta("eyes"), dt, t, this.g); if (!on) { this.arm.join(null, null, -1); this.s.r.press.depth = 0; this.trace.forEach((q) => { q.push(0); if (q.length > 240) q.shift(); }); if (t % 0.1 < 0.034) this.draw(); return; }
    const b = [0, 1, 2].map((i) => felt(this.beat, i as 0, this.press, this.across, this.along, t));
    b.forEach((x, i) => { const q = this.trace[i]; q.push(x); if (q.length > 240) q.shift(); });
    const c = this.spot(0), z = this.n0, q = hit(this.mesh("body"), mad(c, z, 0.06), mul(z, -1), 0.15); if (q) { this.at0 = q.p; }
    const deep = this.press * 0.0048 - 0.0004, throb = (b[0] + b[1] + b[2]) * 0.00022, m = hold(this.at0, z, mul(this.r, -1), true, -deep + throb); this.hand.model = m; this.cuff.model = m; this.arm.join(this.sleeve, this.cuff, -1);
    const p = this.s.r.press; p.at = this.at0; p.radius = 0.010; p.line = mul(this.a, 0.0155); p.dir = mul(z, -1); p.depth = Math.max(0, deep - throb);
    if (!this.said && b[0] + b[1] + b[2] > 0.45) { this.said = true; this.d.say(T("You have it: three beats under three fingers.", "寸关尺三部均已触及。"), "good"); }
    if (!this.said || t % 0.1 < 0.034) this.draw();
  }
  private grab = false;
  down(p: Touch): boolean { const q = hit(this.mesh("body"), p.from, p.dir, 2); this.grab = !!q && this.near && Math.hypot(...sub(q.p, this.g)) < 0.09; if (this.grab) this.move(p); return this.grab; }
  move(p: Touch): void { if (!p.down || !this.grab) return; const q = hit(this.mesh("body"), p.from, p.dir, 2); if (!q) return; const d = sub(q.p, this.g); this.along = clamp(dot(d, this.a) * 1000, -30, 34); this.across = clamp(dot(d, this.r) * 1000, -24, 12); }
  wheel(d: number): boolean { if (!this.near) return false; this.set(clamp(this.press - d * 0.04)); return true; }
  private bar: ReturnType<typeof slider> | null = null;
  set(v: number): void { this.press = v; this.bar?.set(v); }
  tap(): void { const n = this.now; if (this.taps.length && n - this.taps.at(-1)! > 3) this.taps = []; this.taps.push(n); this.d.refresh(); }
  get counted(): number | null { const n = this.taps.length; return n < 6 ? null : Math.round((60 * (n - 1)) / (this.taps[n - 1] - this.taps[0])); }
  private draw(): void {
    const f = this.fig; if (!f || typeof f.g.clearRect !== "function") return; const { g } = f, W = 300, H = 132; g.clearRect(0, 0, W, H); const css = getComputedStyle(f.el), ink = css.color || "#fff";
    this.trace.forEach((q, i) => { const y0 = 38 + i * 42; g.fillStyle = ink; g.globalAlpha = 0.75; g.font = "13px system-ui"; g.fillText(this.d.t(PLACES[i].name), 0, y0 - 6); g.globalAlpha = 0.25; g.fillRect(40, y0, W - 40, 1); g.globalAlpha = 1; g.strokeStyle = "#e0604a"; g.lineWidth = 2; g.beginPath(); q.forEach((v, k) => { const x = 40 + ((W - 40) * k) / 239, y = y0 - v * 34; if (k) g.lineTo(x, y); else g.moveTo(x, y); }); g.stroke(); });
  }
  panel(): Node[] {
    const { t } = this.d, x = this.exam, zh = x?.finding.zh ?? "", done = WORDS.every((w) => this.picked.has(w.id)) && this.counted !== null;
    if (done && x) this.d.found(x);
    this.fig ??= drawing(300, 132, t(T("What each finger feels", "三指所感")));
    this.bar = slider("press", t(T("Pressure", "指力")), 0, 1, 0.01, this.press, (v) => t(v < 0.34 ? T("light", "浮取") : v < 0.67 ? T("middle", "中取") : T("deep", "沉取")), (v) => { this.press = v; });
    const words = WORDS.map((w) => h("div", { class: "ask" }, h("h3", { text: t(w.q) }), choice(w.o.map((o) => ({ v: o.id, t: t(o.t) })), this.picked.get(w.id) ?? null, (v) => { this.picked.set(w.id, v); const o = w.o.find((q) => q.id === v)!; this.d.say(o.in(zh) ? T("That agrees with the record.", "与记录相符。") : T("Feel again: the record says otherwise.", "再体会一次：与记录不符。"), o.in(zh) ? "good" : "warn"); this.d.refresh(); }, t(w.q))));
    return [h("h2", { text: t(T("Pulse", "切脉")) }), this.fig.el, this.bar.el, h("div", { class: "row" }, h("button", { type: "button", class: "big", text: t(T("Tap on every beat", "随脉搏点按")), onclick: () => this.tap() }), h("output", { text: this.counted === null ? t(T(`${this.taps.length} taps`, `${this.taps.length}次`)) : t(T(`${this.counted} a minute`, `每分钟${this.counted}次`)) })), ...words, done && x ? h("section", { class: "found" }, h("h3", { text: t(x.how) }), h("p", { text: t(x.finding) })) : h("p", { class: "quiet", text: t(T("Count it and describe it, then the record opens.", "数脉并描述后，可查看记录。")) })];
  }
}
