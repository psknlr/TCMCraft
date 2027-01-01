/** Every hands-on procedure run to its end, and the mistakes it has to refuse: node tools/test.ts */
import assert from "node:assert/strict";
import fs from "node:fs";
import { DEEDS, hear } from "../src/hands/talk.ts";
import { CASES } from "../src/data/facts.ts";
import { Session, spots } from "../src/hands/needling.ts";
import { beatOf, felt, WORDS } from "../src/hands/pulse.ts";
import { Tuina } from "../src/hands/tuina.ts";
import { Dispensing } from "../src/hands/dispensing.ts";
import { deltaE, lab, LAMPS, reflectance, xyz } from "../src/tongue/spectra.ts";
import { lookOf, reading } from "../src/app/tongue.ts";
import { known } from "../src/app/herbs.ts";
import { PLACES } from "../src/app/app.ts";
import type { V3 } from "../src/core/math.ts";
let n = 0; const test = (name: string, f: () => void): void => { try { f(); n++; console.log("ok  ", name); } catch (e) { console.error("FAIL", name, (e as Error).message); process.exitCode = 1; } };
const up: V3 = [0, 0, 1], P = (x: number, y: number) => ({ at: [x, y, 0] as V3, n: up }), pts = { "BL23.L": P(0.03, -0.18), "BL23.R": P(-0.03, -0.18), "BL25.L": P(0.03, -0.11), "BL25.R": P(-0.03, -0.11), "BL40.L": P(0.14, 0.41), "BL40.R": P(-0.14, 0.41), "GB30.R": P(-0.12, 0.04) }, ashi = [P(-0.05, -0.09), P(-0.034, -0.05), P(0.048, -0.09)], down: V3 = [0, 0, -1];
const session = (steps: string[]): Session => new Session(spots(pts, ashi), (s) => steps.push(s));

