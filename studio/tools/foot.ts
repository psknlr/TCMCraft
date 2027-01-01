/** Walking about, without drawing: foot.ts <assets>
 *  In every case and room, whatever can be used must be within a walk and a reach of where one comes in, walking must
 *  never end inside the furniture, and every door must lead to a room this case has. */
import { makeContext } from "../offscreen/context.mjs"; import { disk } from "./disk.ts";
import { Stage } from "../src/app/stage.ts"; import { PLACES } from "../src/app/app.ts"; import { CASES } from "../src/data/facts.ts";
import type { Desk } from "../src/app/kit.ts"; import type { Thing } from "../src/app/walk.ts";
(globalThis as any).document ??= { getElementById: () => null };
const gl = makeContext(32, 32) as any, canvas = { width: 32, height: 32, getBoundingClientRect: () => ({ width: 32, height: 32, left: 0, top: 0 }), style: {} } as any, stage = new Stage(canvas, disk(process.argv[2]), gl); (stage.r as any).draw = () => {}; stage.still = true;
let clock = 0, bad = 0, used = 0; const run = (n: number): void => { for (let i = 0; i < n; i++) stage.frame((clock += 16)); }, fail = (x: string): void => { bad++; console.log("FAIL", x); };
/** Every place one can get to from here on foot, a tenth of a metre apart. */
function ground(): [number, number][] {
  const w = stage.walker, f = w.floor!, seen = new Set<string>(), o: [number, number][] = [], todo: [number, number][] = [[0, 0]], [x0, y0] = w.at;
  while (todo.length) { const [i, j] = todo.pop()!, k = `${i},${j}`, p: [number, number] = [x0 + i * 0.1, y0 + j * 0.1]; if (seen.has(k) || !f.free(...p)) continue; seen.add(k); o.push(p); todo.push([i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]); } return o;
}
/** Whether it can be looked at and used from somewhere on the ground. */
function usable(t: Thing, all: Thing[], g: [number, number][]): boolean { const w = stage.walker, keep = [...w.at] as [number, number], h = w.head, tip = w.tip; let ok = false; for (const p of g) { if (Math.hypot(p[0] - t.at[0], p[1] - t.at[1]) > 2) continue; w.at = p; w.face(t.at); if (w.pick(all)?.id === t.id) { ok = true; break; } } w.at = keep; w.head = h; w.tip = tip; return ok; }
for (const facts of CASES) {
  const rooms: string[] = [];
  for (const review of [false, true]) for (const p of PLACES.filter((q) => q.when(facts, review))) {
    let went = ""; const desk: Desk = { stage, facts, review, lang: () => "en", t: (x) => x?.en ?? "", say() {}, step() {}, found() {}, refresh() {}, go: (x) => { went = x; } }, w = p.make(desk) as any, where = `${facts.id} ${review ? "review" : "first"} ${p.id}`;
    w.scenes = await stage.load(w.names(), w.keep()); stage.show(w.scenes, w.view(), w); w.begin(); run(2); const f = w.foot(); if (!f) continue; stage.stand(f.at, f.face); stage.walker.at = stage.walker.floor!.nearest(...(f.at as [number, number])); stage.walker.face(f.face); run(2); if (!review) rooms.push(p.id);
    const far = Math.hypot(stage.walker.at[0] - f.at[0], stage.walker.at[1] - f.at[1]); if (far > 0.45) fail(`${where}: one comes in ${far.toFixed(2)} m from where one should`);
    const g = ground(), look = (): void => { const all = w.things() as Thing[]; for (const t of all) { used++; if (!usable(t, all, g)) fail(`${where}: "${t.name.en}" cannot be reached`); } }; look();
    for (const t of (w.things() as Thing[]).filter((x) => x.id === "door" || x.id === "chart" || x.id === "wrist" || x.id === "ring" || x.id === "up" || x.id === "other" || x.id.startsWith("to-"))) { went = ""; t.use(); if (!went) fail(`${where}: "${t.name.en}" leads nowhere`); else if (!PLACES.some((q) => q.id === went && q.when(facts, review))) fail(`${where}: "${t.name.en}" leads to ${went}, which this case does not have`); }
    if (p.id === "needle") { for (const k of ["hands", "pack", "bin"]) { const t = (w.things() as Thing[]).find((x) => x.id === k); if (!t) fail(`${where}: no ${k}`); else t.use(); } run(2); look(); const t = (w.things() as Thing[]).find((x) => x.id === "needle"); if (!t) fail(`${where}: no needle to pick up`); else { t.use(); run(2); look(); if (!w.dials().length) fail(`${where}: a needle in hand has no fine control`); } }
    for (const d of w.dials()) { const was = d.get(); d.set((d.min + d.max) / 2); if (!Number.isFinite(d.get()) || !d.show(d.get())) fail(`${where}: ${d.name.en}`); d.set(was); }
    let s = 7; const rnd = (): number => (s = (s * 48271) % 2147483647) / 2147483647, K = ["KeyW", "KeyA", "KeyS", "KeyD", "ShiftLeft", "ArrowLeft", "ArrowRight"]; for (let i = 0; i < 90; i++) { stage.walker.keys.clear(); for (const k of K) if (rnd() < 0.35) stage.walker.keys.add(k); run(22); if (!stage.walker.floor!.free(...stage.walker.at)) { fail(`${where}: walked into something at ${stage.walker.at.map((x) => x.toFixed(2))}`); break; } } stage.walker.keys.clear(); stage.walker.on = false; stage.walker.room = "";
  }
  console.log("ok  ", facts.id, rooms.join(" "));
}
console.log(bad ? `${bad} faults` : `everything that can be used is in reach on foot, in all ${CASES.length} cases (${used} looks)`); process.exit(bad ? 1 : 0);
