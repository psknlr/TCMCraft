/** The patient across the desk. */
import { h, T } from "./ui.ts";
import { Work } from "./kit.ts";
import { clamp, mix, type V3, sub } from "../core/math.ts";
import { flicker, type View } from "./stage.ts";
export class LookWork extends Work {
  private gaze: V3 = [0, -1, 0];
  names(): string[] { return ["consult", "consult-back", `consult-${this.d.facts.who}`]; }
  view(): View { const n = this.meta("marks").nose as V3; return { at: [n[0] - 0.02, n[1] + 0.12, n[2] - 0.17], yaw: 0.10, pitch: 0.12, dist: 1.05, fov: 34, aperture: 0.014, sharp: [n[0], n[1] + 0.022, n[2] + 0.035], limits: { yaw: [-0.75, 0.9], pitch: [-0.08, 0.55], dist: [0.42, 1.7] } }; }
  begin(): void { this.d.found(this.d.facts.first.general); }
  hint() { return T("Drag to walk round, scroll or pinch to come closer.", "拖动可环视，滚轮或双指可拉近。"); }
  /** Coming closer, the view rises from the chest to the face. */
  private near(): void { const v = this.s.view, n = (this.meta("marks") as Record<string, V3>).nose, k = clamp((v.dist - 0.45) / 0.55); v.at = [n[0] - 0.02 * k, n[1] + 0.12, n[2] + 0.015 - 0.185 * k]; }
  tick(_: number, t: number): void { // he looks at you, and away now and then
    this.near();
    const e = (this.meta("eyes") as { at: V3 }[])[0].at, away = (t % 11) > 9.2, to = away ? [0.5, -0.8, -0.25] as V3 : sub(this.s.cam(this.s.view).eye, e); this.gaze = mix(this.gaze, to, 0.12); const [fx, fz] = this.s.still ? [0, 0] : flicker(t), g = this.gaze, k = Math.hypot(...g); this.s.r.person.gaze = [g[0] + fx * k, g[1], g[2] + fz * k];
  }
  panel(): Node[] {
    const f = this.d.facts, p = f.patient, x = f.first.general, t = this.d.t;
    return [h("h2", { text: t(p.name) }), h("p", { class: "who", text: this.d.lang() === "en" ? `${p.age}, ${p.sex}, ${p.cm} cm, ${p.kg} kg` : `${p.age}岁，${p.sex === "male" ? "男" : "女"}，${p.cm}厘米，${p.kg}公斤` }), h("p", { text: t(p.complaint) }), x ? h("section", { class: "found" }, h("h3", { text: t(x.how) }), h("p", { text: t(x.finding) })) : ""  as never].filter(Boolean) as Node[];
  }
}
