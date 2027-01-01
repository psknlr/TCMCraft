/** The controls laid over the picture when one is on foot: what is in reach, the fine dials, a thumb pad, and talking. */
import { h, T } from "./ui.ts";
import type { Desk, Work } from "./kit.ts";
import type { Dial, Thing } from "./walk.ts";
import { clamp } from "../core/math.ts";
import { ask, DEEDS, type Deed, hear, open } from "../hands/talk.ts";
import type { Answer } from "../data/talk.ts";

const WALK = new Set(["KeyW", "KeyA", "KeyS", "KeyD", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "ShiftLeft", "ShiftRight"]);
export class Feet {
  readonly el: HTMLElement; on = true; private work: Work | null = null; private near: Thing | null = null; private readonly d: Desk; private readonly off: (() => void)[] = [];
  private readonly use: HTMLButtonElement; private readonly dot: HTMLElement; private readonly dials: HTMLElement; private readonly pad: HTMLElement; private readonly nub: HTMLElement; private readonly bar: HTMLElement; private readonly root: HTMLElement;
  private readonly chat: HTMLElement; private readonly log: HTMLElement; private readonly line: HTMLInputElement; private talking = false; private speech = 0; private readonly said: { you: string; it: string }[] = []; private sig = ""; private turning: { d: Dial; by: number } | null = null;
  /** Told when the learner asks one of the case's own questions. */ onasked: ((id: string) => void) | null = null; /** On foot or not was changed by hand. */ onwalk: (() => void) | null = null;
  constructor(root: HTMLElement, d: Desk) {
    this.d = d; this.root = root; const s = d.stage;
    this.use = h("button", { type: "button", class: "use", onclick: () => this.act() }); this.dot = h("i", { class: "dot", "aria-hidden": "true" }); this.dials = h("div", { class: "dials" }); this.nub = h("b"); this.pad = h("div", { class: "pad", "aria-hidden": "true" }, this.nub); this.bar = h("div", { class: "feet" });
    this.log = h("div", { class: "log", role: "log", "aria-live": "polite" }); this.line = h("input", { type: "text", maxlength: 200, autocomplete: "off" }); this.chat = h("form", { class: "chat", hidden: true, onsubmit: (e: Event) => { e.preventDefault(); this.speak(this.line.value); this.line.value = ""; } }, this.log, this.line);
    this.el = h("div", { class: "foot", hidden: true }, this.dot, this.use, this.dials, this.pad, this.chat); root.append(this.el, this.bar);
    const on = (t: EventTarget, n: string, f: (e: any) => void): void => { t.addEventListener(n, f); this.off.push(() => t.removeEventListener(n, f)); };
    const mine = (e: KeyboardEvent): boolean => { const t = e.target as Element | null; return !e.ctrlKey && !e.metaKey && !e.altKey && !(t && typeof t.closest === "function" && t.closest("input[type=text],select,textarea")); };
    on(document, "keydown", (e: KeyboardEvent) => {
      if (e.code === "Escape" && this.talking) { this.talk(false); return; }
      if (!s.walker.on || !mine(e)) return; const slides = (e.target as Element | null)?.closest?.("input[type=range]"); if (slides && e.code.startsWith("Arrow")) return;
      if (WALK.has(e.code)) { s.walker.keys.add(e.code); e.preventDefault(); if (s.walker.seat && s.walker.low) requestAnimationFrame(() => this.draw()); return; }
      const q = this.work?.dials().find((x) => x.keys.includes(e.code)); if (q) { this.turning = { d: q, by: q.keys[1] === e.code ? 1 : -1 }; e.preventDefault(); return; }
      if (e.code === "Space" && this.work?.hold && !(e.target as Element).closest?.("button")) { if (!e.repeat) this.work.hold(true); e.preventDefault(); return; }
      if (e.repeat) return;
      if (e.code === "KeyE") { this.act(); e.preventDefault(); } else if (e.code === "KeyT") { this.talk(true); e.preventDefault(); } else if (e.code === "KeyC") { s.walker.low = !s.walker.low; this.draw(); }
    });
    on(document, "keyup", (e: KeyboardEvent) => { s.walker.keys.delete(e.code); if (this.turning?.d.keys.includes(e.code)) this.turning = null; if (e.code === "Space") this.work?.hold?.(false); });
    on(globalThis as never, "blur", () => { s.walker.keys.clear(); this.turning = null; this.work?.hold?.(false); });
    on(document, "pointerlockchange", () => { s.held = document.pointerLockElement === s.canvas; root.classList.toggle("held", s.held); this.draw(); });
    let id = -1; const nudge = (e: PointerEvent): void => { const b = this.pad.getBoundingClientRect(), x = clamp(((e.clientX - b.left) / b.width) * 2 - 1, -1, 1), y = clamp(1 - ((e.clientY - b.top) / b.height) * 2, -1, 1); s.walker.pad = [x, y]; this.nub.style.transform = `translate(${x * 34}px,${-y * 34}px)`; };
    on(this.pad, "pointerdown", (e: PointerEvent) => { id = e.pointerId; this.pad.setPointerCapture?.(id); nudge(e); e.preventDefault(); }); on(this.pad, "pointermove", (e: PointerEvent) => { if (e.pointerId === id) nudge(e); });
    for (const n of ["pointerup", "pointercancel"]) on(this.pad, n, () => { id = -1; s.walker.pad = [0, 0]; this.nub.style.transform = ""; });
    s.ontap = (p) => { const w = this.work; if (!w) return; const t = s.walker.pick(w.things(), p.dir); if (t) t.use(); };
  }
  /** A new place: stand in it, when one walks and there is room to. */
  enter(w: Work): void {
    this.work = w; const f = this.on ? w.foot() : null, s = this.d.stage; this.near = null; this.sig = ""; this.turning = null;
    if (f) s.stand(f.at, f.face, f.seat); else { s.walker.on = false; if (s.held) document.exitPointerLock?.(); }
    this.el.hidden = !f; this.draw();
  }
  private act(): void { this.near?.use(); }
  private phase(): string[] { return this.d.review ? [this.d.facts.review.phase] : ["consult"]; }
  talk(on: boolean): void { this.talking = on; this.chat.hidden = !on; if (on) { if (this.d.stage.held) document.exitPointerLock?.(); this.write(); this.line.focus(); } else this.d.stage.canvas.focus?.({ preventScroll: true }); this.draw(); }
  /** Say something to the patient: a question of the case's, or something to do. */
  speak(words: string): void {
    const { t, facts } = this.d; if (!words.trim()) return; const r = hear(facts.id, this.phase(), words);
    if (r.kind === "answer") this.answer(r.item, words); else if (r.kind === "deed") this.ask(r.deed, words); else { this.said.push({ you: words, it: t(T("The patient looks unsure what you mean. Try other words, or choose a question below.", "患者没有听明白。请换个说法，或从下面选择问题。")) }); this.write(); }
  }
  private answer(x: Answer, words?: string): void { const { t } = this.d, a = t(x.a); this.said.push({ you: words ?? t(x.q), it: a }); this.speech = Math.min(9, 1 + a.length / (this.d.lang() === "zh" ? 5 : 15)); this.onasked?.(x.id); this.write(); }
  ask(deed: Deed, words?: string): void { const { t } = this.d, x = DEEDS.find((q) => q.deed === deed)!, ok = this.work?.asked(deed) ?? false; this.said.push({ you: words ?? t(x.name), it: ok ? t(x.say) : t(T("That cannot be done in this room.", "在这个房间做不到。")) }); if (ok) this.speech = Math.max(this.speech, 0.9); this.write(); }
  private write(): void {
    const { t, facts } = this.d, all = open(facts.id, this.phase()), here = DEEDS.filter((x) => this.can(x.deed));
    this.line.placeholder = t(T("Ask, or say what to do", "提问，或告诉患者怎么做")); this.line.setAttribute("aria-label", t(T("Say to the patient", "对患者说")));
    this.log.replaceChildren(...this.said.slice(-8).map((x) => h("p", {}, h("b", { text: x.you }), h("span", { text: x.it }))), h("div", { class: "asks" }, here.map((x) => h("button", { type: "button", text: t(x.name), onclick: () => this.ask(x.deed) }))), h("details", {}, h("summary", { text: t(T("Questions this case can answer", "本病例可回答的问题")) }), all.map((x) => h("button", { type: "button", text: t(x.q), onclick: () => this.answer(x) }))));
    const last = this.log.querySelectorAll("p"); last[last.length - 1]?.scrollIntoView?.({ block: "nearest" });
  }
  private can(d: Deed): boolean { return this.work ? this.work.deeds().includes(d) : false; }
  /** Every frame: the mouth while it speaks, what is in reach, and a dial whose key is down. */
  tick(dt: number): void {
    const s = this.d.stage, w = this.work, p = s.r.person; if (this.speech > 0) { this.speech -= dt; const q = s.time; p.speak = this.speech <= 0 || s.still ? 0 : Math.max(0, 0.34 + 0.30 * Math.sin(q * 15.3) + 0.24 * Math.sin(q * 24.7 + 1)) * Math.min(1, this.speech * 4); }
    if (!w || !s.walker.on) return;
    if (this.turning) { const { d, by } = this.turning; d.set(clamp(d.get() + by * (d.max - d.min) * 0.35 * dt, d.min, d.max)); }
    const n = s.walker.pick(w.things()); if (n?.id !== this.near?.id) { this.near = n; } else if (n) this.near = n;
    const show = n ? this.d.t(n.name) : ""; if (this.use.dataset.t !== show) { this.use.dataset.t = show; this.use.hidden = !n; this.use.replaceChildren(h("kbd", { text: "E" }), show); }
    const ds = w.dials(), sig = ds.map((x) => x.id).join() + this.d.lang(); if (sig !== this.sig) { this.sig = sig; this.dials.replaceChildren(...ds.map((x) => this.dial(x))); }
    for (const x of ds) { const o = this.dials.querySelector(`[data-d=${x.id}] output`), v = x.show(x.get()); if (o && o.textContent !== v) o.textContent = v; }
  }
  private dial(x: Dial): HTMLElement {
    const key = (c: string): string => c.replace(/^(Key|Digit)/, "").replace("BracketLeft", "[").replace("BracketRight", "]"), b = (by: number, t: string, k: string): HTMLElement => { const e = h("button", { type: "button", "aria-label": `${this.d.t(x.name)} ${t}`, title: key(k) }, t), stop = (): void => { if (this.turning) this.turning = null; }; e.addEventListener("pointerdown", (q) => { q.preventDefault(); const live = this.work?.dials().find((y) => y.id === x.id) ?? x; live.set(clamp(live.get() + by * live.step, live.min, live.max)); this.turning = { d: live, by }; }); for (const n of ["pointerup", "pointerleave", "pointercancel"]) e.addEventListener(n, stop); e.addEventListener("click", (q) => { if (q.detail === 0) { const live = this.work?.dials().find((y) => y.id === x.id) ?? x; live.set(clamp(live.get() + by * live.step, live.min, live.max)); } }); return e; };
    return h("div", { class: "dial", "data-d": x.id }, h("span", { text: this.d.t(x.name) }), b(-1, "−", x.keys[0]), h("output", { text: x.show(x.get()) }), b(1, "+", x.keys[1]), h("kbd", { text: `${key(x.keys[0])} ${key(x.keys[1])}` }));
  }
  draw(): void {
    const { t, stage: s } = this.d, w = this.work, can = !!w?.foot(), lock = can && this.on && typeof s.canvas.requestPointerLock === "function" && typeof matchMedia === "function" && matchMedia("(pointer: fine)").matches;
    this.bar.replaceChildren(...[
      can ? h("button", { type: "button", "aria-pressed": String(this.on), text: t(T("On foot", "行走")), onclick: () => { this.on = !this.on; this.onwalk?.(); if (this.work) this.enter(this.work); } }) : null,
      can && this.on ? h("button", { type: "button", "aria-pressed": String(s.walker.low), text: t(s.walker.seat ? T("Sit", "坐下") : T("Crouch", "蹲下")), onclick: () => { s.walker.low = !s.walker.low; this.draw(); } }) : null,
      lock ? h("button", { type: "button", "aria-pressed": String(s.held), text: s.held ? t(T("Esc frees the mouse", "Esc 释放鼠标")) : t(T("Look with the mouse", "鼠标环视")), onclick: () => { try { void Promise.resolve(s.canvas.requestPointerLock()).catch(() => this.d.say(T("This window does not let the mouse be held. Drag to look instead.", "此窗口不允许锁定鼠标，请拖动环视。"))); } catch { /* the drag still works */ } } }) : null,
      w?.deeds().length ? h("button", { type: "button", "aria-pressed": String(this.talking), text: t(T("Talk", "交谈")), onclick: () => this.talk(!this.talking) }) : null,
      can && this.on ? h("small", { text: t(T("W A S D walk · drag to look · E use · T talk · C sit or crouch · Shift hurry", "W A S D 行走 · 拖动环视 · E 使用 · T 交谈 · C 坐下或蹲下 · Shift 加快")) }) : null,
    ].filter((x): x is HTMLElement => !!x)); this.root.classList.toggle("walking", can && this.on);
  }
  /** The panel's language changed, or another case was taken up. */
  again(clear = false): void { if (clear) this.said.length = 0; this.sig = ""; this.use.dataset.t = "\u0000"; this.draw(); if (this.talking) this.write(); }
  dispose(): void { this.off.forEach((f) => f()); if (this.d.stage.held) document.exitPointerLock?.(); this.el.remove(); this.bar.remove(); }
}
export { ask };
