/** Rolling and kneading the muscles beside the spine: where the hand is, how hard, how long. */
import type { Two } from "../data/types.ts";
const T = (en: string, zh: string): Two => ({ en, zh });
export class Tuina {
  /** Minutes worked at each of eight places: left and right, L2 to S1. */
  readonly done = new Float32Array(8); minutes = 0; asked = false; finished = false; tender = 0;
  private readonly step: (id: string) => void;
  constructor(step: (id: string) => void) { this.step = step; }
  get even(): number { return Math.min(...this.done) / Math.max(0.01, this.minutes / 8); }
  /** side: -1 right, 1 left; mm from the midline; along: 0 at L2 .. 1 at S1; press 0..1; the hand has to be moving. */
  work(side: number, mm: number, along: number, press: number, moving: boolean, min: number): { say: Two; tone?: "good" | "warn" | "bad"; ok: boolean } {
    if (Math.abs(mm) < 12) return { ok: false, tone: "bad", say: T("You are on the bone. Stay on the muscle beside the spine.", "压在棘突上了，请回到椎旁肌。") };
    if (Math.abs(mm) > 78 || along < -0.35 || along > 1.25) return { ok: false, say: T("Come back to the muscles beside the lower spine.", "请回到腰部椎旁肌。") };
    if (press > 0.82) { this.tender++; return { ok: false, tone: "warn", say: T("“That's too hard.” Ease off.", "“太重了。”请减轻力度。") }; }
    if (press < 0.28) return { ok: false, say: T("Too light: it only strokes the skin.", "力度太轻，只在皮肤表面。") };
    if (!moving) return { ok: false, say: T("Keep rolling, about two a second.", "持续滚动，约每秒两次。") };
    const i = (side < 0 ? 4 : 0) + Math.min(3, Math.max(0, Math.floor(along * 4)));
    this.done[i] += min; this.minutes += min;
    if (this.minutes >= 15 && !this.finished) {
      if (this.even < 0.35) return { ok: true, say: T("Work the parts you have missed as well.", "还有部位没有做到，请补上。") };
      if (!this.asked) return { ok: true, tone: "warn", say: T("Ask him how the pressure feels.", "请询问他力度是否合适。") };
      this.finished = true; this.step("tuina");
      return { ok: true, tone: "good", say: T("Fifteen minutes. The muscles are softer and warmer.", "15分钟到，椎旁肌较前松软、温热。") };
    }
    return { ok: true, say: T(`${this.minutes.toFixed(0)} of 15 minutes.`, `已做${this.minutes.toFixed(0)}分钟，共15分钟。`) };
  }
  ask(): { say: Two; tone: "good"; ok: boolean } { this.asked = true; return { ok: true, tone: "good", say: T("“Just right.”", "“力度正好。”") }; }
}
