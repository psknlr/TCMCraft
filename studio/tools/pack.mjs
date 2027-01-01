/** The page as one folder: pack.mjs <assets> <dist>.  Copies only what the scenes and the code use.
 *  esbuild is taken from $ESBUILD_FROM (a node_modules folder), by default the engine's beside this repository. */
import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const here = path.dirname(new URL(import.meta.url).pathname), [A, D] = process.argv.slice(2).filter((x) => !x.startsWith("--")), root = path.join(here, "..");
const { build } = createRequire(process.env.ESBUILD_FROM ?? path.join(root, "../../ClinicalCraft/node_modules/"))("esbuild");
fs.rmSync(D, { recursive: true, force: true }); fs.mkdirSync(D + "/assets", { recursive: true });
await build({ entryPoints: [root + "/page/main.ts"], bundle: true, minify: false, format: "esm", banner: { js: "// TCMCraft Studio, bundled from TCMCraft/studio/src by tools/pack.mjs. Change it there, not here." }, target: "es2022", outfile: D + "/studio.js", legalComments: "none" });
for (const f of ["index.html", "studio.css"]) fs.copyFileSync(`${root}/page/${f}`, `${D}/${f}`);
fs.copyFileSync(`${root}/SOURCES.md`, `${D}/SOURCES.txt`);      // the licences ask that their notices travel with what was made from them
const src = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? src(`${d}/${e.name}`) : [`${d}/${e.name}`])), code = src(root + "/src").map((f) => fs.readFileSync(f, "utf8")).join("\n");
const tiles = new Set(["leather", ...[...code.matchAll(/tile: "(\w+)"/g)].map((m) => m[1])]), prints = new Set([...code.matchAll(/prints\/(\w+)/g)].map((m) => m[1])), put = (a, b = a) => { fs.mkdirSync(path.dirname(`${D}/assets/${b}`), { recursive: true }); fs.copyFileSync(`${A}/${a}`, `${D}/assets/${b}`); };
const SCENES = ["lobby", "consult", "consult-back", "dispensary-back", "treat", "dispensary", "hands", "treat-tan", ...["tan", "lim", "ong"].flatMap((w) => ["consult-" + w, "face-" + w])];
for (const s of SCENES) {
  if (process.argv.includes("--partial") && !fs.existsSync(`${A}/${s}/scene.json`)) { console.error("missing " + s); continue; }
  const js = JSON.parse(fs.readFileSync(`${A}/${s}/scene.json`, "utf8")); put(`${s}/scene.json`); put(`${s}/scene.bin.gz`, `${s}/scene.bin`);
  for (const m of Object.values(js.mats)) { if (m.tile) tiles.add(m.tile); for (const k of ["picture", "rel"]) if (m[k]) prints.add(m[k]); }
  for (const m of js.meshes) for (const k of ["sheet", "sheet2"]) if (m[k]) put(`${s}/${m[k]}.webp`);
  if (js.env) put(`${s}/env.webp`); if (js.eyelight) put(`${s}/${js.eyelight.sheet}.webp`);
  for (const k of typeof js.skin === "string" ? [js.skin] : Object.values(js.skin ?? {})) for (const e of ["col", "rel"]) put(`${s}/${k}_${e}.webp`);
}
for (const t of tiles) for (const e of ["col", "rel"]) put(`tiles/${t}_${e}.webp`);
for (const p of prints) if (fs.existsSync(`${A}/prints/${p}.webp`)) put(`prints/${p}.webp`);
const all = src(D).map((f) => [f.slice(D.length + 1), fs.statSync(f).size]), MB = (n) => (n / 1048576).toFixed(2), sum = (r) => all.filter(([f]) => r.test(f)).reduce((a, [, n]) => a + n, 0);
console.log(JSON.stringify({ files: all.length, MB: MB(sum(/./)), biggest: MB(Math.max(...all.map((x) => x[1]))), script: MB(sum(/studio\.js/)), perScene: Object.fromEntries(SCENES.map((s) => [s, MB(sum(new RegExp(`^assets/${s}/`)))])), shared: MB(sum(/assets\/(tiles|prints)/)) }));
