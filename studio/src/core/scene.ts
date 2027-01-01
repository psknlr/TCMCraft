/** What the build packed: meshes, light sheets, materials, hair. Loaded once, drawn many times. */
import { type GL, picture, table, type Pixels } from "./gl.ts";
import type { V3 } from "./math.ts";

export interface Assets {
  json(path: string): Promise<any>;
  /** A gzipped binary, unpacked. */
  bin(path: string): Promise<ArrayBuffer>;
  image(path: string): Promise<Pixels>;
}
export interface MatDef { tile?: string; picture?: string; tint?: V3; rough?: number; metal?: number; emit?: V3; sheen?: number; coat?: number; rel?: string }
interface MeshDef { name: string; kind: string; nv: number; ni: number; lo: V3; ext: V3; pos: number; nor: number; uv?: number; lmuv?: number; vl?: number; idx: number; wide: boolean; sheet?: string; top?: number; sheet2?: string; top2?: number; groups: { mat: string; start: number; count: number }[]; morph?: Record<string, { at: number; scale: number }> }
export interface HairDef { n: number; k: number; width: number; lo: V3; ext: V3; pts: number; light: number; top: number; colour: V3; grey: number; /** The same strands with the eyes shut. */ shut?: number; /** The middle of the skull they lie on. */ mid?: V3 }

export interface Mesh {
  name: string; kind: string; vao: WebGLVertexArrayObject; type: number; lo: V3; ext: V3; count: number;
  groups: { mat: string; start: number; count: number }[]; light: WebGLTexture | null; top: number; lit?: boolean; light2?: WebGLTexture; top2?: number; morph: [number, number, number]; hidden?: boolean;
  /** The packed places and faces, kept where hands need them. */
  verts?: Float32Array; faces?: Uint32Array; normals?: Float32Array; uvs?: Float32Array;
}
export interface Hair { vao: WebGLVertexArrayObject; pts: WebGLTexture; shut: WebGLTexture; light: WebGLTexture; w: number; def: HairDef; name: string }
export interface Env { tex: WebGLTexture; top: number; at: V3; box: [V3, V3]; sh: Float32Array }

/** Shared pictures: tiles, prints and painted skin, each fetched once. */
export class Library {
  private readonly got = new Map<string, Promise<WebGLTexture>>();
  readonly ready = new Map<string, WebGLTexture>();
  readonly gl: GL;
  readonly assets: Assets;
  constructor(gl: GL, assets: Assets) { this.gl = gl; this.assets = assets; }
  want(path: string, o: { wrap?: boolean; srgb?: boolean; aniso?: number }): Promise<WebGLTexture> {
    let p = this.got.get(path);
    if (!p) this.got.set(path, (p = this.assets.image(path).then((i) => { const t = picture(this.gl, i, o); this.ready.set(path, t); return t; })));
    return p;
  }
}

const LOW = 0.12, HIGH = 1.78;
/** Where a triangle stands between the shins and the top of the head: marked along it, no further apart than a square. */
export function standing(v: (i: number) => V3, idx: ArrayLike<number>, out: [number, number][]): void {
  const seen = new Set<number>(), put = (x: number, y: number): void => { const k = Math.round(x / 0.04) * 100003 + Math.round(y / 0.04); if (!seen.has(k)) { seen.add(k); out.push([x, y]); } };
  const go = (a: V3, b: V3, c: V3, deep: number): void => {
    if (Math.min(a[2], b[2], c[2]) > HIGH || Math.max(a[2], b[2], c[2]) < LOW) return;
    const ab = Math.hypot(a[0] - b[0], a[1] - b[1]), bc = Math.hypot(b[0] - c[0], b[1] - c[1]), ca = Math.hypot(c[0] - a[0], c[1] - a[1]), m = Math.max(ab, bc, ca);
    const tall = Math.max(a[2], b[2], c[2]) - Math.min(a[2], b[2], c[2]), partly = tall > 0.3 && (Math.max(a[2], b[2], c[2]) > HIGH || Math.min(a[2], b[2], c[2]) < LOW);
    if ((m < 0.045 && !partly) || deep > 14) { put((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3); put(a[0], a[1]); return; }
    const e = (p: V3, q: V3): number => Math.hypot(p[0] - q[0], p[1] - q[1], partly ? p[2] - q[2] : 0), x = e(a, b), y = e(b, c), z = e(c, a), h = (p: V3, q: V3): V3 => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2];
    if (x >= y && x >= z) { const q = h(a, b); go(a, q, c, deep + 1); go(q, b, c, deep + 1); } else if (y >= z) { const q = h(b, c); go(a, b, q, deep + 1); go(a, q, c, deep + 1); } else { const q = h(c, a); go(a, b, q, deep + 1); go(q, b, c, deep + 1); }
  };
  for (let i = 0; i < idx.length; i += 3) go(v(idx[i]), v(idx[i + 1]), v(idx[i + 2]), 0);
}

