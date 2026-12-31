/** The pieces a herb comes in, so a drawer can be recognised by more than its label: cut, colour and grain of each. */
import type { Shape } from "../core/render.ts";
import { block, joined, moved, turned } from "./shapes.ts";
import type { V3 } from "../core/math.ts";
type Kind = "slice" | "round" | "stick" | "quill" | "cube" | "seed" | "berry" | "strip" | "pod";
/** kind, size mm, outer colour, inner colour, ring pattern 0..1. */
const H: Record<string, [Kind, number, string, string, number]> = {
  独活: ["slice", 22, "#6b4a2f", "#c9a878", .8], 桑寄生: ["stick", 26, "#6a4630", "#a98560", .2], 槲寄生: ["stick", 26, "#8a8a4a", "#c7bd7d", .2], 杜仲: ["quill", 26, "#6f5f52", "#4a2f26", .1], 牛膝: ["stick", 16, "#c9a873", "#dcc596", .5], 秦艽: ["stick", 24, "#8a5f34", "#cfa968", .5], 防风: ["round", 11, "#8b6b45", "#dcc393", .9],
  桂枝: ["round", 9, "#7a3f22", "#c79a6b", .5], 茯苓: ["cube", 13, "#efe9dc", "#f5f1e7", 0], 当归: ["slice", 30, "#8c6a43", "#e4cf9f", .9], 川芎: ["slice", 28, "#6f5233", "#d9bd83", .7], 白芍: ["round", 17, "#cdb290", "#efe0c4", .6], 熟地黄: ["slice", 26, "#17110f", "#241815", .1], 党参: ["round", 11, "#b99b62", "#ead9aa", .8], 炙甘草: ["slice", 17, "#8a4f22", "#e0a944", .8],
  黄芪: ["slice", 24, "#b89a62", "#efdc9f", .9], 白术: ["slice", 30, "#8c7448", "#e3d2a4", .6], 酸枣仁: ["seed", 7, "#6e241b", "#8d3a28", 0], 龙眼肉: ["strip", 15, "#5b2a10", "#8a4518", 0], 木香: ["slice", 22, "#7d6039", "#b8935b", .8], 远志: ["quill", 14, "#b29a6e", "#d8c594", .1], 合欢皮: ["quill", 24, "#7b6d58", "#c7ac7b", .1], 大枣: ["berry", 24, "#6d1711", "#8a2217", 0],
  陈皮: ["strip", 26, "#b4531c", "#e9d2a3", 0], 法半夏: ["seed", 12, "#dcc78c", "#efe2b6", 0], 砂仁: ["pod", 15, "#6b4a33", "#8a6444", .3],
};
const rgb = (h: string): V3 => [1, 3, 5].map((i) => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2) as V3;
export const colourOf = (n: string): V3 => { const h = H[n] ?? ["slice", 20, "#8a6a42", "#d2b582", .5]; const a = rgb(h[2]), b = rgb(h[3]); return [a[0] * 0.35 + b[0] * 0.65, a[1] * 0.35 + b[1] * 0.65, a[2] * 0.35 + b[2] * 0.65]; };
/** Concentrated granules are paler and more alike than the herb. */
export const granule = (n: string): V3 => { const c = colourOf(n); return [c[0] * 0.55 + 0.16, c[1] * 0.55 + 0.10, c[2] * 0.55 + 0.05]; };
/** A cut face painted with the rings and rays of the root: 128 x 128 picture elements. */
export function grain(n: string): { width: number; height: number; data: Uint8Array } {
  const h = H[n] ?? ["slice", 20, "#8a6a42", "#d2b582", .5], a = h[2], b = h[3], c = (x: string): number[] => [1, 3, 5].map((i) => parseInt(x.slice(i, i + 2), 16)), A = c(a), B = c(b), N = 128, d = new Uint8Array(N * N * 4), hash = (x: number, y: number): number => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const u = (x / N) * 2 - 1, v = (y / N) * 2 - 1, r = Math.hypot(u, v), t = Math.atan2(v, u), rays = 0.5 + 0.5 * Math.sin(t * 34 + 3 * Math.sin(r * 9)), ring = Math.exp(-(((r - 0.62) / 0.05) ** 2)), bark = Math.min(1, Math.max(0, (r - 0.84) / 0.06));
    const g = 0.88 + 0.16 * hash(x, y) + 0.06 * Math.sin(x * 0.7 + 4 * Math.sin(y * 0.13)), k = Math.min(1, bark + h[4] * (0.42 * ring + 0.24 * rays * Math.min(1, r * 1.6)));
    for (let i = 0; i < 3; i++) d[(y * N + x) * 4 + i] = Math.min(255, (B[i] * (1 - k) + A[i] * k) * g); d[(y * N + x) * 4 + 3] = 255;
  }
  return { width: N, height: N, data: d };
}
/** One dishful, settled in a shallow heap about 0.1 m across. */
export function dish(n: string): Shape {
  const h = H[n] ?? ["slice", 20, "#8a6a42", "#d2b582", .5], kind = h[0], s = h[1] / 1000; let q = 7; const r = (): number => ((q = (q * 16807) % 2147483647) / 2147483647), out: Shape[] = [], count = Math.round(Math.min(110, Math.max(16, 26 * (0.022 / s) ** 1.5)));
  const flat = (R: number, th: number, wob: number): Shape => { const m = 18, pos: number[] = [0, 0, th / 2], nor: number[] = [0, 0, 1], uv = [0.5, 0.5], idx: number[] = []; const rr = Array.from({ length: m }, (_, i) => R * (1 + wob * Math.sin(i * 1.9 + q) * 0.5 + wob * (r() - 0.5))); for (const z of [th / 2, -th / 2]) for (let i = 0; i < m; i++) { const t = (i / m) * Math.PI * 2; pos.push(Math.cos(t) * rr[i], Math.sin(t) * rr[i], z + 0.06 * R * Math.sin(t * 2)); nor.push(Math.cos(t) * 0.3, Math.sin(t) * 0.3, z > 0 ? 1 : -1); uv.push(0.5 + Math.cos(t) * 0.49, 0.5 + Math.sin(t) * 0.49); } for (let i = 0; i < m; i++) { const j = (i + 1) % m; idx.push(0, 1 + i, 1 + j, 1 + i, 1 + m + i, 1 + j, 1 + j, 1 + m + i, 1 + m + j); } return { pos, nor, uv, idx }; };
  for (let i = 0; i < count; i++) {
    const w = 0.7 + 0.6 * r(); let p: Shape;
    if (kind === "slice") p = moved(flat(s / 2 * w, 0.0022, 0.35), (v) => [v[0] * 1.25, v[1] * 0.85, v[2]]);
    else if (kind === "round") p = flat(s / 2 * w, 0.0028, 0.12);
    else if (kind === "stick") p = moved(turned([[0, -s / 2], [0.0028, -s / 2], [0.0032 * w, 0], [0.0026, s / 2], [0, s / 2]], 8), (v) => [v[0] + 0.0016 * Math.sin(v[2] * 160), v[1], v[2]]);
    else if (kind === "quill") p = moved(block(s * w, s * 0.42, 0.0022), (v) => [v[0], v[1], v[2] + 0.006 * (v[1] / (s * 0.21)) ** 2]);
    else if (kind === "cube") p = block(s * w, s * 0.95, s * 0.8);
    else if (kind === "strip") p = moved(flat(s / 2 * w, 0.0016, 0.6), (v) => [v[0] * 1.3, v[1] * 0.7, v[2] + 0.004 * Math.sin(v[0] * 210) * Math.cos(v[1] * 170)]);
    else if (kind === "pod") p = turned([[0, -s / 2], [s * 0.28, -s * 0.3], [s * 0.36, 0], [s * 0.26, s * 0.32], [0, s / 2]], 9);
    else p = moved(turned([[0, -s / 2], [s * 0.30, -s * 0.36], [s * 0.42, 0], [s * 0.30, s * 0.36], [0, s / 2]], 10), (v) => [v[0], v[1] * (kind === "seed" ? 0.75 : 1), v[2] * (1 + (kind === "berry" ? 0.10 * Math.sin(v[0] * 900 + v[1] * 700) : 0))]);
    const a = r() * 6.283, b = kind === "stick" || kind === "berry" || kind === "seed" || kind === "pod" ? 1.35 + 0.4 * (r() - 0.5) : 0.55 * (r() - 0.5), R = 0.047 * Math.sqrt(r()), th = r() * 6.283, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), lift = 0.004 + (1 - (R / 0.05) ** 2) * 0.014 * r() + s * 0.12;
    out.push(moved(p, (v) => { const x = v[0], y = v[1] * cb - v[2] * sb, z = v[1] * sb + v[2] * cb; return [x * ca - y * sa + Math.cos(th) * R, x * sa + y * ca + Math.sin(th) * R, z + lift]; }));
  }
  return joined(out);
}
export const known = (n: string): boolean => n in H;
