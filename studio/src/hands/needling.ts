/** Needling as it is done: hands, field, landmark, swab, tube, angle, depth, deqi, retention, count, pressure.
 * No drawing here, so a test can run a whole session. Lengths in millimetres unless a name says metres. */
import { dot, len, sub, unit, type V3 } from "../core/math.ts";
import type { Two } from "../data/types.ts";

export interface Spot { id: string; code: string; name: Two; side: "L" | "R" | ""; at: V3; n: V3; tol: number; depth: [number, number]; stop: number; stopWhy: Two; where: Two; long: number }
export interface Needle { id: number; spot: string | null; at: V3; dir: V3; depth: number; long: number; off: number; tilt: number; deqi: boolean; out: boolean; minute: number }
export interface Reply { ok: boolean; say: Two; tone?: "good" | "warn" | "bad" }
export type Stage = "ready" | "insert" | "retain" | "remove" | "press" | "note" | "done";
const T = (en: string, zh: string): Two => ({ en, zh });

/** Depth ranges. BL23 from a review of its anatomy (Gao, Li, Tian 2017, doi 10.13703/j.0255-2930.2017.08.012: 20-31 mm suits
 * an average build, 43 mm at most); the others were written for this simulation. None has been reviewed by a clinician. */
export function spots(points: Record<string, { at: V3; n: V3 }>, ashi: { at: V3; n: V3 }[]): Spot[] {
  const S = (side: "L" | "R" | ""): Two => side === "L" ? T("left", "左") : side === "R" ? T("right", "右") : T("", "");
  const o: Spot[] = [], put = (code: string, en: string, zh: string, side: "L" | "R" | "", q: { at: V3; n: V3 }, tol: number, depth: [number, number], stop: number, long: number, stopWhy: Two, where: Two): void => {
    o.push({ id: side ? `${code}.${side}` : code, code, name: T(`${code.startsWith("A") ? en : `${code} ${en}`}${side ? `, ${S(side).en}` : ""}`, `${S(side).zh}${zh}`), side, at: q.at, n: q.n, tol, depth, stop, stopWhy, where, long });
  };
  const kidney = T("Any deeper goes towards the kidney.", "再深就朝向肾脏了。"), belly = T("Any deeper leaves the back muscles.", "再深就穿出腰背肌了。");
  for (const s of ["L", "R"] as const) put("BL23", "Shenshu", "肾俞", s, points[`BL23.${s}`], 9, [20, 31], 43, 40, kidney, T("Level with the lower border of the L2 spine, 1.5 cun from the midline", "第2腰椎棘突下缘，后正中线旁开1.5寸"));
  for (const s of ["L", "R"] as const) put("BL25", "Dachangshu", "大肠俞", s, points[`BL25.${s}`], 9, [20, 35], 48, 50, belly, T("Level with the lower border of the L4 spine, 1.5 cun from the midline", "第4腰椎棘突下缘，后正中线旁开1.5寸"));
  for (const s of ["L", "R"] as const) put("BL40", "Weizhong", "委中", s, points[`BL40.${s}`], 8, [10, 25], 30, 40, T("Any deeper goes towards the popliteal artery and the tibial nerve.", "再深就朝向腘动脉和胫神经了。"), T("The middle of the crease behind the knee", "腘横纹中点"));
  put("GB30", "Huantiao", "环跳", "R", points["GB30.R"], 13, [40, 65], 75, 75, T("A shock down the leg would mean the sciatic nerve: draw back.", "若有触电感窜向下肢，提示触及坐骨神经：退针。"), T("A third of the way from the greater trochanter to the sacral hiatus", "股骨大转子最高点与骶管裂孔连线的外1/3与内2/3交点"));
  ashi.forEach((q, i) => put(`A${i + 1}`, `Ashi ${i + 1}`, `阿是穴${i + 1}`, "", q, 10, [15, 30], 42, 40, belly, T("A spot that is sore when you press", "按压时最痛处")));
  return o;
}

