/** The studio: a case, a visit, a place in the clinic, and what the learner has done there. */
import { Stage } from "./stage.ts";
import { choice, h, type Lang, T } from "./ui.ts";
import type { Desk, Work } from "./kit.ts";
import { Feet } from "./feet.ts";
import { HallWork } from "./hall.ts";
import { LookWork } from "./look.ts";
import { TongueWork } from "./tongue.ts";
import { PulseWork } from "./pulse.ts";
import { NeedleWork, TuinaWork } from "./back.ts";
import { DispenseWork } from "./dispense.ts";
import { CASES } from "../data/facts.ts";
import type { CaseFacts, Exam, Two } from "../data/types.ts";

export type Place = "hall" | "look" | "tongue" | "pulse" | "needle" | "tuina" | "dispense";
export const PLACES: { id: Place; t: Two; make: (d: Desk) => Work; when: (c: CaseFacts, review: boolean) => boolean }[] = [
  { id: "hall", t: T("Waiting hall", "候诊"), make: (d) => new HallWork(d), when: () => true },
  { id: "look", t: T("Patient", "望诊"), make: (d) => new LookWork(d), when: (_c, r) => !r },
  { id: "tongue", t: T("Tongue", "舌诊"), make: (d) => new TongueWork(d), when: () => true },
  { id: "pulse", t: T("Pulse", "切脉"), make: (d) => new PulseWork(d), when: () => true },
  { id: "needle", t: T("Needling", "针刺"), make: (d) => new NeedleWork(d), when: (c, r) => !!c.acts["acu-insert"] && !r },
  { id: "tuina", t: T("Tuina", "推拿"), make: (d) => new TuinaWork(d), when: (c, r) => !!c.acts.tuina && !r },
  { id: "dispense", t: T("Dispensary", "药房"), make: (d) => new DispenseWork(d), when: (_c, r) => !r },
];
export interface Options { assets: string; /** How the packed scenes are named where they are served: ".bin" on the page, ".bin.gz" beside the engine. */ zipped?: string; caseId?: string; review?: boolean; lang?: Lang; /** Inside ClinicalCraft: one case, no picker. */ inside?: boolean; onStep?: (interventionId: string) => void; onFound?: (findingId: string) => void; /** One of the case's own questions was put to the patient. */ onAsked?: (historyId: string) => void; /** Begin on foot (the default) or at the close-up view. */ foot?: boolean; onEnd?: () => void }
export interface Mounted { dispose(): void; resize(): void; pause(on: boolean): void; go(p: Place): Promise<void>; /** What to put back after a reload. */ state(): { caseId: string; review: boolean; lang: Lang }; /** For the tests. */ feet?: Feet; stage?: Stage }

