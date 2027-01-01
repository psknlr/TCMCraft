/** The patient at the desk as someone who notices you: the head and eyes follow whoever walks about, and do what is asked. */
import type { Stage } from "./stage.ts";
import { flicker } from "./stage.ts";
import { clamp, damp, mix, sub, type V3 } from "../core/math.ts";
import type { Deed } from "../hands/talk.ts";
export class Sitter {
  private gaze: V3 = [0, -1, 0]; private head: "look" | "left" | "right" | "ahead" = "look"; private until = 0; private shut = false; private deep = 0; private lid = 0; private yaw = 0;
  static readonly deeds: Deed[] = ["look", "left", "right", "ahead", "shut", "open", "breathe"];
  ask(d: Deed, now: number): boolean {
    if (d === "look" || d === "left" || d === "right" || d === "ahead") { this.head = d; this.until = d === "look" ? 0 : now + 14; } else if (d === "shut" || d === "open") this.shut = d === "shut"; else if (d === "breathe") this.deep = now + 9; else return false;
    return true;
  }
  /** `down`: the patient looks at the wrist being felt, not at you. */
  tick(s: Stage, eyes: { at: V3 }[], dt: number, t: number, down?: V3): void {
    const p = s.r.person, e: V3 = [0, eyes[0].at[1], eyes[0].at[2]]; if (this.until && t > this.until) { this.head = "look"; this.until = 0; }
    const away = (t % 11) > 9.2, you = sub(s.cam(s.view).eye, e), side = Math.atan2(you[0], -you[1]), behind = Math.abs(side) > 1.45; let to: V3 = down && (t % 7) < 4.5 ? sub(down, e) : away || behind ? [0.5, -0.8, -0.25] : you, turn = s.walker.on && !behind && !away ? clamp(side * 0.62, -0.62, 0.62) : 0;
    if (down) turn *= 0.5; if (this.head !== "look") { const a = this.head === "left" ? 0.62 : this.head === "right" ? -0.62 : 0; turn = a; to = [Math.sin(a * 1.15), -Math.cos(a * 1.15), -0.04]; }
    this.yaw = damp(this.yaw, s.still && !this.until ? 0 : turn, 2.6, dt); p.turn = this.yaw; this.gaze = mix(this.gaze, to, 1 - Math.exp(-dt * 7.5)); const [fx, fz] = s.still ? [0, 0] : flicker(t), g = this.gaze, k = Math.hypot(...g); p.gaze = [g[0] + fx * k, g[1], g[2] + fz * k];
    this.lid = damp(this.lid, this.shut ? 1 : 0, 9, dt); p.blink = Math.max(p.blink, this.lid > 0.98 ? 1 : this.lid < 0.02 ? 0 : this.lid);
    if (t < this.deep) { const q = (9 - (this.deep - t)) / 4.5; p.breath = 0.2 + 1.5 * (0.5 - 0.5 * Math.cos(q * 2 * Math.PI)); }
  }
}