export class Session {
  stage: Stage = "ready"; readonly spots: Spot[]; needles: Needle[] = []; hands = false; pack = false; bin = false;
  readonly clean = new Map<string, number>(); minutes = 0; asked = 0; pressed = 0; bleed: string | null = null; readonly log: { minute: number; say: Two }[] = [];
  private readonly step: (id: string) => void; private readonly fired = new Set<string>();
  /** From the skin to the kidney along each needle, measured on this patient's own fitted atlas. */
  kidney: (at: V3, dir: V3) => number = () => 999;
  bone: (at: V3, dir: V3) => number = () => 999;
  constructor(s: Spot[], step: (id: string) => void) { this.spots = s; this.step = step; }
  private fire(id: string): void { if (!this.fired.has(id)) { this.fired.add(id); this.step(id); } }
  private note(say: Two): Two { this.log.push({ minute: Math.round(this.minutes), say }); return say; }
  get left(): Spot[] { return this.spots.filter((s) => !this.needles.some((n) => n.spot === s.id)); }
  get inside(): Needle[] { return this.needles.filter((n) => !n.out); }

  prepare(what: "hands" | "pack" | "bin"): Reply {
    if (what !== "hands" && !this.hands) return { ok: false, tone: "warn", say: T("Clean your hands first.", "先做手卫生。") };
    this[what] = true;
    if (this.hands && this.pack && this.bin && this.stage === "ready") { this.stage = "insert"; this.fire("acu-prep"); return { ok: true, tone: "good", say: T("Ready: clean hands, sterile needles open, sharps bin within reach.", "准备就绪：手卫生已做，无菌针已开，锐器盒在手边。") }; }
    return { ok: true, say: what === "hands" ? T("Hands clean.", "手卫生完成。") : what === "pack" ? T("Single-use needles opened: ten, still in their tubes.", "已打开一次性无菌针：10支，仍在套管中。") : T("The sharps bin is by your hand.", "锐器盒已放在手边。") };
  }
  near(at: V3, reach = 1): Spot | null { let b: Spot | null = null, d = 1e9; for (const s of this.spots) { const e = len(sub(at, s.at)) * 1000; if (e < d && e < s.tol * reach) { d = e; b = s; } } return b; }
  /** An alcohol swab, from the middle outwards; the skin has to dry. */
  swab(at: V3): Reply {
    if (this.stage === "ready") return { ok: false, tone: "warn", say: T("Clean your hands and open the needles first.", "先做手卫生并打开针具。") };
    this.clean.set(at.map((x) => x.toFixed(4)).join(), this.minutes);
    return { ok: true, say: T("Swabbed from the centre outwards. Let it dry.", "由内向外消毒，待干。") };
  }
  swabbed(at: V3): boolean { for (const k of this.clean.keys()) if (len(sub(at, k.split(",").map(Number) as V3)) < 0.022) return true; return false; }

