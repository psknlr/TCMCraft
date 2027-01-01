/** Stills of a scene: look.ts <assets> <out.png> <scene,scene> eye=x,y,z at=x,y,z [fov=deg] [w=] [h=] [blink=] [breath=] [aper=] [exp=] [side=x,y,z,power] */
import { makeContext } from "../offscreen/context.mjs";
import { Renderer } from "../src/core/render.ts";
import { Library, Scene } from "../src/core/scene.ts";
import { disk } from "./disk.ts";
import { len, sub, type V3 } from "../src/core/math.ts";
const a = process.argv.slice(2), o = Object.fromEntries(a.filter((x) => x.includes("=")).map((x) => x.split("="))), [dir, out, names] = a.filter((x) => !x.includes("="));
const W = +(o.w ?? 960), H = +(o.h ?? 640), gl = makeContext(W, H) as unknown as WebGL2RenderingContext & { still(f: string): void };
const lib = new Library(gl, disk(dir)), r = new Renderer(gl, lib), t0 = Date.now();
await lib.want("tiles/leather_rel.webp", { wrap: true });
for (const n of names.split(",")) r.scenes.push(await new Scene().load(gl, lib, n));
r.scale = 1; r.resize(W, H);
const v = (s: string): V3 => s.split(",").map(Number) as V3, eye = v(o.eye), at = v(o.at);
r.cam = { eye, at, fov: ((+(o.fov ?? 36)) * Math.PI) / 180, near: 0.05, far: 14, focus: +(o.focus ?? len(sub(at, eye))), aperture: +(o.aper ?? 0) };
r.person.breath = +(o.breath ?? 0); r.person.blink = +(o.blink ?? 0); r.person.speak = +(o.speak ?? 0); r.person.turn = +(o.turn ?? 0); r.person.gaze = sub(eye, r.scenes.at(-1)!.meta.eyes?.[0]?.at ?? at); r.exposure = +(o.exp ?? 1);
if (o.tongue) { const { FINDINGS } = await import("../src/tongue/surface.ts"), { white } = await import("../src/tongue/spectra.ts"); r.tongue = { ...FINDINGS[o.tongue], under: !!o.under, scrape: o.scrape ? [[-6, 8, 34, 7]] : [], ...(o.stain ? { stain: +o.stain } : {}) }; r.tongueLamp = (o.lamp ?? "daylight") as never; r.wb = white(r.tongueLamp, +(o.adapt ?? 1)); r.vignette = 0.15; }
r.xray = +(o.xray ?? 0);
if (o.side) { const [x, y, z, k] = o.side.split(",").map(Number), a = [x, y, z] as V3, d = sub(at, a), n = len(d); r.lamp = { at: a, dir: [d[0] / n, d[1] / n, d[2] / n], colour: [1, 0.80, 0.58], power: k }; } // a hard warm lamp, to see skin under a second light
const t1 = Date.now(); r.draw(0); gl.finish(); const t2 = Date.now(); gl.still(out);
console.log(JSON.stringify({ load: t1 - t0, draw: t2 - t1, err: gl.getError(), ...r.stats }));
process.exit(0);
