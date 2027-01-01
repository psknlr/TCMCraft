/** What every station shares. */
import type { Stage, View, Station, Touch } from "./stage.ts";
import type { Scene } from "../core/scene.ts";
import type { V3 } from "../core/math.ts";
import type { CaseFacts, Exam, Two } from "../data/types.ts";
import type { Lang } from "./ui.ts";
import type { Dial, Thing } from "./walk.ts";
import type { Deed } from "../hands/talk.ts";
export interface Desk {
  stage: Stage; facts: CaseFacts; review: boolean; lang: () => Lang; t: (x: Two | undefined) => string;
  say(x: Two, tone?: "good" | "warn" | "bad"): void;
  /** Tell the case that something was done or found. */ step(id: string): void; found(x: Exam | undefined): void;
  /** Redraw the panel. */ refresh(): void; /** Go to another place, as the learner might. */ go(place: string): void;
}
export abstract class Work implements Station {
  readonly d: Desk; readonly s: Stage; scenes: Scene[] = [];
  constructor(d: Desk) { this.d = d; this.s = d.stage; }
  abstract names(): string[]; keep(): string[] { return []; }
  abstract view(): View; abstract begin(): void; abstract panel(): Node[];
  hint(): Two { return { en: "", zh: "" }; }
  /** On foot: where one stands when coming in, and what one faces. Null where there is no room to walk in. */
  foot(): { at: [number, number]; face: V3; /** One sits down here. */ seat?: boolean } | null { return null; }
  /** What can be used here by whoever stands close enough. */ things(): Thing[] { return []; }
  /** The fine controls of the act in hand. */ dials(): Dial[] { return []; }
  /** Done for as long as the key or the button is held. */ hold?(on: boolean): void;
  /** What the patient was asked to do; false when it cannot be done here. */ asked(_: Deed): boolean { return false; } /** Which of those can be asked here. */ deeds(): Deed[] { return []; }
  mesh(n: string) { for (const s of this.scenes) for (const m of s.meshes) if (m.name === n) return m; throw new Error("no mesh " + n); }
  meta(k: string): any { for (let i = this.scenes.length - 1; i >= 0; i--) if (this.scenes[i].meta[k] !== undefined) return this.scenes[i].meta[k]; }
  tick?(dt: number, t: number): void; down?(p: Touch): boolean; move?(p: Touch): void; up?(p: Touch): void; wheel?(d: number): boolean; leave?(): void; end?(): void;
}
/** A canvas for a small drawing, sharp on any screen. */
export function drawing(w: number, h: number, label: string): { el: HTMLCanvasElement; g: CanvasRenderingContext2D } {
  const c = document.createElement("canvas"), d = Math.min(2, globalThis.devicePixelRatio || 1); c.width = w * d; c.height = h * d; c.className = "fig"; c.setAttribute("role", "img"); c.setAttribute("aria-label", label); c.style.aspectRatio = `${w}/${h}`;
  const g = c.getContext("2d")!; g.scale(d, d); return { el: c, g };
}
