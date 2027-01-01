/** The patient across the desk. */
import { h, T } from "./ui.ts";
import { Work } from "./kit.ts";
import { clamp, type V3 } from "../core/math.ts";
import type { View } from "./stage.ts";
import { Sitter } from "./sitter.ts";
import type { Thing } from "./walk.ts";
import type { Deed } from "../hands/talk.ts";
/** What can be used in the consulting room, whichever examination is under way. */
export function consultThings(w: Work, here: "look" | "pulse"): Thing[] {
  const m = w.meta("marks") as Record<string, V3>, d = w.d, c = d.facts, lie = c.acts["acu-insert"] && !d.review ? "needle" : c.acts.tuina && !d.review ? "tuina" : "";
  return [
    ...(here === "look" ? [{ id: "wrist", at: m["wrist.R"], r: 0.16, name: T("Take the pulse", "诊脉"), use: () => d.go("pulse") }] : d.review ? [] : [{ id: "up", at: m.nose, r: 0.16, name: T("Look at the patient", "望诊"), use: () => d.go("look") }]),
    { id: "ring", at: [-0.50, -0.62, 1.05], r: 0.20, name: T("Look at the tongue under the ring light", "用环形灯看舌象"), use: () => d.go("tongue") },
    { id: "door", at: [0.95, -2.16, 1.2], r: 0.7, name: T("Back to the waiting hall", "回候诊大厅"), use: () => d.go("hall") },
    ...(lie ? [{ id: "chart", at: [-1.02, 2.33, 1.72] as V3, r: 0.4, name: T("Go to the treatment room", "去治疗室"), use: () => d.go(lie) }] : []),
  ];
}
/** What the patient does when asked, wherever in this room you are. */
export function consultAsked(w: Work, s: Sitter, x: Deed): boolean {
  const d = w.d, c = d.facts; if (s.ask(x, w.s.time)) return true; if (x === "tongue") { d.go("tongue"); return true; } if (x === "wrist") { d.go("pulse"); return true; } if (x === "sit") return true;
  if (x === "prone" && !d.review && (c.acts["acu-insert"] || c.acts.tuina)) { d.go(c.acts["acu-insert"] ? "needle" : "tuina"); return true; } return false;
}
export const consultDeeds = (w: Work): Deed[] => [...Sitter.deeds, "tongue", "wrist", ...(!w.d.review && (w.d.facts.acts["acu-insert"] || w.d.facts.acts.tuina) ? ["prone" as Deed] : [])];
export class LookWork extends Work {
  private readonly who = new Sitter();
  names(): string[] { return ["consult", "consult-back", `consult-${this.d.facts.who}`]; }
  view(): View { const n = this.meta("marks").nose as V3; return { at: [n[0] - 0.02, n[1] + 0.12, n[2] - 0.17], yaw: 0.10, pitch: 0.12, dist: 1.05, fov: 34, aperture: 0.014, sharp: [n[0], n[1] + 0.022, n[2] + 0.035], limits: { yaw: [-0.75, 0.9], pitch: [-0.08, 0.55], dist: [0.42, 1.7] } }; }
  begin(): void { this.d.found(this.d.facts.first.general); }
  hint() { return T("Drag to walk round, scroll or pinch to come closer.", "拖动可环视，滚轮或双指可拉近。"); }
  /** Coming closer, the view rises from the chest to the face. */
  private near(): void { const v = this.s.view, n = (this.meta("marks") as Record<string, V3>).nose, k = clamp((v.dist - 0.45) / 0.55); v.at = [n[0] - 0.02 * k, n[1] + 0.12, n[2] + 0.015 - 0.185 * k]; }
  foot() { return { at: [0.18, -1.36] as [number, number], face: (this.meta("marks") as Record<string, V3>).nose, seat: true }; }
  things(): Thing[] { return consultThings(this, "look"); }
  asked(x: Deed): boolean { return consultAsked(this, this.who, x); }
  deeds(): Deed[] { return consultDeeds(this); }
  tick(dt: number, t: number): void { if (!this.s.walker.on) this.near(); this.who.tick(this.s, this.meta("eyes"), dt, t); } // looks at you, and away now and then
  panel(): Node[] {
    const f = this.d.facts, p = f.patient, x = f.first.general, t = this.d.t;
    return [h("h2", { text: t(p.name) }), h("p", { class: "who", text: this.d.lang() === "en" ? `${p.age}, ${p.sex}, ${p.cm} cm, ${p.kg} kg` : `${p.age}岁，${p.sex === "male" ? "男" : "女"}，${p.cm}厘米，${p.kg}公斤` }), h("p", { text: t(p.complaint) }), x ? h("section", { class: "found" }, h("h3", { text: t(x.how) }), h("p", { text: t(x.finding) })) : ""  as never].filter(Boolean) as Node[];
  }
}
