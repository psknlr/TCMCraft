/** The radial pulse at cun, guan and chi, as three fingertips feel it at light, middle and deep pressure.
 * Depth and width of the artery at each place are the right wrist's means in 44 people measured by ultrasound (Kim and
 * others 2015, doi 10.1155/2015/381634). How each named pulse changes them is a model written for this simulation. */
import type { Two } from "../data/types.ts";
const T = (en: string, zh: string): Two => ({ en, zh });
export const PLACES = [
  { id: "cun", name: T("Cun", "寸"), depth: 3.6, wide: 2.47, along: 0.0114 },
  { id: "guan", name: T("Guan", "关"), depth: 2.74, wide: 2.37, along: 0 },
  { id: "chi", name: T("Chi", "尺"), depth: 3.36, wide: 2.46, along: -0.0149 },
] as const;
export interface Beat { rate: number; /** 0 floating .. 1 deep: the pressure at which it is clearest. */ level: number; /** Strength at cun, guan, chi. */ force: [number, number, number]; /** 0.5 a thread .. 1.2 broad. */ wide: number; kind: "plain" | "wiry" | "slippery" | "moderate" }
/** Read from the recorded finding's own words, so the hand never contradicts the page. */
export function beatOf(zh: string): Beat {
  const rate = Number(/(\d{2,3})\s*次/.exec(zh)?.[1] ?? 72), weak = /弱/.test(zh), thread = /细/.test(zh);
  const said = zh.replace(/无[^；。]*(弦|滑|数)[^；。]*/g, "");
  const f = weak && !/有力/.test(zh) ? 0.55 : 0.85, force: [number, number, number] = [f, f, f];
  if (/两尺脉弱|尺脉弱|尺弱/.test(zh)) { force[0] = 0.75; force[1] = 0.72; force[2] = 0.38; }
  if (/右关尤弱/.test(zh)) force[1] = 0.36;
  return { rate, level: /沉/.test(said) ? 0.82 : /浮/.test(said) ? 0.2 : 0.5, force, wide: thread ? 0.55 : 1, kind: /弦/.test(said) ? "wiry" : /滑/.test(said) ? "slippery" : /缓/.test(said) ? "moderate" : "plain" };
}
/** One beat, 0..1 through it: rise, tidal wave, notch, second wave. */
export function wave(t: number, kind: Beat["kind"]): number {
  const g = (m: number, s: number): number => Math.exp(-(((t - m) / s) ** 2));
  if (kind === "wiry") return Math.min(1, 0.92 * g(0.16, 0.075) + 0.80 * g(0.29, 0.13) + 0.24 * g(0.52, 0.10));
  if (kind === "slippery") return 1.0 * g(0.15, 0.065) + 0.16 * g(0.28, 0.06) + 0.50 * g(0.47, 0.085);
  if (kind === "moderate") return 0.95 * g(0.18, 0.085) + 0.42 * g(0.32, 0.10) + 0.26 * g(0.52, 0.10);
  return 1.0 * g(0.15, 0.07) + 0.46 * g(0.29, 0.09) + 0.28 * g(0.50, 0.09);
}
/** What one finger feels. `press` 0..1; `off` millimetres from the artery and along it from the place. */
export function felt(b: Beat, place: 0 | 1 | 2, press: number, across: number, along: number, t: number): number {
  const p = PLACES[place], best = 0.12 + 0.70 * b.level + (p.depth - 2.74) * 0.06, fit = Math.exp(-(((press - best) / (press > best ? 0.20 : 0.26)) ** 2));
  const near = Math.exp(-((across / (p.wide * 0.75 + 1.3)) ** 2)) * Math.exp(-((along / 9) ** 2));
  return b.force[place] * fit * near * wave(((t * b.rate) / 60) % 1, b.kind);
}
/** The words a learner can choose, and whether each is in the finding. */
export const WORDS: { id: string; q: Two; o: { id: string; t: Two; in: (zh: string) => boolean }[] }[] = [
  { id: "level", q: T("Where is it clearest?", "哪一层最清楚？"), o: [{ id: "light", t: T("Light: floating", "浮取：浮"), in: (z) => /浮/.test(z) }, { id: "middle", t: T("Middle", "中取：中"), in: (z) => !/浮|沉/.test(z) }, { id: "deep", t: T("Deep", "沉取：沉"), in: (z) => /沉/.test(z) }] },
  { id: "shape", q: T("What is its shape?", "脉形如何？"), o: [{ id: "thready", t: T("Thready", "细"), in: (z) => /细/.test(z) }, { id: "wiry", t: T("Wiry", "弦"), in: (z) => /弦/.test(z.replace(/无[^；。]*弦[^；。]*/g, "")) }, { id: "slippery", t: T("Slippery", "滑"), in: (z) => /滑/.test(z.replace(/无[^；。]*滑[^；。]*/g, "")) }, { id: "moderate", t: T("Moderate", "缓"), in: (z) => /缓/.test(z) }] },
  { id: "weak", q: T("Which place is weakest?", "哪一部最弱？"), o: [{ id: "cun", t: T("Cun", "寸"), in: () => false }, { id: "guan", t: T("Guan", "关"), in: (z) => /关尤弱/.test(z) }, { id: "chi", t: T("Chi", "尺"), in: (z) => /尺脉弱|尺弱/.test(z) }, { id: "even", t: T("All alike", "三部相同"), in: (z) => !/关尤弱|尺脉弱|尺弱/.test(z) }] },
];
export const rateOf = (beats: number, seconds: number): number => Math.round((beats * 60) / seconds);