export function mount(root: HTMLElement, o: Options): Mounted {
  let lang: Lang = o.lang ?? (navigator.language?.startsWith("zh") ? "zh" : "en"), facts = CASES.find((c) => c.id === (o.caseId ?? "tcm-sg-lbp-01")) ?? CASES[0], review = !!o.review, place: Place = "look", work: Work | null = null, turn = 0, stage: Stage;
  const done = new Map<string, Two>(), t = (x: Two | undefined): string => (x ? x[lang] : "");
  const canvas = h("canvas", { class: "view", tabindex: "0" }), say = h("p", { class: "say", role: "status", "aria-live": "polite" }), load = h("div", { class: "load" }), panel = h("aside", { class: "panel" }), nav = h("nav", { class: "places" }), top = h("header", { class: "top" }), rec = h("details", { class: "rec" });
  root.classList.add("tcm-studio"); root.replaceChildren(h("div", { class: "scene" }, canvas, say, load, nav), h("div", { class: "side" }, top, panel, rec));
  try { stage = new Stage(canvas, o.assets, undefined, o.zipped); }
  catch { load.replaceChildren(h("p", { text: lang === "en" ? "This needs WebGL 2, which this browser does not offer." : "需要支持WebGL 2的浏览器。" })); return { dispose() {}, resize() {}, pause() {}, go: async () => {}, state: () => ({ caseId: facts.id, review, lang }) }; }
  const desk: Desk = {
    stage, get facts() { return facts; }, get review() { return review; }, lang: () => lang, t,
    say: (x, tone) => { say.textContent = t(x); say.dataset.tone = tone ?? ""; say.classList.add("on"); },
    step: (id) => { const a = facts.acts[id]; if (!done.has(id)) { done.set(id, a?.name ?? { en: id, zh: id }); record(); } if (a || id.startsWith("acu") || id === "tuina" || id === "dispense") o.onStep?.(id); },
    found: (x?: Exam) => { if (x && !done.has(x.id)) { done.set(x.id, x.how); record(); o.onFound?.(x.id); } },
    refresh: () => draw(), go: (p) => void go(p as Place),
  };
  const feet = new Feet(root.querySelector(".scene")!, desk); feet.on = o.foot ?? true; feet.onasked = (id) => o.onAsked?.(id);
  const record = (): void => { rec.replaceChildren(h("summary", { text: `${t(T("Done in this visit", "本次已完成"))} (${done.size})` }), h("ul", {}, [...done.values()].map((x) => h("li", { text: t(x) })))); };
  /** The panel again, with the focus left where it was. */
  function draw(): void {
    if (!work) return; const a = document.activeElement as HTMLElement | null, id = a && panel.contains(a) ? a.id || a.textContent : null, y = panel.scrollTop;
    panel.replaceChildren(...work.panel().filter((n) => !(n instanceof HTMLElement && n.tagName === "SPAN" && !n.childNodes.length)), h("p", { class: "small", text: t(facts.disclaimer) + t(T(" Not reviewed by a clinician; needle depths and pressures are teaching values. Bones and kidneys: HuBMAP Human Reference Atlas, CC BY 4.0, adapted. Bodies: MakeHuman, CC0. Heads: made from ICT-FaceKit (USC ICT) and Rocketbox (Microsoft), MIT licence; no real person is shown.", "本模拟未经临床医师审核；进针深度与手法力度为教学设定。骨骼与肾脏：HuBMAP人体参考图谱，CC BY 4.0，有改动；人体：MakeHuman，CC0；头部：以ICT-FaceKit（USC ICT）与Rocketbox（Microsoft）制作，MIT许可；人物均为虚构。")) })); panel.scrollTop = y;
    if (id) for (const e of panel.querySelectorAll<HTMLElement>("button,input")) if (e.id === id || e.textContent === id) { e.focus({ preventScroll: true }); break; }
  }
  function bar(): void {
    nav.setAttribute("aria-label", t(T("Places", "诊室"))); nav.replaceChildren(...PLACES.filter((p) => p.when(facts, review)).map((p) => h("button", { type: "button", "aria-current": p.id === place ? "page" : false, text: t(p.t), onclick: () => void go(p.id) })));
    const pick = h("select", { id: "case", "aria-label": t(T("Case", "病例")), onchange: (e: Event) => { facts = CASES.find((c) => c.id === (e.target as HTMLSelectElement).value)!; review = false; done.clear(); feet.again(true); void go("look"); } }, CASES.map((c) => h("option", { value: c.id, selected: c === facts, text: t(c.title) })));
    top.replaceChildren(h("div", { class: "name" }, h("h1", { text: "TCMCraft Studio" }), h("button", { type: "button", id: "lang", lang: lang === "en" ? "zh" : "en", text: lang === "en" ? "中文" : "English", onclick: () => { lang = lang === "en" ? "zh" : "en"; root.lang = lang; bar(); record(); draw(); feet.again(); say.classList.remove("on"); } }), o.onEnd ? h("button", { type: "button", id: "end", text: t(T("Back to the clinic", "返回诊所")), onclick: () => o.onEnd!() }) : null),
      o.inside ? "" : pick, o.inside ? "" : choice([{ v: "0", t: t(T("First visit", "初诊")) }, { v: "1", t: t(T("Review", "复诊")) }], review ? "1" : "0", (v) => { review = v === "1"; feet.again(true); void go(PLACES.find((p) => p.id === place)!.when(facts, review) ? place : "tongue"); }, t(T("Visit", "就诊"))));
  }
  async function go(p: Place): Promise<void> {
    place = p; const mine = ++turn; bar(); const w = PLACES.find((x) => x.id === p)!.make(desk); if (w instanceof HallWork) w.enter = (to) => void go(to as Place); const name = t(PLACES.find((x) => x.id === p)!.t); let mb = 0; const b0 = stage.bytes;
    const wait = h("p", { text: name }), bytes = h("small"); load.replaceChildren(wait, bytes); const slow = setTimeout(() => { if (mine === turn) load.classList.add("on"); }, 120); stage.onbytes = (n) => { mb = (n - b0) / 1048576; bytes.textContent = `${mb.toFixed(1)} MB`; };
    try {
      const scenes = await stage.load(w.names(), w.keep()); if (mine !== turn) return;
      w.scenes = scenes; for (const s of scenes) for (const m of s.meshes) if (m.kind !== "deep") m.hidden = false; work = w; stage.show(scenes, w.view(), w); w.begin(); feet.enter(w); if (facts.id.endsWith("04") && review) red(w); draw(); say.classList.remove("on"); desk.say(w.hint()); stage.start();
    } catch (e) { if (mine === turn) { load.classList.add("on"); clearTimeout(slow); load.replaceChildren(h("p", { text: t(T("This room did not load.", "场景未能载入。")) }), h("button", { type: "button", text: t(T("Try again", "重试")), onclick: () => void go(p) })); } console.error(e); return; }
    clearTimeout(slow); load.classList.remove("on");
  }
  function red(_: Work): void { /* the reaction case's skin is shown on its tongue and in words; its back is not needled again */ }
  stage.onframe = (_, dt) => feet.tick(dt);
  const ro = new ResizeObserver(() => stage.resize()); ro.observe(canvas); const vis = (): void => stage.pause(document.hidden); document.addEventListener("visibilitychange", vis);
  root.lang = lang; record(); const ready = go(review ? "tongue" : o.inside ? "look" : "hall"); void ready;
  return { dispose() { ro.disconnect(); document.removeEventListener("visibilitychange", vis); feet.dispose(); stage.dispose(); root.replaceChildren(); }, resize: () => stage.resize(), pause: (on) => stage.pause(on), go, feet, stage, state: () => ({ caseId: facts.id, review, lang }) };
}