  /** Tap a needle in at a place: it only goes in where the skin is clean. */
  insert(at: V3, dir: V3, n: V3, long: number): Reply & { needle?: Needle } {
    if (this.stage === "ready") return { ok: false, tone: "warn", say: T("Prepare first: hands, sterile needles, sharps bin.", "先准备：手卫生、无菌针、锐器盒。") };
    if (this.stage !== "insert") return { ok: false, say: T("The needles are in already.", "针已进完。") };
    if (!this.swabbed(at)) return { ok: false, tone: "warn", say: T("Swab this place first.", "先消毒此处皮肤。") };
    const s = this.near(at, 1.6), off = s ? len(sub(at, s.at)) * 1000 : 99, tilt = (Math.acos(Math.min(1, -dot(unit(dir), unit(n)))) * 180) / Math.PI;
    if (!s) return { ok: false, tone: "warn", say: T("No planned point is here. Feel for the landmark again.", "此处不是计划的穴位，请重新循按骨性标志。") };
    if (this.needles.some((q) => q.spot === s.id)) return { ok: false, say: T("This point already has its needle.", "此穴已进针。") };
    if (off > s.tol) return { ok: false, tone: "warn", say: T(`Close, but ${Math.round(off)} mm from ${s.name.en}. Measure again from the landmark.`, `接近，但距${s.name.zh}还有${Math.round(off)}毫米，请从骨性标志重新量取。`) };
    if (tilt > 30) return { ok: false, tone: "warn", say: T("Too slanted for this point. Bring the needle upright to the skin.", "角度过斜，请使针身与皮肤接近垂直。") };
    const needle: Needle = { id: this.needles.length + 1, spot: s.id, at, dir: unit(dir), depth: 3, long, off, tilt, deqi: false, out: false, minute: this.minutes };
    this.needles.push(needle);
    return { ok: true, tone: "good", needle, say: this.note(T(`${s.name.en}: needle ${needle.id} through the skin, ${Math.round(off)} mm from the point.`, `${s.name.zh}：第${needle.id}针破皮进入，距穴位${Math.round(off)}毫米。`)) };
  }
  limit(q: Needle): { at: number; why: Two; bone: boolean } {
    const s = this.spots.find((x) => x.id === q.spot)!, k = this.kidney(q.at, q.dir) - 8, b = this.bone(q.at, q.dir);
    if (b < s.stop && b < k) return { at: b, why: T("The tip meets bone. Draw back a little.", "针尖触及骨面，稍退针。"), bone: true };
    return k < s.stop ? { at: k, why: s.stopWhy, bone: false } : { at: s.stop, why: s.stopWhy, bone: false };
  }
  /** Lift and thrust. The answer is what he feels. */
  push(q: Needle, depth: number): Reply {
    const s = this.spots.find((x) => x.id === q.spot)!, l = this.limit(q), d = Math.max(3, Math.min(depth, q.long - 5));
    if (d >= l.at) { q.depth = l.at - 1; return { ok: false, tone: l.bone ? "warn" : "bad", say: l.why }; }
    q.depth = d;
    if (d < s.depth[0]) return { ok: true, say: T(`${Math.round(d)} mm: still shallow here.`, `${Math.round(d)}毫米：此穴尚浅。`) };
    if (d > s.depth[1]) return { ok: true, tone: "warn", say: T(`${Math.round(d)} mm: deeper than this point needs.`, `${Math.round(d)}毫米：超过此穴所需深度。`) };
    return { ok: true, say: q.deqi ? T("Deqi is there: leave it.", "已得气，勿再深刺。") : T(`${Math.round(d)} mm: the right depth. Now twirl for deqi.`, `${Math.round(d)}毫米：深度合适，可行针候气。`) };
  }
  /** Even technique: small turns both ways until he feels it. */
  twirl(q: Needle, turns: number): Reply {
    const s = this.spots.find((x) => x.id === q.spot)!;
    if (q.deqi) return { ok: true, say: T("He already feels it.", "已经得气。") };
    if (q.depth < s.depth[0] - 1 || q.depth > s.depth[1] + 1) return { ok: false, say: T("Nothing yet. The tip is not at the right depth.", "尚无针感，针尖深度不合适。") };
    if (turns < 1.5) return { ok: false, say: T("Keep turning, gently and evenly.", "继续均匀捻转。") };
    q.deqi = true;
    if (!this.left.length && this.inside.every((x) => x.deqi)) { this.stage = "retain"; this.minutes = 0; this.fire("acu-insert"); return { ok: true, tone: "good", say: this.note(T("Deqi at the last point. Ten needles are in: keep them 20 minutes.", "最后一穴得气。10针已进：留针20分钟。")) }; }
    return { ok: true, tone: "good", say: this.note(T(`“Aching and full there.” Deqi at ${s.name.en}, ${Math.round(q.depth)} mm.`, `“酸、胀。”${s.name.zh}得气，深${Math.round(q.depth)}毫米。`)) };
  }
  /** Take a badly placed needle out again and throw it away: a new one is used. */
  abandon(q: Needle): Reply { this.needles = this.needles.filter((x) => x !== q); return { ok: true, say: this.note(T("Withdrawn and dropped in the sharps bin. Use a new needle.", "已退出并弃入锐器盒，换新针。")) }; }
  pass(min: number): void { this.minutes += min; }
  ask(): Reply {
    if (this.stage !== "retain") return { ok: false, say: T("He says he is comfortable.", "他说很舒服。") };
    this.asked++;
    return { ok: true, tone: "good", say: this.note(T("Colour good, no sweat. “No giddiness, just warm.”", "面色如常，无汗。“不头晕，就是有点热。”")) };
  }
  begin(): Reply {
    if (this.stage !== "retain") return { ok: false, say: T("The needles are not all in yet.", "针还没有进完。") };
    if (!this.asked) return { ok: false, tone: "warn", say: T("Look at his colour and ask how he feels before you go on.", "先观察面色并询问感受。") };
    if (this.minutes < 20) return { ok: false, tone: "warn", say: T(`${Math.floor(this.minutes)} of 20 minutes. Let them stay.`, `已留针${Math.floor(this.minutes)}分钟，应留20分钟。`) };
    this.stage = "remove";
    return { ok: true, say: T("Twenty minutes. Take them out one by one, and count.", "20分钟到，逐一出针并清点。") };
  }
  withdraw(q: Needle): Reply {
    if (this.stage !== "remove" && !(this.stage === "press")) return this.begin().ok ? this.withdraw(q) : { ok: false, tone: "warn", say: T("Not yet: let the needles stay their time.", "留针时间未到。") };
    if (q.out) return { ok: false, say: T("That one is out.", "此针已出。") };
    q.out = true;
    const n = this.needles.filter((x) => x.out).length;
    if (q.spot === "BL40.R") { this.bleed = q.spot; this.pressed = 0; }
    this.finish();
    return { ok: true, tone: this.bleed === q.spot ? "warn" : undefined, say: this.note(this.bleed === q.spot ? T(`${n} out. A small bleed at the right BL40: press on it.`, `已出${n}针。右委中少量渗血：请按压。`) : T(`${n} out, into the sharps bin.`, `已出${n}针，弃入锐器盒。`)) };
  }
  /** Seconds of steady pressure on the bleeding point. */
  press(at: V3, seconds: number): Reply {
    const s = this.spots.find((x) => x.id === this.bleed);
    if (!s) return { ok: false, say: T("Nothing is bleeding.", "没有出血处。") };
    if (len(sub(at, s.at)) > 0.02) return { ok: false, tone: "warn", say: T("Press on the point that is bleeding.", "请按压出血的针孔。") };
    this.pressed += seconds;
    if (this.pressed < 60) return { ok: true, say: T(`${Math.round(this.pressed)} of 60 seconds.`, `已按压${Math.round(this.pressed)}秒，共60秒。`) };
    this.bleed = null; this.finish();
    return { ok: true, tone: "good", say: this.note(T("It has stopped.", "血已止。")) };
  }
  private finish(): void {
    if (this.needles.length === this.spots.length && this.needles.every((x) => x.out)) { if (this.bleed) this.stage = "press"; else { this.stage = "note"; this.fire("acu-remove"); } }
  }
  record(): Reply {
    if (this.stage !== "note") return { ok: false, say: T("Finish the session first.", "请先完成治疗。") };
    this.stage = "done"; this.fire("acu-document");
    return { ok: true, tone: "good", say: T(`Recorded: ${this.needles.length} in, ${this.needles.filter((x) => x.out).length} out, ${Math.round(this.minutes)} minutes.`, `已记录：进针${this.needles.length}支，出针${this.needles.filter((x) => x.out).length}支，留针${Math.round(this.minutes)}分钟。`) };
  }
  /** How well it was done, for the learner. */
  score(): { off: number; tilt: number; worst: number } { const n = this.needles; return { off: n.reduce((a, x) => a + x.off, 0) / (n.length || 1), tilt: n.reduce((a, x) => a + x.tilt, 0) / (n.length || 1), worst: Math.max(0, ...n.map((x) => x.off)) }; }
}
