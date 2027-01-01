/** Filling a prescription version: each drawer once, each weight on the balance, everything checked before it is mixed.
 * The clinic supplies concentrated granules; the balance reads them as the crude herb they stand for, as the prescription does. */
import type { Herb, Two } from "../data/types.ts";
const T = (en: string, zh: string): Two => ({ en, zh });
export interface Pan { herb: Herb | null; name: string | null; grams: number }
export class Dispensing {
  readonly list: Herb[]; readonly put = new Map<string, number>(); pan: Pan = { herb: null, name: null, grams: 0 }; days: number; checked = false; released = false; slips = 0;
  private readonly step: (id: string) => void;
  constructor(list: Herb[], days: number, step: (id: string) => void) { this.list = list; this.days = days; this.step = step; }
  get left(): Herb[] { return this.list.filter((h) => !this.put.has(h[0])); }
  open(name: string): { ok: boolean; say: Two; tone?: "good" | "warn" | "bad" } {
    const h = this.list.find((x) => x[0] === name);
    if (this.pan.grams > 0 && this.pan.name !== name) return { ok: false, tone: "warn", say: T("Finish what is on the balance first.", "先处理完秤上的这味药。") };
    this.pan = { herb: h ?? null, name, grams: this.pan.name === name ? this.pan.grams : 0 };
    if (!h) { this.slips++; return { ok: false, tone: "bad", say: T(`${name} is not on this prescription. Read the label against the sheet.`, `处方上没有${name}，请核对标签与处方。`) }; }
    if (this.put.has(name)) return { ok: false, say: T(`${name} is weighed already.`, `${name}已称过。`) };
    return { ok: true, say: T(`${name}, ${h[1]}: weigh ${h[2]} g.`, `${name}：称${h[2]}克。`) };
  }
  pour(g: number): number { if (this.pan.herb && !this.put.has(this.pan.herb[0])) this.pan.grams = Math.max(0, this.pan.grams + g); return this.pan.grams; }
  /** Within five in a hundred, as a dispensary allows. */
  accept(): { ok: boolean; say: Two; tone?: "good" | "warn" | "bad" } {
    const h = this.pan.herb; if (!h) return { ok: false, say: T("Open a drawer first.", "先打开一个药斗。") };
    const e = this.pan.grams / h[2] - 1;
    if (Math.abs(e) > 0.05) return { ok: false, tone: "warn", say: e < 0 ? T(`${this.pan.grams.toFixed(1)} g: short of ${h[2]} g.`, `${this.pan.grams.toFixed(1)}克：不足${h[2]}克。`) : T(`${this.pan.grams.toFixed(1)} g: over ${h[2]} g. Take some back.`, `${this.pan.grams.toFixed(1)}克：超过${h[2]}克，请取回一些。`) };
    this.put.set(h[0], this.pan.grams); this.pan = { herb: null, name: null, grams: 0 };
    return { ok: true, tone: "good", say: T(`${h[0]} ${h[2]} g done. ${this.left.length} left.`, `${h[0]}${h[2]}克完成，还剩${this.left.length}味。`) };
  }
  /** A colleague weighs the rest; the learner still checks. */
  help(): void { for (const h of this.left) this.put.set(h[0], h[2]); this.pan = { herb: null, name: null, grams: 0 }; }
  check(): { ok: boolean; say: Two; tone?: "good" | "warn" } {
    if (this.left.length) return { ok: false, tone: "warn", say: T(`${this.left.length} herbs are still missing.`, `还缺${this.left.length}味药。`) };
    this.checked = true;
    const s = [...this.put.values()].reduce((a, b) => a + b, 0), w = this.list.reduce((a, h) => a + h[2], 0);
    return { ok: true, tone: "good", say: T(`All ${this.list.length} herbs, ${s.toFixed(1)} g a day against ${w} g prescribed.`, `共${this.list.length}味，每日${s.toFixed(1)}克，处方为${w}克。`) };
  }
  release(): { ok: boolean; say: Two; tone?: "good" | "warn" } {
    if (!this.checked) return { ok: false, tone: "warn", say: T("Check it against the prescription before it goes out.", "发药前请先核对处方。") };
    if (!this.released) { this.released = true; this.step("dispense"); }
    return { ok: true, tone: "good", say: T(`${this.days * 2} sachets packed and labelled.`, `已分装${this.days * 2}包并贴标签。`) };
  }
}
