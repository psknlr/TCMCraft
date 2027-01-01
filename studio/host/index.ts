/** ClinicalCraft's hands-on window onto the studio: CLINICALCRAFT_HANDS_ON=<this pack>/studio.  See docs/HANDS_ON.md in the engine.
 * Its pictures and models are passive files under the engine's asset folder: assets/local/tcm-studio (studio/README.md). */
import { mount as open } from "../src/app/app.ts";
import { CASES } from "../src/data/facts.ts";
import "../page/studio.css";
export function operationOf(caseId: string): number | null { const i = CASES.findIndex((c) => c.id === caseId); return i < 0 ? null : i + 1; }
export function mount(root: HTMLElement, caseId: string, o: { onStep: (stepId: string) => void; onEnd?: () => void; lang?: "en" | "zh"; onFound?: (findingId: string) => void; onAsked?: (historyId: string) => void }) {
  root.style.height ||= "100%"; const m = open(root, { assets: (globalThis as { TCM_STUDIO_ASSETS?: string }).TCM_STUDIO_ASSETS ?? "/local-assets/tcm-studio/", zipped: ".bin.gz", caseId, lang: o.lang, inside: true, onStep: o.onStep, onFound: o.onFound, onAsked: o.onAsked, onEnd: o.onEnd });
  return { dispose: m.dispose, resize: m.resize, pause: m.pause };
}
