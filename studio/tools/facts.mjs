/** What the studio may say about a case, copied word for word from the cases themselves: node tools/facts.mjs [--check]
 * The studio holds no clinical wording of its own for findings, doses or responses. */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url)), dir = path.join(here, "../../content/cases"), out = path.join(here, "../src/data/facts.ts");
const two = (x) => x && { en: x.en, zh: x["zh-CN"] };
const herbs = (dose) => {           // "独活 Angelicae Pubescentis Radix 9" -> name, latin, grams
  const o = [], head = dose.en.split("): ").slice(1).join("): ") || dose.en;
  for (const m of head.matchAll(/([\u4e00-\u9fff]+) ([A-Z][A-Za-z ]+?) (\d+)(?=[,.])/g)) o.push([m[1], m[2], Number(m[3])]);
  return o;
};
const cases = [];
for (const id of fs.readdirSync(dir).sort()) {
  const f = path.join(dir, id, "case.json");
  if (!fs.existsSync(f)) continue;
  const d = JSON.parse(fs.readFileSync(f, "utf8")), act = Object.fromEntries(d.interventions.map((x) => [x.id, x])), exam = Object.fromEntries(d.exam.map((x) => [x.id, x]));
  const who = id.includes("lbp") ? "tan" : id.includes("insomnia") ? "lim" : "ong", inv = (d.investigations ?? []).find((x) => x.id === "intake-tongue-photo"), re = (d.investigations ?? []).find((x) => x.id === "tongue-recapture");
  const first = act["rx-draft"] ?? act["rx-guipi"] ?? act["rx-v1"], base = herbs(first.dose);
  const without = (n) => base.filter((h) => h[0] !== n), rx = [];
  if (act["rx-v2-substitute"]) rx.push({ act: "rx-v2-substitute", herbs: base.map((h) => (h[0] === "桑寄生" ? ["槲寄生", "Visci Herba", 15] : h)) }, { act: "rx-v2-omit", herbs: without("桑寄生") });
  else if (act["rx-v2-reduce"]) rx.push({ act: "rx-v2-reduce", herbs: base.map((h) => (h[0] === "炙甘草" ? [h[0], h[1], 3] : h)) }, { act: "rx-v2-omit", herbs: without("炙甘草") });
  else rx.push({ act: first.id, herbs: base });
  for (const r of rx) { r.name = two(act[r.act].name); r.dose = two(act[r.act].dose); }
  const ex = (k) => exam[k] && { id: k, how: two(exam[k].maneuver), finding: two(exam[k].finding) };
  const review = d.phases.at(-1).id, rv = (...k) => k.map(ex).find(Boolean);
  const say = (k) => act[k] && { id: k, name: two(act[k].name), dose: two(act[k].dose), response: two(act[k].response), harm: two(act[k].harm) };
  cases.push({
    id, title: two(d.title), who, patient: { name: two(d.patient.displayName), age: d.patient.age, sex: d.patient.sex, cm: d.patient.heightCm, kg: d.patient.weightKg, complaint: two(d.patient.chiefComplaint) },
    first: { general: ex("e-general"), tongue: ex("e-tongue"), pulse: ex("e-pulse"), back: ex("e-lumbar-palp"), skin: ex("e-skin-back") },
    review: { phase: review, tongue: rv("e-fu-tongue", "e-rv-tongue"), pulse: rv("e-fu-pulse", "e-rv-pulse"), back: ex("e-fu-lumbar"), skin: rv("e-fu-skin", "e-fu-sites") },
    photo: inv && { id: inv.id, text: two(inv.results.consult.text) }, retake: re && { id: re.id, text: two(re.results.consult.text) },
    acts: Object.fromEntries(["acu-prep", "acu-position", "acu-insert", "acu-remove", "acu-document", "tuina", "dispense"].map((k) => [k, say(k)]).filter((x) => x[1])),
    rx, disclaimer: two(d.disclaimer),
  });
}
// What each patient answers, and how a question is recognised: the case's own words, kept apart as they are long.
const talk = Object.fromEntries(cases.map((c) => { const d = JSON.parse(fs.readFileSync(path.join(dir, c.id, "case.json"), "utf8")); return [c.id, d.history.map((x) => ({ id: x.id, q: two(x.question), a: two(x.answer), keys: { en: x.keywords?.en ?? [], zh: x.keywords?.["zh-CN"] ?? [] }, not: { en: x.excludeKeywords?.en ?? [], zh: x.excludeKeywords?.["zh-CN"] ?? [] }, phases: x.phases ?? null, over: x.supersedes ?? [] }))]; }));
const outTalk = path.join(here, "../src/data/talk.ts"), textTalk = `/* Written by tools/facts.mjs from content/cases. Do not edit: change the case generators and run it again. */\nexport interface Answer { id: string; q: { en: string; zh: string }; a: { en: string; zh: string }; keys: { en: string[]; zh: string[] }; not: { en: string[]; zh: string[] }; phases: string[] | null; over: string[] }\nexport const TALK: Record<string, Answer[]> = ${JSON.stringify(talk, null, 0)};\n`;
const text = `/* Written by tools/facts.mjs from content/cases. Do not edit: change the case generators and run it again. */\nimport type { CaseFacts } from "./types.ts";\nexport const CASES: CaseFacts[] = ${JSON.stringify(cases, null, 1)};\n`;
if (process.argv.includes("--check")) { if (fs.readFileSync(out, "utf8") !== text || fs.readFileSync(outTalk, "utf8") !== textTalk) { console.error("studio facts are out of step with the cases: run node studio/tools/facts.mjs"); process.exit(1); } console.log("studio facts match the cases"); }
else { fs.writeFileSync(out, text); fs.writeFileSync(outTalk, textTalk); console.log(cases.length, "cases", (text.length / 1024).toFixed(0), "kB"); for (const c of cases) console.log(c.id, c.rx.map((r) => `${r.act}:${r.herbs.length} ${r.herbs.reduce((a, h) => a + h[2], 0)}g`).join(" "), Object.keys(c.acts).length, c.review.tongue?.id, c.review.pulse?.id); }
