/** Where the three fingers rest on each patient's wrist, measured on the packed meshes: wrist.ts <assets>
 * How far guan lies in from the thumb side, and each fingertip's distance from the artery's line and from its place. */
import { makeContext } from "../offscreen/context.mjs";
import { disk } from "./disk.ts";
import { Stage } from "../src/app/stage.ts";
import { PLACES } from "../src/app/app.ts";
import { CASES } from "../src/data/facts.ts";
import { dot, sub, unit, type V3 } from "../src/core/math.ts";
const dir = process.argv[2], gl = makeContext(320, 200) as any, canvas = { width: 320, height: 200, getBoundingClientRect: () => ({ width: 320, height: 200, left: 0, top: 0 }), style: {} } as any;
(globalThis as any).document ??= { getElementById: () => null };
const apply = (m: Float32Array | number[], p: V3): V3 => [0, 1, 2].map((r) => m[r] * p[0] + m[4 + r] * p[1] + m[8 + r] * p[2] + m[12 + r]) as V3;
let bad = 0;
for (const who of ["tan", "lim", "ong"]) {
  const facts = CASES.find((c) => c.who === who)!, stage = new Stage(canvas, disk(dir), gl), desk = { stage, facts, review: false, lang: () => "en", t: (x: any) => x?.en ?? "", say() {}, step() {}, found() {}, refresh() {} } as any;
  const w = PLACES.find((p) => p.id === "pulse")!.make(desk) as any; w.scenes = await stage.load(w.names(), [...w.keep(), "feel"]); stage.show(w.scenes, w.view(), w); w.begin(); w.across = 0; w.along = 0; w.press = 0.1; w.tick(0.016, 1);
  const [cun, guan, chi] = w.where3, line = unit(sub(chi.p, cun.p)), H = w.scenes.at(-1).meshes.find((x: any) => x.name === "feel"), v = H.verts as Float32Array, tips: V3[] = [];
  // the middle of the lowest millimetre of flesh of each of the three fingers, in the hand's own frame and then in the room
  for (const x0 of [-0.0130, 0, 0.0150]) { const near: V3[] = []; for (let i = 0; i < v.length; i += 3) if (Math.abs(v[i] - x0) < 0.006 && Math.abs(v[i + 1]) < 0.012) near.push([v[i], v[i + 1], v[i + 2]]); const low = Math.min(...near.map((p) => p[2])), pad = near.filter((p) => p[2] < low + 0.001), mid = [0, 1, 2].map((k) => pad.reduce((q, p) => q + p[k], 0) / pad.length) as V3; tips.push(apply(w.hand.model, mid)); }
  const mm = (x: number): number => Math.round(x * 10000) / 10, rows = tips.map((t, i) => { const p = [cun, guan, chi][i].p as V3, d = sub(t, p); return { along: mm(dot(d, line)), across: mm(dot(d, w.r)), above: mm(dot(d, w.n0)) }; });
  console.log(who, "wrist", mm(guan.width), "mm wide; artery", mm(guan.inset), "mm in from the thumb side;", JSON.stringify(rows)); if (rows.some((r) => Math.abs(r.across) > 3 || Math.abs(r.along) > 5)) bad++;
}
console.log(bad ? "a finger is off the artery" : "all three fingers rest on the artery on every wrist"); process.exit(bad);
