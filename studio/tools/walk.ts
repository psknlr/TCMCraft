/** Every station carried through to its end on the real bodies, for every case, without drawing: walk.ts <assets>
 *  Fails when a step or finding it reports is not in that case, or when one the station is there for never comes. */
import fs from "node:fs"; import { makeContext } from "../offscreen/context.mjs"; import { disk } from "./disk.ts";
import { Stage } from "../src/app/stage.ts"; import { PLACES } from "../src/app/app.ts"; import { CASES } from "../src/data/facts.ts"; import { WORDS } from "../src/hands/pulse.ts";
import type { Desk } from "../src/app/kit.ts";
(globalThis as any).document ??= { getElementById: () => null };
const A = process.argv[2], gl = makeContext(32, 32) as any, canvas = { width: 32, height: 32, getBoundingClientRect: () => ({ width: 32, height: 32, left: 0, top: 0 }), style: {} } as any, stage = new Stage(canvas, disk(A), gl); (stage.r as any).draw = () => {}; stage.still = true;
let clock = 0, bad = 0; const run = (n: number): void => { for (let i = 0; i < n; i++) stage.frame((clock += 16)); }, fail = (x: string): void => { bad++; console.log("FAIL", x); };
for (const facts of CASES) {
  const js = JSON.parse(fs.readFileSync(new URL(`../../content/cases/${facts.id}/case.json`, import.meta.url), "utf8")), acts = new Set(js.interventions.map((x: any) => x.id)), ex = new Set(JSON.stringify(js).match(/"id":"[^"]+"/g)!.map((x) => x.slice(6, -1))), all: string[] = [];
  for (const review of [false, true]) for (const p of PLACES.filter((q) => q.when(facts, review))) {
    const got: string[] = [], said: string[] = [], tell = (x: any, tone?: string): void => { if (tone === "bad" || tone === "warn") said.push(x.en); };
    const desk: Desk = { stage, facts, review, lang: () => "en", t: (x) => x?.en ?? "", say: tell, step: (i) => got.push(i), found: (x) => { if (x) got.push(x.id); }, refresh() {} }, w = p.make(desk) as any;
    w.scenes = await stage.load(w.names(), w.keep()); stage.show(w.scenes, w.view(), w); w.begin(); run(3); let want: string[] = [];
    if (p.id === "tongue") { if (!w.rinsed) w.rinse(); w.light("standard"); want = [(review ? facts.review.tongue : facts.first.tongue)?.id ?? ""]; }
    if (p.id === "pulse") { // find the artery by sweeping, then answer from what is felt; the words must be reachable from the recorded finding
      let best = 0; for (let x = -4; x <= 12; x += 2) for (const press of [0.2, 0.5, 0.8]) { w.across = x; w.press = press; run(70); best = Math.max(best, ...w.trace.flat()); w.trace.forEach((t: number[]) => (t.length = 0)); } if (best < 0.3) fail(`${facts.id} no pulse to feel (${best.toFixed(2)})`);
      const zh = w.exam.finding.zh; for (const q of WORDS) { const o = q.o.find((y) => y.in(zh)); if (o) w.picked.set(q.id, o.id); else if (q.id !== "shape") fail(`${facts.id} ${q.id}: no right answer`); else w.picked.set(q.id, q.o[0].id); } w.taps = Array.from({ length: 10 }, (_, i) => (i * 60) / w.beat.rate); if (Math.abs(w.counted - w.beat.rate) > 1) fail(`${facts.id} counts ${w.counted}, not ${w.beat.rate}`); g(w); want = [w.exam.id];
    }
    if (p.id === "needle") {
      const se = w.se; for (const k of ["hands", "pack", "bin"]) se.prepare(k);
      for (const s of se.spots) { se.swab(s.at); const n = [-s.n[0], -s.n[1], -s.n[2]], r = se.insert(s.at, n, s.n, s.long); if (!r.needle) { fail(`${facts.id} ${s.id}: ${r.say.en}`); continue; } const q = se.push(r.needle, (s.depth[0] + s.depth[1]) / 2), t = se.twirl(r.needle, 3); if (!q.ok) fail(`${facts.id} ${s.id}: ${q.say.en}`); if (!t.ok) fail(`${facts.id} ${s.id} no deqi: ${t.say.en}`); }
      se.ask(); se.pass(20); if (!se.begin().ok) fail(facts.id + " cannot take needles out"); for (const n of [...se.needles]) se.withdraw(n); const b = se.spots.find((x: any) => x.id === "BL40.R"); se.press(b.at, 60); if (!se.record().ok) fail(facts.id + " not recorded"); want = ["acu-prep", "acu-insert", "acu-remove", "acu-document"];
    }
    if (p.id === "tuina") { for (let i = 0; i < 400; i++) w.tu.work(i % 2 ? 1 : -1, i % 2 ? 40 : -40, ((i >> 1) % 4) / 4 + 0.1, 0.5, true, 0.5); w.tu.ask(); w.tu.work(1, 40, 0.5, 0.5, true, 0.1); want = ["tuina"]; }
    if (p.id === "dispense") { for (const h of w.de.list) { w.pick(h[0]); if (!w.open) fail(`${facts.id} no drawer for ${h[0]}`); w.de.pour(h[2]); if (!w.de.accept().ok) fail(`${facts.id} ${h[0]} not accepted`); w.open = null; } if (!w.de.check().ok || !w.de.release().ok) fail(facts.id + " not released"); want = ["dispense"]; }
    for (const x of want) if (!got.includes(x)) fail(`${facts.id} ${review ? "review" : "first"} ${p.id}: "${x}" never came`);
    for (const x of got) if (!acts.has(x) && !ex.has(x)) fail(`${facts.id} ${p.id}: "${x}" is not in the case`); all.push(...got);
  }
  console.log("ok  ", facts.id, [...new Set(all)].join(" "));
}
function g(w: any): void { const d = (globalThis as any).document; (globalThis as any).document = undefined; try { w.panel(); } catch { /* the controls need a page; the finding is reported before they are drawn */ } (globalThis as any).document = d; }
console.log(bad ? `${bad} faults` : "all stations finish in all seven cases"); process.exit(bad ? 1 : 0);
