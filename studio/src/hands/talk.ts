/** What is said to the patient: a question the case can answer, or something to do. No drawing here, so a test can ask.
 * Answers and the words that call them up are the case's own (src/data/talk.ts); nothing is made up for a question the
 * case does not hold. */
import { type Answer, TALK } from "../data/talk.ts";
import type { Two } from "../data/types.ts";
export type Deed = "look" | "left" | "right" | "ahead" | "shut" | "open" | "breathe" | "tongue" | "wrist" | "prone" | "sit";
export type Heard = { kind: "answer"; item: Answer } | { kind: "deed"; deed: Deed } | { kind: "lost" };
const T = (en: string, zh: string): Two => ({ en, zh });
/** What can be asked of the patient's body, how it is said, and what the patient says to it. */
export const DEEDS: { deed: Deed; name: Two; say: Two; en: RegExp; zh: RegExp }[] = [
  { deed: "left", name: T("Turn your head left", "头向左转"), say: T("“Like this?”", "“这样吗？”"), en: /\b(turn|look|face)\b.*\b(your )?left\b/, zh: /(头|脸|看).*左|向左(转|看)|左转/ },
  { deed: "right", name: T("Turn your head right", "头向右转"), say: T("“Like this?”", "“这样吗？”"), en: /\b(turn|look|face)\b.*\b(your )?right\b/, zh: /(头|脸|看).*右|向右(转|看)|右转/ },
  { deed: "ahead", name: T("Look straight ahead", "看正前方"), say: T("“All right.”", "“好。”"), en: /\b(look|face|head)\b.*\b(straight|ahead|forward|front)\b/, zh: /(看|朝|向)(正)?前(方|面)?|头摆正|转回来/ },
  { deed: "look", name: T("Look at me", "看着我"), say: T("“Yes, doctor.”", "“好的，医生。”"), en: /\blook at me\b|\bface me\b/, zh: /看着?我|看向我|面向我/ },
  { deed: "shut", name: T("Close your eyes", "闭上眼睛"), say: T("“All right.”", "“好。”"), en: /\b(close|shut) (your |both )?eyes\b/, zh: /闭(上)?(双)?眼/ },
  { deed: "open", name: T("Open your eyes", "睁开眼睛"), say: T("“Yes.”", "“好。”"), en: /\bopen (your |both )?eyes\b/, zh: /睁(开)?(双)?眼/ },
  { deed: "breathe", name: T("Take a deep breath", "深呼吸"), say: T("The chest rises and falls slowly.", "胸廓缓慢起伏。"), en: /\b(deep breath|breathe (in|deep|slowly))\b/, zh: /深呼吸|深吸(一口)?气|慢慢(呼|吸)/ },
  { deed: "tongue", name: T("Put out your tongue", "伸出舌头"), say: T("“Aah.”", "“啊——”"), en: /\b(put|stick|show|hold|poke)\b.*\btongue\b|\bopen (your )?mouth\b/, zh: /伸(出)?舌|张(开)?(嘴|口)|看(一)?看舌|(看|给我看)(你的|您的)?舌/ },
  { deed: "wrist", name: T("Rest your wrist on the pillow", "把手腕放在脉枕上"), say: T("The wrist lies palm up on the pillow.", "手腕掌心向上放在脉枕上。"), en: /\b(rest|put|give|place|hold)\b.*\b(wrist|hand|arm)\b|\btake your pulse\b|\bfeel your pulse\b/, zh: /(手腕|手|手臂).*(放|伸|给)|(放|伸|给).*(手腕|手|手臂)|把.*脉|诊脉|号脉/ },
  { deed: "prone", name: T("Please lie face down next door", "请到治疗室俯卧"), say: T("“Face down? All right.”", "“趴着吗？好。”"), en: /\b(lie|lay|get)\b.*\b(down|face|front|stomach|couch|bed|table)\b/, zh: /趴|俯卧|躺(下|到)|上(治疗)?床/ },
  { deed: "sit", name: T("Please come and sit at the desk", "请回诊桌旁坐下"), say: T("“Thank you.”", "“谢谢。”"), en: /\b(sit|come back|take a seat|have a seat)\b/, zh: /坐(下|起|好|回|到)|请坐|回诊室/ },
];
const plain = (s: string): string => s.toLowerCase().normalize("NFKC").replace(/[’']/g, "").replace(/[^\p{L}\p{N}]+/gu, "");
/** The case's own question that these words come closest to, at this visit. */
export function ask(caseId: string, phase: string[], words: string): Answer | null {
  const w = plain(words); if (!w) return null; let best: Answer | null = null, top = 0; const all = open(caseId, phase);
  for (const x of all) { let n = plain(x.q.en) === w || plain(x.q.zh) === w ? 99 : 0; for (const k of [...x.keys.en, ...x.keys.zh]) { const q = plain(k); if (q && w.includes(q)) n += /[\u4e00-\u9fff]/.test(q) ? q.length * 2.2 : q.length; } for (const k of [...x.not.en, ...x.not.zh]) { const q = plain(k); if (q && w.includes(q)) n -= 40; } if (n > top) { top = n; best = x; } }
  return best;
}
/** What may be asked at this visit: a later answer stands in place of the one it overtakes. */
export function open(caseId: string, phase: string[]): Answer[] { const all = (TALK[caseId] ?? []).filter((x) => !x.phases || x.phases.some((p) => phase.includes(p))), gone = new Set(all.filter((x) => x.phases && !x.phases.includes("consult")).flatMap((x) => x.over)); return phase.includes("consult") ? all : all.filter((x) => !gone.has(x.id)); }
export function hear(caseId: string, phase: string[], words: string): Heard {
  const s = words.toLowerCase().trim(), d = DEEDS.find((x) => x.en.test(s) || x.zh.test(s)), a = ask(caseId, phase, words), asks = /[?？]|吗|呢|么|^(do|does|did|is|are|have|has|how|what|when|where|which|who|why|any)\b/.test(s);
  if (d && !(asks && a)) return { kind: "deed", deed: d.deed };
  return a ? { kind: "answer", item: a } : d ? { kind: "deed", deed: d.deed } : { kind: "lost" };
}
