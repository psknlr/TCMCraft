/** The tongue station: which lamp, rinse, scrape, lift, and what the colour card says. */
import { h, T, choice } from "./ui.ts";
import { Work } from "./kit.ts";
import { FINDINGS, type TongueLook, type TongueState } from "../tongue/surface.ts";
import { deltaE, lab, LAMPS, type Lamp, reflectance, white, xyz } from "../tongue/spectra.ts";
import { hit } from "../hands/solid.ts";
import { quad, scraper } from "./shapes.ts";
import { frame, type V3 } from "../core/math.ts";
import type { Prop } from "../core/render.ts";
import type { Touch, View } from "./stage.ts";

export function lookOf(id: string, review: boolean): TongueLook { const k = id.includes("lbp") ? (review ? (id.endsWith("04") ? "lbp-heat" : "lbp-review") : "lbp") : id.includes("insomnia") ? (review ? "insomnia-review" : "insomnia") : review ? "gi-review" : "gi"; return FINDINGS[k]; }
/** What a camera would read off the bare edge of the tongue under a lamp, white-balanced on the card or not. */
export function reading(l: TongueLook, lamp: Lamp, card: boolean): [number, number, number] {
  const c = xyz(reflectance(l.blood + 0.07 * l.edge * 0.5), LAMPS[lamp]), w = xyz(null, LAMPS[lamp]); return lab(c, card ? w : [0.95047, 1, 1.08883]);
}
type Lit = "warm" | "standard" | "daylight";
export class TongueWork extends Work {
  lamp: Lit = "daylight"; tool: "look" | "scrape" = "look"; rinsed = false; private card!: Prop; private blade!: Prop; private line: [number, number, number, number] | null = null; private seen = new Set<string>();
  names(): string[] { return [`face-${this.d.facts.who}`]; }
  keep(): string[] { return ["tongue"]; }
  get state(): TongueState { return this.s.r.tongue!; }
  private get mouth(): V3 { return this.meta("mouth").tongue; }
  view(): View { const m = this.mouth; return { at: [m[0], m[1] - 0.004, m[2] + 0.004], yaw: 0.05, pitch: 0.16, dist: 0.30, fov: 17, near: 0.05, limits: { yaw: [-0.55, 0.55], pitch: [-0.15, 0.55], dist: [0.13, 0.42] } }; }
  begin(): void {
    const l = lookOf(this.d.facts.id, this.d.review), drink = this.d.facts.who === "tan" && !this.d.review;
    this.s.r.tongue = { ...l, stain: drink ? 0.75 : 0, under: false, scrape: [] }; this.rinsed = !drink;
    const m = this.mouth, g = this.s.geo(quad(0.039, 0.026));
    this.card = this.s.prop(g, { picture: null, rough: 0.7 }, frame([1, 0, 0], [0, 0.94, 0.34], [0, -0.34, 0.94], [m[0] + 0.043, m[1] - 0.012, m[2] - 0.026]), true);
    void this.s.lib.want("prints/card.webp", { srgb: true, aniso: 8 }).then((t) => { this.card.look.picture = t; });
    this.blade = this.s.prop(this.s.geo(scraper()), { tint: [0.62, 0.63, 0.64], rough: 0.22, metal: 1 }, undefined, true);
    this.s.r.vignette = 0.12; this.light(this.lamp);
    if (this.rinsed) this.note();
  }
  light(l: Lit): void { this.lamp = l; this.s.r.tongueLamp = l; this.s.r.wb = white(l, l === "warm" ? 0.62 : 1); this.s.r.exposure = l === "warm" ? 0.62 : 0.80; if (this.card) this.card.hidden = l !== "standard"; this.note(); }
  rinse(): void { this.rinsed = true; this.state.stain = 0; this.d.say(this.d.review ? T("Rinsed. The colour has not changed.", "漱口后，颜色不变。") : T("Rinsed: what was only coffee has gone.", "漱口后，咖啡染色已去。"), "good"); this.note(); this.d.refresh(); }
  lift(on: boolean): void { this.state.under = on; this.d.refresh(); }
  /** The finding is given when it is looked at properly: rinsed, in daylight or under the standard ring. */
  private note(): void {
    if (!this.rinsed || this.lamp === "warm") return; const f = this.d.facts;
    if (this.lamp === "standard" && f.retake && !this.d.review) this.d.step(f.retake.id);
    const x = this.d.review ? f.review.tongue : f.first.tongue; if (x && !this.seen.has(x.id)) { this.seen.add(x.id); this.d.found(x); }
  }
  hint() { return this.tool === "scrape" ? T("Draw the scraper from the root to the tip.", "从舌根向舌尖刮动。") : T("Change the lamp and watch the colour move.", "切换光源，观察颜色变化。"); }
  private on(p: Touch): { x: number; s: number; p: V3; n: V3 } | null {
    const m = this.mesh("tongue"), q = hit(m, p.from, p.dir, 1); if (!q || !m.uvs) return null; const i = m.faces![q.f]; const v = m.uvs[i * 2 + 1]; if (v > 1.5) return null;
    return { x: (m.uvs[i * 2] - 0.5) * 60, s: 76 - v * 100, p: q.p, n: q.n };
  }
  private place(p: Touch): ReturnType<TongueWork["on"]> { const q = this.tool === "scrape" && !this.state.under ? this.on(p) : null; this.blade.hidden = !q; if (q) this.blade.model = frame([1, 0, 0], [0, 0.55, 0.83], [0, -0.83, 0.55], [q.p[0], q.p[1] - 0.003, q.p[2] + 0.001]); return q; }
  down(p: Touch): boolean { const q = this.place(p); if (!q) return false; this.line = [q.x, q.s, q.s, 6.5]; this.state.scrape.push(this.line); return true; }
  move(p: Touch): void { const q = this.place(p); if (q && this.line && p.down) { this.line[1] = Math.min(this.line[1], q.s); this.line[2] = Math.max(this.line[2], q.s); } }
  up(): void { if (this.line && this.line[2] - this.line[1] > 6) { const l = this.state; this.d.say(this.rinsed ? (l.greasy > 0.5 ? T("The coating is sticky and comes away slowly. The body under it shows.", "苔腻，刮之不易脱，露出舌质。") : T("A thin coating comes away and leaves the pink body.", "薄苔可刮去，露出舌质。")) : T("Coffee-brown comes away with the coating. Rinse first.", "刮下的苔带咖啡色，应先漱口。")); } else if (this.line) this.state.scrape.pop(); this.line = null; }
  leave(): void { this.blade.hidden = true; }
  tick(_: number, t: number): void { this.s.r.person.blink = 0; this.s.r.person.speak = this.s.still ? 0 : 0.5 + 0.5 * Math.sin(t * 7.3) * Math.sin(t * 1.9); }
  panel(): Node[] {
    const { t } = this.d, l = lookOf(this.d.facts.id, this.d.review), L = (x: Lit): string => t(({ warm: T("Waiting-area lamp", "候诊区暖光"), standard: T("Standard ring", "标准环形光"), daylight: T("Daylight", "自然光") } as const)[x]);
    const day = reading(l, "daylight", true), row = (x: Lit): HTMLElement => { const v = reading(l, x, x !== "warm"), e = deltaE(v, day); return h("tr", { "aria-current": x === this.lamp ? "true" : false }, h("th", { scope: "row", text: L(x) }), ...v.map((n) => h("td", { text: n.toFixed(0) })), h("td", { text: x === "daylight" ? "–" : e.toFixed(1) })); };
    const text = this.lamp === "warm" && this.d.facts.photo ? this.d.facts.photo.text : null, x = this.d.review ? this.d.facts.review.tongue : this.d.facts.first.tongue, ready = this.rinsed && this.lamp !== "warm";
    return [
      h("h2", { text: t(T("Tongue", "舌诊")) }), h("h3", { text: t(T("Light", "光源")) }), choice((["warm", "standard", "daylight"] as Lit[]).map((v) => ({ v, t: L(v) })), this.lamp, (v) => { this.light(v); this.d.refresh(); }, t(T("Light", "光源"))),
      h("div", { class: "row" }, h("button", { type: "button", disabled: this.rinsed && this.d.facts.who === "tan" && !this.d.review, text: t(T("Rinse the mouth", "漱口")), onclick: () => this.rinse() }), h("button", { type: "button", "aria-pressed": String(this.tool === "scrape"), text: t(T("Scraper", "刮舌板")), onclick: () => { this.tool = this.tool === "scrape" ? "look" : "scrape"; this.blade.hidden = true; this.d.refresh(); } }), h("button", { type: "button", "aria-pressed": String(this.state.under), text: t(T("Lift the tongue", "翘舌看舌下")), onclick: () => this.lift(!this.state.under) })),
      h("table", { class: "nums" }, h("caption", { text: t(T("Colour of the tongue's side", "舌边颜色")) }), h("thead", {}, h("tr", {}, ["", "L*", "a*", "b*", t(T("Shift", "色差"))].map((s) => h("th", { scope: "col", text: s })))), h("tbody", {}, row("warm"), row("standard"), row("daylight"))),
      text ? h("section", { class: "found warn" }, h("h3", { text: t(T("What the kiosk photo said", "自助机照片的描述")) }), h("p", { text: t(text) })) : ready && x ? h("section", { class: "found" }, h("h3", { text: t(x.how) }), h("p", { text: t(x.finding) })) : h("p", { class: "quiet", text: t(T("Rinse first, then look in daylight or under the standard ring.", "先漱口，再在自然光或标准光源下观察。")) }),
    ];
  }
}
