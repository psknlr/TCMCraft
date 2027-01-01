/** The waiting hall, where a visit begins: who is next, what the kiosk took down, and the doors to the rooms. */
import { h, T } from "./ui.ts";
import { Work } from "./kit.ts";
import type { V3 } from "../core/math.ts";
import type { Touch, View } from "./stage.ts";
import type { Thing } from "./walk.ts";
interface Spot { at: V3; w: number; h: number; go?: string }
export class HallWork extends Work {
  private read = false; private over = -1;
  /** Set by the studio: how a door is gone through. */ enter: (place: string) => void = () => {};
  names(): string[] { return ["lobby"]; }
  view(): View { return { at: [-0.55, 1.15, 1.16], yaw: 0.80, pitch: 0.055, dist: 5.2, fov: 50, near: 0.1, limits: { yaw: [0.10, 1.02], pitch: [-0.02, 0.22], dist: [2.6, 5.6] } }; }
  foot() { return { at: [1.1, -2.6] as [number, number], face: [-0.2, 3.3, 1.35] as V3 }; }
  things(): Thing[] {
    const k = this.meta("kiosk") as Spot, n: Record<string, [string, string]> = { look: ["Go into room 1: see the patient", "进诊室1：接诊"], pulse: ["Go into room 2: take the pulse", "进诊室2：诊脉"], needle: ["Go into the treatment room", "进治疗室"], dispense: ["Go to the herb counter", "去药房"] };
    return [...(this.meta("doors") as Spot[]).map((s) => ({ id: s.go!, at: s.at, r: s.w * 0.6, name: T(...n[s.go!]), use: () => this.through(s.go!), reach: 2.1 })), { id: "kiosk", at: k.at, r: 0.4, name: T("Read the kiosk", "查看自助机"), use: () => this.ask() }];
  }
  private through(to: string): void { const c = this.d.facts, ok = (to !== "needle" || !!c.acts["acu-insert"] || !!c.acts.tuina) && !(this.d.review && to !== "pulse"); if (ok) this.enter(to === "needle" && !c.acts["acu-insert"] ? "tuina" : to); else if (this.d.review && to === "look") this.enter("tongue"); else this.d.say(T("Nothing is planned in that room for this patient today.", "这位患者今天没有安排在该诊室。")); }
  begin(): void { /* nothing is done here until the kiosk or a door is pressed */ }
  hint() { return T("Press a door to go in, or the kiosk to read what it took down.", "点按房门进入诊室，或点按自助机查看记录。"); }
  /** Which door or screen a line of sight meets: each is an upright panel facing the hall. */
  private on(p: Touch): number {
    const spots = [...(this.meta("doors") as Spot[]), this.meta("kiosk") as Spot]; let best = -1, near = 1e9;
    spots.forEach((s, i) => { const t = (s.at[1] - p.from[1]) / p.dir[1]; if (t < 0.1 || t > near) return; const x = p.from[0] + p.dir[0] * t, z = p.from[2] + p.dir[2] * t; if (Math.abs(x - s.at[0]) < s.w / 2 && Math.abs(z - s.at[2]) < s.h / 2) { near = t; best = i; } });
    return best;
  }
  down(p: Touch): boolean {
    const i = this.on(p), doors = this.meta("doors") as Spot[]; if (i < 0) return false; if (this.s.walker.on) return false; // on foot it is a short press on something in reach
    if (i < doors.length) { const to = doors[i].go!, c = this.d.facts, ok = (to !== "needle" || !!c.acts["acu-insert"] || !!c.acts.tuina) && !(this.d.review && to !== "tongue" && to !== "pulse"); if (ok) this.enter(to === "needle" && !c.acts["acu-insert"] ? "tuina" : to); else this.d.say(T("Nothing is planned in that room for this patient today.", "这位患者今天没有安排在该诊室。")); }
    else this.ask();
    return true;
  }
  move(p: Touch): void { const i = this.on(p); if (i !== this.over) { this.over = i; if (this.s.canvas.style) this.s.canvas.style.cursor = i < 0 ? "" : "pointer"; } }
  leave(): void { this.over = -1; } end(): void { if (this.s.canvas.style) this.s.canvas.style.cursor = ""; }
  private ask(): void { this.read = true; this.d.refresh(); this.d.say(this.d.facts.photo ? T("The kiosk shows its tongue photo and a warning.", "自助机显示舌象照片和提示。") : T("There is nothing more from the kiosk for this patient.", "该患者没有其他自助机资料。")); }
  panel(): Node[] {
    const f = this.d.facts, p = f.patient, { t } = this.d, zh = this.d.lang() === "zh";
    return [
      h("h2", { text: t(T("Waiting hall", "候诊大厅")) }),
      h("p", { class: "who", text: t(T("Next patient", "下一位")) + (zh ? "：" : ": ") + t(p.name) + (zh ? `，${p.age}岁` : `, ${p.age}`) }), h("p", { text: t(p.complaint) }),
      h("div", { class: "row" }, h("button", { type: "button", text: t(T("Read the kiosk", "查看自助机")), "aria-pressed": String(this.read), onclick: () => this.ask() }), h("button", { type: "button", class: "main", text: t(T("Call the patient in", "请患者进诊室")), onclick: () => this.enter("look") })),
      this.read ? f.photo ? h("section", { class: "found warn" }, h("h3", { text: t(T("What the kiosk photo said", "自助机照片的描述")) }), h("p", { text: t(f.photo.text) })) : h("p", { class: "quiet", text: t(T("This patient's record holds nothing more from the kiosk.", "该患者的记录中没有其他自助机资料。")) }) : h("span"),
    ];
  }
}
