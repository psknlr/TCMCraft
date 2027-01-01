/** The whole page worked by a simulated visitor, over the packed folder: every case, visit and place, every button.
 *  page.test.ts <dist> [case]     needs jsdom ($DOM_FROM) and the offscreen drawing library; no browser. */
import fs from "node:fs"; import { createRequire } from "node:module"; import { makeContext } from "../offscreen/context.mjs";
const [dist, only] = process.argv.slice(2), { JSDOM } = createRequire(process.env.DOM_FROM ?? `${process.env.HOME}/w/ext/dom/node_modules/`)("jsdom"), { createCanvas, loadImage } = createRequire(process.env.CANVAS_FROM ?? "/opt/node-tools/node_modules/")("@napi-rs/canvas");
const dom = new JSDOM(fs.readFileSync(dist + "/index.html", "utf8"), { url: "https://studio.test/", pretendToBeVisual: false }), w = dom.window as any, g = globalThis as any, gl = makeContext(96, 64) as any, W = 96, H = 64;
for (const k of ["document", "HTMLElement", "Node", "Event", "HTMLSelectElement", "HTMLInputElement", "KeyboardEvent", "location", "addEventListener", "removeEventListener", "getComputedStyle"]) g[k] = typeof w[k] === "function" && !/^[A-Z]/.test(k) ? w[k].bind(w) : w[k];
Object.defineProperty(g, "navigator", { value: { language: "en-GB" }, configurable: true });
let queue: ((t: number) => void)[] = [], clock = 0; g.requestAnimationFrame = (f: any) => queue.push(f); g.cancelAnimationFrame = () => {}; g.devicePixelRatio = 1; g.ResizeObserver = class { observe() {} disconnect() {} };
const pump = (n: number): void => { for (let i = 0; i < n; i++) { const q = queue; queue = []; for (const f of q) f((clock += 16)); } };
const box = { left: 0, top: 0, width: W, height: H, right: W, bottom: H }, flat = new Proxy({}, { get: (_t, k) => (k === "measureText" ? () => ({ width: 10 }) : k === "createLinearGradient" || k === "createRadialGradient" ? () => ({ addColorStop() {} }) : () => {}), set: () => true });
w.HTMLCanvasElement.prototype.getContext = function (k: string) { return k === "webgl2" ? gl : flat; }; w.HTMLCanvasElement.prototype.getBoundingClientRect = () => box; w.HTMLCanvasElement.prototype.setPointerCapture = () => {};
g.fetch = async (u: string) => { const f = `${dist}/${u}`; if (!fs.existsSync(f)) return new Response(null, { status: 404 }); return new Response(fs.readFileSync(f)); };
g.createImageBitmap = async (b: Blob) => { const i = await loadImage(Buffer.from(await b.arrayBuffer())), c = createCanvas(i.width, i.height), x = c.getContext("2d"); x.drawImage(i, 0, 0); const d = x.getImageData(0, 0, i.width, i.height); return { width: i.width, height: i.height, data: new Uint8Array(d.data.buffer) }; };
const bad: string[] = []; console.error = (...a) => bad.push(a.map((x) => (x as Error)?.stack ?? String(x)).join(" "));
process.on("unhandledRejection", (e) => bad.push(String((e as Error)?.stack ?? e)));
const { mount } = await import("../src/app/app.ts"), { CASES } = await import("../src/data/facts.ts");
const root = w.document.getElementById("app"), steps: string[] = [], m = mount(root, { assets: "assets/", onStep: (s) => steps.push(s), onFound: (s) => steps.push(s) }), $ = (s: string): any[] => [...root.querySelectorAll(s)];
const settle = async (): Promise<void> => { for (let i = 0; i < 24000 && !root.querySelector(".load button") && (root.querySelector(".load")!.classList.contains("on") || i < 40); i++) await new Promise((r) => setTimeout(r, 5)); pump(1); };
const ptr = (el: any, type: string, x: number, y: number, more = {}): void => { const e = new w.Event(type, { bubbles: true, cancelable: true }); Object.assign(e, { clientX: x, clientY: y, pointerId: 1, button: 0, ...more }); el.dispatchEvent(e); };
let clicks = 0, places = 0; const seen: Record<string, number> = {}; await settle();
for (const c of CASES) {
  if (only && !c.id.endsWith(only)) continue;
  const sel = $("#case")[0]; sel.value = c.id; sel.dispatchEvent(new w.Event("change")); await settle(); steps.length = 0; const got = new Set<string>();
  for (const visit of ["0", "1"]) {
    const v = $(".top .seg button")[Number(visit)]; v.click(); await settle();
    for (let p = 0; p < $(".places button").length; p++) {
      $(".places button")[p].click(); await settle(); places++; const name = $(".places [aria-current]")[0].textContent, before = bad.length; seen[name] = (seen[name] ?? 0) + 1;
      // every button once, in order, then a stroke across the picture; sliders to both ends
      const done = new Set<string>(); for (let k = 0; k < 60; k++) { const b = $(".panel button").find((x) => !x.disabled && !done.has(x.textContent)); if (!b) break; done.add(b.textContent); if (b.id === "pour" || b.id === "back") { ptr(b, "pointerdown", 0, 0); pump(1); ptr(b, "pointerup", 0, 0); } else b.click(); clicks++; }
      for (const s of $(".panel input[type=range]")) for (const x of [s.max, s.min, String((Number(s.min) + Number(s.max)) / 2)]) { s.value = x; s.dispatchEvent(new w.Event("input", { bubbles: true })); }
      const cv = $("canvas.view")[0]; ptr(cv, "pointerdown", W / 2, H / 2); for (let i = 1; i < 4; i++) ptr(cv, "pointermove", W / 2 + i * 3, H / 2 + i); pump(1); ptr(cv, "pointerup", W / 2 + 10, H / 2 + 3);
      if (root.querySelector(".load")!.classList.contains("on")) bad.push(`${c.id} ${name}: did not load`); if (!$(".panel").length || root.querySelector(".panel")!.textContent.length < 40) bad.push(`${c.id} ${name}: empty panel`);
      if (/undefined|NaN|\[object/.test(root.textContent)) bad.push(`${c.id} ${name}: ${/.{30}(undefined|NaN|\[object).{20}/.exec(root.textContent)?.[0]}`); const e = gl.getError(); if (e) bad.push(`${c.id} ${name}: drawing error ${e}`); if (bad.length > before) console.log("BAD", c.id, visit, name, bad.slice(before).join("\n").slice(0, 900));
    }
    $("#lang")[0].click(); pump(1); if (/undefined|NaN/.test(root.textContent)) bad.push(c.id + " zh text"); $("#lang")[0].click();
  }
  steps.forEach((s) => got.add(s)); console.log(c.id, [...got].join(" "));
}
for (const b of bad) console.log("-", b.slice(0, 500));
m.dispose(); console.log(JSON.stringify({ places, clicks, seen, bad: bad.length })); process.exit(bad.length ? 1 : 0);
