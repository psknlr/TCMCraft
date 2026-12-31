/** The stations themselves, worked by a script instead of a hand, and photographed:
 * shot.ts <assets> <out.png> <place> [case=] [review=1] [w=] [h=] then steps: do=name:arg,arg ... */
import { makeContext } from "../offscreen/context.mjs";
import { disk } from "./disk.ts";
import { Stage } from "../src/app/stage.ts";
import { PLACES } from "../src/app/app.ts";
import { CASES } from "../src/data/facts.ts";
import type { Desk } from "../src/app/kit.ts";
const a = process.argv.slice(2), [dir, out, place] = a.filter((x) => !x.includes("=")), o = Object.fromEntries(a.filter((x) => x.includes("=") && !x.startsWith("do=")).map((x) => x.split("="))), W = +(o.w ?? 960), H = +(o.h ?? 640);
const gl = makeContext(W, H) as any, canvas = { width: W, height: H, getBoundingClientRect: () => ({ width: W, height: H, left: 0, top: 0 }), style: {} } as any;
(globalThis as any).document ??= { getElementById: () => null };
const stage = new Stage(canvas, disk(dir), gl), facts = CASES.find((c) => c.id === (o.case ?? "tcm-sg-lbp-01"))!, steps: string[] = [], said: string[] = [];
const desk: Desk = { stage, facts, review: !!o.review, lang: () => "en", t: (x) => x?.en ?? "", say: (x) => said.push(x.en), step: (i) => steps.push(i), found: (x) => x && steps.push("found " + x.id), refresh() {} };
const w = PLACES.find((p) => p.id === place)!.make(desk) as any; w.scenes = await stage.load(w.names(), w.keep()); for (const s of w.scenes) for (const m of s.meshes) m.hidden = m.kind === "deep" ? m.hidden : false;
stage.show(w.scenes, w.view(), w); w.begin(); stage.still = true; await new Promise((r) => setTimeout(r, 400)); // late pictures
let clock = 1000; const run = (n: number): void => { const d = stage.r.draw.bind(stage.r); (stage.r as any).draw = () => {}; for (let i = 0; i < n; i++) stage.frame((clock += 16)); (stage.r as any).draw = d; };
run(3);
const acts: Record<string, (...x: string[]) => void> = {
  run: (n) => run(+n), view: (yaw, pitch, dist) => { Object.assign(stage.view, { yaw: +yaw, pitch: +pitch, dist: +dist }); run(120); }, at: (x, y, z) => { stage.view.at = [+x, +y, +z]; run(120); },
  /** Point at a place in the room. */
  to: (x, y, z) => { const p = stage.r.project([+x, +y, +z]); w.move?.(stage.touch(p.x, p.y)); run(40); }, press: (x, y, z) => { const p = stage.r.project([+x, +y, +z]); w.down?.(stage.touch(p.x, p.y, 0, 0, true)); run(4); },
  set: (k, v) => { w[k] = Number.isNaN(+v) ? v : +v; }, call: (k, ...v) => { w[k](...v.map((q) => (Number.isNaN(+q) ? (q === "true" ? true : q === "false" ? false : q) : +q))); run(6); },
  spot: (id, what) => { const s = w.spotOf(id), p = stage.r.project(s.at), t = stage.touch(p.x, p.y, 0, 0, what === "down"); if (what === "down") { w.down(t); w.up?.(t); } w.move?.(t); run(30); },
  needles: () => { for (const k of ["hands", "pack", "bin"]) w.se.prepare(k); for (const s of w.se.spots) { w.se.swab(s.at); const r = w.se.insert(s.at, [-s.n[0], -s.n[1], -s.n[2]], s.n, s.long); if (!r.needle) { said.push("MISS " + s.id + " " + r.say.en); continue; } const q = w.se.push(r.needle, (s.depth[0] + s.depth[1]) / 2); if (!q.ok) said.push(s.id + ": " + q.say.en); w.se.twirl(r.needle, 3); } run(4); },
};
for (const x of a.filter((q) => q.startsWith("do="))) { const [k, v] = x.slice(3).split(":"); acts[k](...(v ? v.split(",") : [])); }
const t0 = Date.now(); stage.r.resize(W, H); stage.frame((clock += 16)); (gl as any).finish(); const ms = Date.now() - t0; (gl as any).still(out);
console.log(JSON.stringify({ ms, err: gl.getError(), ...stage.r.stats, said: said.slice(-14), steps }));
process.exit(0);