test("a whole needling session gives the case's four steps in order", () => {
  const steps: string[] = [], s = session(steps); assert.equal(s.spots.length, 10);
  assert.equal(s.prepare("pack").ok, false, "needles before hands"); s.prepare("hands"); s.prepare("pack"); assert.deepEqual(steps, []); s.prepare("bin");
  for (const q of s.spots) { assert.equal(s.insert(q.at, down, q.n, q.long).ok, false, "unswabbed"); s.swab(q.at); const r = s.insert(q.at, down, q.n, q.long); assert.ok(r.needle, q.id); assert.equal(s.twirl(r.needle!, 3).ok, false, "deqi at 3 mm"); assert.ok(s.push(r.needle!, (q.depth[0] + q.depth[1]) / 2).ok); assert.ok(s.twirl(r.needle!, 2).ok); }
  assert.deepEqual(steps, ["acu-prep", "acu-insert"]); assert.equal(s.begin().ok, false, "nobody asked him"); s.ask(); assert.equal(s.begin().ok, false, "too early"); s.pass(20); assert.ok(s.begin().ok);
  for (const q of s.needles) s.withdraw(q);
  assert.equal(s.stage, "press"); assert.deepEqual(steps, ["acu-prep", "acu-insert"]); assert.equal(s.press([0, 0, 0], 60).ok, false); const b = s.spots.find((x) => x.id === "BL40.R")!; s.press(b.at, 30); assert.equal(s.stage, "press"); s.press(b.at, 30);
  assert.deepEqual(steps, ["acu-prep", "acu-insert", "acu-remove"]); assert.ok(s.record().ok); assert.deepEqual(steps, ["acu-prep", "acu-insert", "acu-remove", "acu-document"]); assert.equal(s.needles.filter((x) => x.out).length, 10);
});
test("a wrong place, a slanted needle and the kidney are refused", () => {
  const s = session([]); for (const k of ["hands", "pack", "bin"] as const) s.prepare(k); const q = s.spots.find((x) => x.id === "BL23.R")!; const off: V3 = [q.at[0], q.at[1] + 0.012, 0]; s.swab(q.at); assert.equal(s.insert(off, down, up, 40).ok, false); assert.equal(s.insert(q.at, [0.8, 0, -0.6], up, 40).ok, false);
  const r = s.insert(q.at, down, up, 50); s.kidney = () => 45; const p = s.push(r.needle!, 44); assert.equal(p.ok, false); assert.equal(p.tone, "bad"); assert.ok(r.needle!.depth < 38);
});
test("each recorded pulse is felt where its words say", () => {
  for (const c of CASES) for (const x of [c.first.pulse, c.review.pulse]) { if (!x) continue; const b = beatOf(x.finding.zh); const peak = (i: 0 | 1 | 2, p: number): number => Math.max(...Array.from({ length: 60 }, (_, k) => felt(b, i, p, 0, 0, (k / 60) * (60 / b.rate)))); const said = Number(/(\d+)次/.exec(x.finding.zh)?.[1]); assert.equal(b.rate, said, c.id); if (/沉/.test(x.finding.zh)) assert.ok(peak(1, 0.75) > peak(1, 0.3) * 1.5, `${c.id} deep`); if (/尺脉弱/.test(x.finding.zh)) assert.ok(peak(2, 0.75) < peak(0, 0.75), `${c.id} chi`); if (/右关尤弱/.test(x.finding.zh)) assert.ok(peak(1, 0.5) < peak(0, 0.5), `${c.id} guan`); assert.ok(WORDS.every((w) => w.id === "shape" || w.o.some((o) => o.in(x.finding.zh))), c.id); }
});
test("tuina counts only firm, moving hands on muscle, both sides", () => {
  const steps: string[] = [], t = new Tuina((s) => steps.push(s)); assert.equal(t.work(-1, -5, 0.5, 0.5, true, 1).ok, false); assert.equal(t.work(-1, -40, 0.5, 0.95, true, 1).ok, false); assert.equal(t.work(-1, -40, 0.5, 0.5, false, 1).ok, false); for (let i = 0; i < 20; i++) t.work(-1, -40, 0.5, 0.5, true, 1); assert.deepEqual(steps, [], "one place only"); for (let i = 0; i < 80; i++) t.work(i % 2 ? 1 : -1, i % 2 ? 40 : -40, (Math.floor(i / 2) % 4) / 4 + 0.1, 0.5, true, 0.5); assert.deepEqual(steps, []); t.ask(); t.work(1, 40, 0.5, 0.5, true, 0.1); assert.deepEqual(steps, ["tuina"]);
});
test("every prescription version can be weighed, and a wrong drawer or weight is caught", () => {
  for (const c of CASES) for (const r of c.rx) { const steps: string[] = [], d = new Dispensing(r.herbs, 7, (s) => steps.push(s)); assert.equal(d.open("麻黄").ok, false); assert.equal(d.release().ok, false); for (const h of r.herbs) { assert.ok(known(h[0]), h[0]); assert.ok(d.open(h[0]).ok); d.pour(h[2] * 1.2); assert.equal(d.accept().ok, false); d.pour(-h[2] * 0.19); assert.ok(d.accept().ok, h[0]); } assert.ok(d.check().ok); assert.deepEqual(steps, []); assert.ok(d.release().ok); assert.deepEqual(steps, ["dispense"]); }
});
test("a light red tongue has the published colour, and warm light moves it", () => {
  const v = lab(xyz(reflectance(0.048), LAMPS.daylight)); assert.ok(deltaE(v, [68, 24.8, 5.2]) < 4, v.join()); const l = lookOf("tcm-sg-lbp-01", false); assert.ok(deltaE(reading(l, "warm", false), reading(l, "daylight", true)) > 15); assert.ok(deltaE(reading(l, "standard", true), reading(l, "daylight", true)) < 5);
});
test("every case opens, first visit and review", () => { for (const c of CASES) for (const r of [false, true]) assert.ok(PLACES.filter((p) => p.when(c, r)).length >= 2, c.id); });
test("the patient answers the cases' own sample questions, and never with the wrong answer", () => {
  let right = 0, all = 0; const wrong: string[] = [];
  for (const c of CASES) {
    const js = JSON.parse(fs.readFileSync(new URL(`../../content/cases/${c.id}/case.json`, import.meta.url), "utf8"));
    for (const u of js.extensions?.testUtterances ?? []) {
      const want = (u.expect ?? []).filter((x: string) => x.startsWith("h-")); if (!want.length) continue; all++;
      const item = js.history.find((q: any) => q.id === want[0]), r = hear(c.id, item.phases ? [item.phases[0]] : ["consult"], u.text); if (r.kind === "answer" && want.includes(r.item.id)) right++; else if (r.kind !== "lost") wrong.push(`${c.id} "${u.text}"`);
    }
  }
  assert.ok(all > 250, `${all}`); assert.deepEqual(wrong, []); assert.ok(right / all > 0.95, `${right} of ${all}`);
});
test("what the patient can be asked to do is understood by its own name, in both languages", () => { for (const d of DEEDS) for (const w of [d.name.en, d.name.zh]) { const r = hear(CASES[3].id, ["consult"], w); assert.ok(r.kind === "deed" && r.deed === d.deed, `${w} -> ${JSON.stringify(r).slice(0, 80)}`); } });
console.log(`${n} passed`);