export class Scene {
  dir = ""; meshes: Mesh[] = []; hair: Hair[] = []; mats: Record<string, MatDef> = {}; env: Env | null = null; meta: any = {};
  /** The light on the two eyeballs, lids and lashes in the way, side by side: his right half is the left eye. */
  eyeLight: { tex: WebGLTexture; top: number } | null = null;
  /** Places on the floor that something in this scene stands over. */ stands: [number, number][] = [];
  async load(gl: GL, lib: Library, dir: string, keep: string[] = []): Promise<this> {
    this.dir = dir;
    const js = await lib.assets.json(`${dir}/scene.json`), buf = await lib.assets.bin(`${dir}/scene.bin.gz`);
    this.meta = js;
    Object.assign(this.mats, js.mats);
    const jobs: Promise<unknown>[] = [];
    for (const m of Object.values(js.mats as Record<string, MatDef>)) {
      if (m.tile) jobs.push(lib.want(`tiles/${m.tile}_col.webp`, { wrap: true, srgb: true, aniso: 8 }), lib.want(`tiles/${m.tile}_rel.webp`, { wrap: true, aniso: 8 }));
      if (m.picture) jobs.push(lib.want(`prints/${m.picture}.webp`, { srgb: true, aniso: 8 }));
      if (m.rel) jobs.push(lib.want(`prints/${m.rel}.webp`, {}));
    }
    if (js.skin) for (const s of Object.values(js.skin as Record<string, string>)) jobs.push(lib.want(`${dir}/${s}_col.webp`, { srgb: true, aniso: 8 }), lib.want(`${dir}/${s}_rel.webp`, { aniso: 8 }));
    if (js.env) jobs.push(lib.assets.image(`${dir}/env.webp`).then((i) => { this.env = { tex: picture(gl, i, { mips: false }), top: js.env.top, at: js.env.at, box: js.env.box, sh: new Float32Array(js.env.sh.flat()) }; }));
    if (js.eyelight) jobs.push(lib.assets.image(`${dir}/${js.eyelight.sheet}.webp`).then((i) => { this.eyeLight = { tex: picture(gl, i, { mips: false }), top: js.eyelight.top }; }));
    for (const d of js.meshes as MeshDef[]) jobs.push(this.mesh(gl, lib, dir, d, buf, keep.includes(d.name)));
    for (const [name, h] of Object.entries((js.hair ?? {}) as Record<string, HairDef>)) this.hair.push(this.strands(gl, name, h, buf));
    await Promise.all(jobs);
    return this;
  }
  private async mesh(gl: GL, lib: Library, dir: string, d: MeshDef, buf: ArrayBuffer, keep: boolean): Promise<void> {
    const vao = gl.createVertexArray()!;
    gl.bindVertexArray(vao);
    const put = (at: number, data: ArrayBufferView, size: number, type: number, norm: boolean): void => {
      const b = gl.createBuffer()!;
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(at);
      gl.vertexAttribPointer(at, size, type, norm, 0, 0);
    };
    const pos = new Uint16Array(buf, d.pos, d.nv * 4), nor = new Int8Array(buf, d.nor, d.nv * 4);
    put(0, pos, 4, gl.UNSIGNED_SHORT, true);
    put(1, nor, 4, gl.BYTE, true);
    if (d.uv !== undefined) put(2, new Float32Array(buf, d.uv, d.nv * 2), 2, gl.FLOAT, false);
    if (d.lmuv !== undefined) put(3, new Uint16Array(buf, d.lmuv, d.nv * 2), 2, gl.UNSIGNED_SHORT, true);
    if (d.vl !== undefined) put(7, new Uint8Array(buf, d.vl, d.nv * 4), 4, gl.UNSIGNED_BYTE, true);
    const morph: [number, number, number] = [0, 0, 0];
    ["breath", "blink", "speak"].forEach((k, i) => { const m = d.morph?.[k]; if (m) { put(4 + i, new Int16Array(buf, m.at, d.nv * 4), 4, gl.SHORT, true); morph[i] = m.scale; } });
    const ib = gl.createBuffer()!, idx = d.wide ? new Uint32Array(buf, d.idx, d.ni) : new Uint16Array(buf, d.idx, d.ni);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    const m: Mesh = { name: d.name, kind: d.kind, vao, type: d.wide ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, lo: d.lo, ext: d.ext, count: d.ni, groups: d.groups, light: null, top: d.top ?? 1, morph, lit: d.vl !== undefined };
    if (keep || d.kind === "skin" || d.kind === "tongue" || d.kind === "deep" || d.kind === "sleeve") { // always kept, as a scene is loaded once and any station may come to touch it
      m.verts = new Float32Array(d.nv * 3); m.normals = new Float32Array(d.nv * 3); m.faces = Uint32Array.from(idx);
      for (let i = 0; i < d.nv; i++) for (let k = 0; k < 3; k++) { m.verts[i * 3 + k] = d.lo[k] + (pos[i * 4 + k] / 65535) * d.ext[k]; m.normals[i * 3 + k] = nor[i * 4 + k] / 127; }
      if (d.uv !== undefined) m.uvs = new Float32Array(buf.slice(d.uv, d.uv + d.nv * 8));
    }
    if (d.kind === "static" || d.kind === "cloth") standing((i) => [d.lo[0] + (pos[i * 4] / 65535) * d.ext[0], d.lo[1] + (pos[i * 4 + 1] / 65535) * d.ext[1], d.lo[2] + (pos[i * 4 + 2] / 65535) * d.ext[2]], idx, this.stands);
    this.meshes.push(m);
    if (d.sheet) m.light = picture(gl, await lib.assets.image(`${dir}/${d.sheet}.webp`), { aniso: 4 });
    if (d.sheet2) { m.light2 = picture(gl, await lib.assets.image(`${dir}/${d.sheet2}.webp`), { aniso: 4 }); m.top2 = d.top2; }
  }
  private strands(gl: GL, name: string, h: HairDef, buf: ArrayBuffer): Hair {
    const total = h.n * h.k, w = 1024, H = Math.ceil(total / w), d = new Uint16Array(w * H * 4);
    d.set(new Uint16Array(buf, h.pts, total * 4));
    const pts = table(gl, w, H, gl.RGBA16UI, gl.RGBA_INTEGER, gl.UNSIGNED_SHORT, d);
    let shut = pts;
    if (h.shut !== undefined) { const e = new Uint16Array(w * H * 4); e.set(new Uint16Array(buf, h.shut, total * 4)); shut = table(gl, w, H, gl.RGBA16UI, gl.RGBA_INTEGER, gl.UNSIGNED_SHORT, e); }
    const LH = Math.ceil(h.n / w), l = new Uint8Array(w * LH * 4), src = new Uint8Array(buf, h.light, h.n * 3);
    for (let i = 0; i < h.n; i++) { l[i * 4] = src[i * 3]; l[i * 4 + 1] = src[i * 3 + 1]; l[i * 4 + 2] = src[i * 3 + 2]; l[i * 4 + 3] = 255; }
    return { vao: gl.createVertexArray()!, pts, shut, light: table(gl, w, LH, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, l), w, def: h, name };
  }
}
