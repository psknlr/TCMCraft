/** The page's assets read from a folder, for looking at pictures without a browser. */
import fs from "node:fs";
import { gunzipSync } from "node:zlib";
import { createRequire } from "node:module";
import type { Assets } from "../src/core/scene.ts";
const { createCanvas, loadImage } = createRequire(process.env.CANVAS_FROM ?? "/opt/node-tools/node_modules/")("@napi-rs/canvas");
export function disk(dir: string): Assets {
  return {
    json: async (p) => JSON.parse(fs.readFileSync(`${dir}/${p}`, "utf8")),
    bin: async (p) => { const b = gunzipSync(fs.readFileSync(`${dir}/${p}`)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer; },
    image: async (p) => { const i = await loadImage(`${dir}/${p}`), c = createCanvas(i.width, i.height), g = c.getContext("2d"); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, i.width, i.height); return { width: i.width, height: i.height, data: new Uint8Array(d.data.buffer, d.data.byteOffset, d.data.byteLength) }; },
  };
}
