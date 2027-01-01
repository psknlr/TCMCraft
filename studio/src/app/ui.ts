/** Small helpers for the page's own controls. */
import type { Two } from "../data/types.ts";
export type Lang = "en" | "zh";
export const T = (en: string, zh: string): Two => ({ en, zh });
type Kid = Node | string | null | undefined | false;
export function h<K extends keyof HTMLElementTagNameMap>(tag: K, a: Record<string, unknown> = {}, ...kids: (Kid | Kid[])[]): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(a)) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v as EventListener);
    else if (k === "text") e.textContent = String(v);
    else e.setAttribute(k, v === true ? "" : String(v));
  }
  for (const k of kids.flat()) if (k) e.append(k);
  return e;
}
export interface Slider { el: HTMLElement; input: HTMLInputElement; out: HTMLElement; set(v: number): void }
export function slider(id: string, label: string, min: number, max: number, step: number, v: number, show: (v: number) => string, on: (v: number) => void): Slider {
  const out = h("output", { for: id, text: show(v) }), input = h("input", { id, type: "range", min, max, step, value: v, oninput: () => { out.textContent = show(Number(input.value)); on(Number(input.value)); } });
  return { el: h("div", { class: "slide" }, h("label", { for: id, text: label }), out, input), input, out, set: (x) => { input.value = String(x); out.textContent = show(x); } };
}
/** One choice of several, as a row of buttons. */
export function choice<V extends string>(items: { v: V; t: string }[], now: V | null, on: (v: V) => void, name: string): HTMLElement {
  const b = items.map((i) => h("button", { type: "button", "aria-pressed": i.v === now ? "true" : "false", text: i.t, onclick: () => { b.forEach((x) => x.setAttribute("aria-pressed", String(x === b[items.indexOf(i)]))); on(i.v); } }));
  return h("div", { class: "seg", role: "group", "aria-label": name }, b);
}
