/** Draws the scenes: baked rooms and people, moving hands and needles over them with their shadow, then the camera. */
import { type GL, Program, target, type Target } from "./gl.ts";
import * as S from "./shaders.ts";
import { type Env, Library, type MatDef, type Mesh, Scene } from "./scene.ts";
import { TONGUE, type TongueState } from "../tongue/surface.ts";
import { LUT, lut, type Lamp } from "../tongue/spectra.ts";
import { add, identity, lookAt, type M4, ortho, perspective, times, type V3, sub, unit, len, invert } from "./math.ts";

export interface Look { tint?: V3; rough?: number; metal?: number; emit?: V3; coat?: number; tile?: string; sheen?: number; picture?: WebGLTexture | null; glow?: number; skin?: string }
/** Something placed by the program: a needle, a finger, a scale pan. */
export interface Prop { geo: Geo; model: M4; look: Look; hidden?: boolean; shadow?: boolean }
export interface Geo { vao: WebGLVertexArrayObject; count: number; lo: V3; ext: V3; type: number; /** Its places and facings, kept for a shape that changes. */ live?: WebGLBuffer[] }
export interface Shape { pos: number[] | Float32Array; nor: number[] | Float32Array; uv?: number[] | Float32Array; idx: number[] | Uint32Array }
export interface Cam { eye: V3; at: V3; fov: number; near: number; far: number; focus?: number; aperture?: number }
export interface Person { breath: number; blink: number; speak: number; gaze: V3; pupil: number; turn: number }

const ID = identity();

export class Renderer {
  readonly gl: GL; readonly lib: Library;
  scenes: Scene[] = []; props: Prop[] = [];
  cam: Cam = { eye: [0, -2, 1.5], at: [0, 0, 1], fov: 0.7, near: 0.05, far: 20 };
  person: Person = { breath: 0, blink: 0, speak: 0, gaze: [0, -1, 0], pupil: 0.32, turn: 0 };
  exposure = 1; wb: V3 = [1, 1, 1]; bloom = 0.05; vignette = 0.35; sharpen = 0.35;
  /** Coloured light swapped in for the room's own (the kiosk, the standard ring light). */
  envGain = 1;
  press: { at: V3; radius: number; dir: V3; depth: number; /** Half the line pressed along, when several fingers press. */ line?: V3 } = { at: [0, 0, 0], radius: 0.02, dir: [0, 0, -1], depth: 0 };
  marks: { at: V3; r: number; c: V3; a: number }[] = [];
  lamp: { at: V3; dir: V3; colour: V3; power: number } = { at: [0, 0, 2], dir: [0, 0, -1], colour: [1, 1, 1], power: 0 };
  shadow = { at: [0, 0, 0.8] as V3, from: [0.25, -0.1, 1] as V3, size: 0.6 };
  /** The tongue on show, and the lamp whose table colours it. */
  tongue: TongueState | null = null; tongueLamp: Lamp = "daylight"; private readonly luts = new Map<Lamp, WebGLTexture>();
  /** Draw the bones: 0 not, 1 through the skin. */
  xray = 0;
  scale = 1; w = 2; h = 2; stats = { draws: 0, tris: 0 };
  private readonly pr: Record<string, Program> = {};
  private msaa: { fb: WebGLFramebuffer; rb: WebGLRenderbuffer; db: WebGLRenderbuffer } | null = null;
  private hdr: Target | null = null; private depth: WebGLTexture | null = null; private chain: Target[] = []; private ups: Target[] = [];
  private readonly sh: { fb: WebGLFramebuffer; tex: WebGLTexture };
  private readonly empty: WebGLVertexArrayObject; private readonly white: WebGLTexture;
  private readonly fmt: [number, number, number];
  samples = 4;

  constructor(gl: GL, lib: Library) {
    this.gl = gl; this.lib = lib;
    const hf = gl.getExtension("EXT_color_buffer_float") || gl.getExtension("EXT_color_buffer_half_float");
    this.fmt = hf ? [gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT] : [gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE];
    const mk = (n: string, v: string, f: string, d: string[] = []): void => { this.pr[n] = new Program(gl, v, f, d); };
    mk("thing", S.VERT, S.FRAG); mk("skin", S.VERT, S.FRAG, ["SKIN"]); mk("eye", S.VERT, S.EYE); mk("tongue", S.VERT, TONGUE); mk("hair", S.HAIR_V, S.HAIR_F); mk("glass", S.VERT, S.GLASS); mk("cast", S.VERT, S.DEPTH_F);
    mk("down", S.SCREEN_V, S.DOWN_F); mk("up", S.SCREEN_V, S.UP_F); mk("final", S.SCREEN_V, S.FINAL_F);
    this.empty = gl.createVertexArray()!;
    this.white = gl.createTexture()!;
    gl.bindTexture(gl.TEXTURE_2D, this.white);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 255, 255, 255]));
    const tex = gl.createTexture()!, fb = gl.createFramebuffer()!;
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, 1024, 1024, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, tex, 0);
    gl.drawBuffers([gl.NONE]);
    this.sh = { fb, tex };
  }

  geo(s: Shape): Geo {
    const gl = this.gl, vao = gl.createVertexArray()!;
    gl.bindVertexArray(vao);
    const live: WebGLBuffer[] = [], put = (at: number, d: ArrayLike<number>, n: number): void => { const b = gl.createBuffer()!; live.push(b); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d instanceof Float32Array ? d : new Float32Array(d as number[]), gl.STATIC_DRAW); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, n, gl.FLOAT, false, 0, 0); };
    put(0, s.pos, 3); put(1, s.nor, 3);
    if (s.uv) put(2, s.uv, 2);
    const idx = s.idx instanceof Uint32Array ? s.idx : new Uint32Array(s.idx as number[]);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    return { vao, count: idx.length, lo: [0, 0, 0], ext: [1, 1, 1], type: gl.UNSIGNED_INT, live };
  }
  /** New places and facings for a shape made here, as many as it has. */
  reshape(g: Geo, pos: Float32Array, nor: Float32Array, uv?: Float32Array): void { const gl = this.gl; [pos, nor, uv].forEach((d, i) => { if (!d) return; gl.bindBuffer(gl.ARRAY_BUFFER, g.live![i]); gl.bufferSubData(gl.ARRAY_BUFFER, 0, d); }); }

  resize(w: number, h: number): void {
    w = Math.max(2, Math.round(w)); h = Math.max(2, Math.round(h));
    if (w === this.w && h === this.h && this.hdr) return;
    this.w = w; this.h = h;
    const gl = this.gl;
    if (this.msaa) { gl.deleteFramebuffer(this.msaa.fb); gl.deleteRenderbuffer(this.msaa.rb); gl.deleteRenderbuffer(this.msaa.db); }
    this.hdr?.free(); this.chain.forEach((t) => t.free()); this.ups.forEach((t) => t.free()); this.chain = []; this.ups = [];
    if (this.depth) gl.deleteTexture(this.depth);
    const n = Math.min(this.samples, gl.getParameter(gl.MAX_SAMPLES) as number), fb = gl.createFramebuffer()!, rb = gl.createRenderbuffer()!, db = gl.createRenderbuffer()!;
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.bindRenderbuffer(gl.RENDERBUFFER, rb);
    gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, this.fmt[0], w, h);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, rb);
    gl.bindRenderbuffer(gl.RENDERBUFFER, db);
    gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.DEPTH_COMPONENT24, w, h);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, db);
    this.msaa = { fb, rb, db };
    this.hdr = target(gl, w, h, ...this.fmt);
    this.depth = gl.createTexture()!;
    gl.bindTexture(gl.TEXTURE_2D, this.depth);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, w, h, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.hdr.fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.depth, 0);
    for (let i = 1; i <= 5; i++) { const a = Math.max(2, w >> i), b = Math.max(2, h >> i); this.chain.push(target(gl, a, b, ...this.fmt)); if (i < 5) this.ups.push(target(gl, a, b, ...this.fmt)); }
  }

  get env(): Env { return this.scenes.find((s) => s.env)!.env!; }
  proj(): M4 { return perspective(this.cam.fov, this.w / this.h, this.cam.near, this.cam.far); }
  vp(): M4 { return times(this.proj(), lookAt(this.cam.eye, this.cam.at)); }
  /** The line from the eye through a point of the picture (0..1, from the top left). */
  ray(x: number, y: number): { from: V3; dir: V3 } {
    const i = invert(this.vp()), un = (z: number): V3 => { const a = x * 2 - 1, b = 1 - y * 2, w = i[3] * a + i[7] * b + i[11] * z + i[15]; return [(i[0] * a + i[4] * b + i[8] * z + i[12]) / w, (i[1] * a + i[5] * b + i[9] * z + i[13]) / w, (i[2] * a + i[6] * b + i[10] * z + i[14]) / w]; };
    const a = un(-1), b = un(1);
    return { from: this.cam.eye, dir: unit(sub(b, a)) };
  }
  /** Where a place in the room is in the picture (0..1), and how far off. */
  project(p: V3): { x: number; y: number; z: number } {
    const m = this.vp(), w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
    return { x: ((m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w) * 0.5 + 0.5, y: 0.5 - ((m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w) * 0.5, z: w };
  }

  private room(p: Program): Program {
    const e = this.env;
    return p.tex("uEnv", e.tex).f("uEnvTop", e.top).f("uEnvK", this.envGain).f("uEnvAt", ...e.at).f("uBox0", ...e.box[0]).f("uBox1", ...e.box[1]).v3("uSH[0]", e.sh).f("uEye", ...this.cam.eye);
  }
  /** The head's turn on the neck, for what belongs to one person; nothing for the rest. */
  private twist(p: Program, sc: Scene | null): Program { const m = sc?.meta.marks?.neck01 as V3 | undefined, a = m ? this.person.turn : 0; return p.f("uTwist", a, m?.[0] ?? 0, (m?.[1] ?? 0) - 0.012, (m?.[2] ?? 0) - 0.004).f("uTwistH", 0.062); }
  private readonly tileOf = (n: string, k: string): WebGLTexture | null => this.lib.ready.get(`${n}_${k}.webp`) ?? null;

  draw(time: number): void {
    const gl = this.gl, vp = this.vp();
    this.stats.draws = this.stats.tris = 0;
    // ---- the shadow of what moves
    const casts = this.props.filter((q) => !q.hidden && q.shadow !== false), s = this.shadow, l = len(s.from);
    const svp = times(ortho(s.size, s.size, 0.02, 1.6), lookAt([s.at[0] + (s.from[0] / l) * 0.8, s.at[1] + (s.from[1] / l) * 0.8, s.at[2] + (s.from[2] / l) * 0.8], s.at, [0, 1, 0.01]));
    if (casts.length) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.sh.fb);
      gl.viewport(0, 0, 1024, 1024);
      gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.depthFunc(gl.LEQUAL); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      const p = this.pr.cast.use().m("uVP", svp).m("uShadowVP", svp).f("uMorph", 0, 0, 0, 0);
      for (const q of casts) { p.m("uModel", q.model).f("uLo", ...q.geo.lo).f("uExt", ...q.geo.ext); gl.bindVertexArray(q.geo.vao); gl.drawElements(gl.TRIANGLES, q.geo.count, q.geo.type, 0); }
    }
    // ---- the picture
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.msaa!.fb);
    gl.viewport(0, 0, this.w, this.h);
    gl.clearColor(0.03, 0.03, 0.032, 1); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.depthFunc(gl.LEQUAL); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const setup = (n: string): Program => {
      const p = this.room(this.pr[n].use()).m("uVP", vp).m("uShadowVP", svp).tex("uShadow", this.sh.tex).f("uShadowOn", casts.length ? 1 : 0);
      return p.f("uLamp", ...this.lamp.at, this.lamp.power).f("uLampC", ...this.lamp.colour).f("uLampN", ...this.lamp.dir);
    };
    let p = setup("thing");
    const base = (p as unknown as { unit: number }).unit;
    const mat = (d: Look & MatDef, pic: WebGLTexture | null): void => {
      (p as unknown as { unit: number }).unit = base;
      const a = d.tile ? this.tileOf(`tiles/${d.tile}`, "col") : pic, r = d.tile ? this.tileOf(`tiles/${d.tile}`, "rel") : null;
      p.f("uTint", ...(d.tint ?? [1, 1, 1])).f("uRough", d.rough ?? (r ? -1 : 0.5)).f("uMetal", d.metal ?? 0).f("uSheen", d.sheen ?? 0).f("uCoat", d.coat ?? 0).f("uEmit", ...(d.emit ?? [0, 0, 0]));
      p.f("uHasAlb", a ? 1 : 0).f("uHasRel", r ? 1 : 0).tex("uAlb", a ?? this.white).tex("uRel", r ?? this.white);
    };
    for (const sc of this.scenes) for (const m of sc.meshes) {
      if (m.hidden || m.kind === "skin" || m.kind === "tongue" || m.kind === "deep" || m.kind === "glass" || m.kind === "tear") continue;
      if (m.kind === "wall" && this.cam.eye[1] < m.lo[1] + m.ext[1] + 0.02) continue; // the wall behind the visitor, met only from inside
      const fixed = m.kind === "static" || m.kind === "wall"; this.twist(p, fixed || m.kind === "cloth" ? null : sc);
      p.m("uModel", ID).f("uLo", ...m.lo).f("uExt", ...m.ext).f("uMorph", this.person.breath * m.morph[0], this.person.blink * m.morph[1], this.person.speak * m.morph[2], 0).f("uBoxed", fixed ? 1 : 0);
      gl.bindVertexArray(m.vao);
      for (const g of m.groups) {
        const d = sc.mats[g.mat] ?? (m.kind === "mouth" ? { tint: (this.tongue ? [0.055, 0.008, 0.007] : [0.30, 0.05, 0.045]) as V3, rough: 0.35 } : {});
        mat(d, d.picture ? this.lib.ready.get(`prints/${d.picture}.webp`) ?? null : null);
        p.tex("uLight", m.light ?? this.white).f("uTop", m.top).f("uHasLm", m.lit ? 3 : m.light ? 1 : 0);
        gl.drawElements(gl.TRIANGLES, g.count, m.type, g.start * (m.type === gl.UNSIGNED_INT ? 4 : 2));
        this.stats.draws++; this.stats.tris += g.count / 3;
      }
    }
    this.twist(p.f("uHasLm", 0).f("uBoxed", 0).f("uMorph", 0, 0, 0, 0), null);
    for (const q of this.props) {
      if (q.hidden || q.look.skin) continue;
      p.m("uModel", q.model).f("uLo", ...q.geo.lo).f("uExt", ...q.geo.ext);
      mat(q.look as Look & MatDef, q.look.picture ?? null);
      gl.bindVertexArray(q.geo.vao);
      gl.drawElements(gl.TRIANGLES, q.geo.count, q.geo.type, 0);
      this.stats.draws++; this.stats.tris += q.geo.count / 3;
    }
    // ---- the bones, when he is looked through
    if (this.xray > 0) {
      p = setup("thing"); p.f("uHasLm", 0).f("uBoxed", 0).f("uMorph", 0, 0, 0, 0).m("uModel", ID);
      for (const sc of this.scenes) for (const m of sc.meshes) if (m.kind === "deep" && !m.hidden) {
        p.f("uLo", ...m.lo).f("uExt", ...m.ext); mat(sc.mats[m.groups[0].mat] ?? {}, null);
        gl.bindVertexArray(m.vao); gl.drawElements(gl.TRIANGLES, m.count, m.type, 0); this.stats.draws++; this.stats.tris += m.count / 3;
      }
      gl.enable(gl.CULL_FACE);
      gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE);
    }
    // ---- skin
    p = setup("skin");
    const mk = new Float32Array(64), mc = new Float32Array(64), n = Math.min(16, this.marks.length);
    this.marks.slice(0, 16).forEach((m, i) => { mk.set([...m.at, m.r], i * 4); mc.set([...m.c, m.a], i * 4); });
    p.i("uMarkN", n).v4("uMarks[0]", mk).v4("uMarkC[0]", mc).f("uPress", ...this.press.at, this.press.radius).f("uPressN", ...this.press.dir, this.press.depth).f("uPressA", ...(this.press.line ?? [0, 0, 0])).m("uModel", ID).f("uSee", this.xray);
    const b2 = (p as unknown as { unit: number }).unit;
    // looked through, his far side closes the view behind the bones, then his near side lies over them like glass
    for (const see of this.xray > 0 ? [-1, this.xray] : [0]) for (const sc of this.scenes) for (const m of sc.meshes) {
      if (m.hidden || m.kind !== "skin") continue;
      if (see) { p.f("uSee", see); gl.cullFace(see < 0 ? gl.FRONT : gl.BACK); if (see < 0) { gl.disable(gl.BLEND); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(0, -30000); gl.depthMask(false); } else { gl.depthMask(true); gl.enable(gl.BLEND); gl.disable(gl.POLYGON_OFFSET_FILL); } } // ahead of the pillow he sinks into
      this.twist(p, sc);
      const dir = sc.dir, f = `${dir}/${sc.meta.skin[m.name]}`;
      (p as unknown as { unit: number }).unit = b2;
      p.tex("uAlb", this.tileOf(f, "col") ?? this.white).tex("uRel", this.tileOf(f, "rel") ?? this.white).tex("uMicro", this.tileOf("tiles/leather", "rel") ?? this.white).tex("uLight", (this.tongue?.under ? m.light2 : null) ?? m.light ?? this.white);
      p.f("uGlow", m.name === "head" ? 15 : m.name === "nape" ? 26 : 22).f("uMicroK", m.name === "head" ? 0.12 : 0.34).f("uTop", (this.tongue?.under ? m.top2 : 0) || m.top).f("uHasLm", m.light ? 1 : 0).f("uLo", ...m.lo).f("uExt", ...m.ext).f("uMorph", this.person.breath * m.morph[0], this.person.blink * m.morph[1], this.person.speak * m.morph[2], 0);
      gl.bindVertexArray(m.vao);
      gl.drawElements(gl.TRIANGLES, m.count, m.type, 0);
      this.stats.draws++; this.stats.tris += m.count / 3;
    }
    if (this.xray > 0) { gl.disable(gl.BLEND); gl.cullFace(gl.BACK); gl.disable(gl.CULL_FACE); }
    this.twist(p, null);
    p.f("uSee", 0).i("uMarkN", 0).f("uPress", 0, 0, 0, 1).f("uPressN", 0, 0, -1, 0).f("uPressA", 0, 0, 0).f("uMorph", 0, 0, 0, 0).f("uGlow", 20).f("uMicroK", 0.34);
    for (const q of this.props) {
      if (q.hidden || !q.look.skin) continue;
      (p as unknown as { unit: number }).unit = b2;
      p.tex("uAlb", this.tileOf(q.look.skin, "col") ?? this.white).tex("uRel", this.tileOf(q.look.skin, "rel") ?? this.white).tex("uMicro", this.tileOf("tiles/leather", "rel") ?? this.white).tex("uLight", this.white);
      p.f("uTop", 1).f("uHasLm", 2).m("uModel", q.model).f("uLo", ...q.geo.lo).f("uExt", ...q.geo.ext);
      gl.bindVertexArray(q.geo.vao); gl.drawElements(gl.TRIANGLES, q.geo.count, q.geo.type, 0); this.stats.draws++; this.stats.tris += q.geo.count / 3;
    }
    // ---- the tongue
    if (this.tongue) {
      const t = this.tongue, colours = this.table(this.tongueLamp); // made before anything is bound
      p = this.room(this.pr.tongue.use()).m("uVP", vp).m("uShadowVP", svp).m("uModel", ID).f("uPress", 0, 0, 0, 0).f("uLamp", ...this.lamp.at, this.lamp.power).f("uLampC", ...this.lamp.colour).f("uLampN", ...this.lamp.dir);
      p.f("uA", t.blood, t.edge, t.tip, t.wet).f("uB", t.coat, t.greasy, t.yellow, t.stain).f("uC2", t.teeth, t.veins, t.swell, (this.scenes.find((q) => q.meta.mouth)?.meta.mouth.long ?? [101, 62])[t.under ? 1 : 0]).i("uScrN", Math.min(6, t.scrape.length));
      const sc6 = new Float32Array(24); t.scrape.slice(-6).forEach((c, i) => sc6.set(c, i * 4)); p.v4("uScr[0]", sc6).tex("uLut", colours);
      const b4 = (p as unknown as { unit: number }).unit;
      for (const sc of this.scenes) for (const m of sc.meshes) if (m.kind === "tongue" && !m.hidden && (m.name === "under") === t.under) {
        (p as unknown as { unit: number }).unit = b4;
        p.tex("uLight", m.light ?? this.white).f("uTop", m.top).f("uUnder", t.under ? 1 : 0).f("uLo", ...m.lo).f("uExt", ...m.ext).f("uMorph", t.swell * m.morph[0], t.teeth * m.morph[1], this.person.speak * m.morph[2], 0);
        gl.bindVertexArray(m.vao); gl.drawElements(gl.TRIANGLES, m.count, m.type, 0); this.stats.draws++; this.stats.tris += m.count / 3;
      }
    }
    // ---- eyes
    const ball = (this.ball ??= this.geo(sphere(40, 28)));
    for (const sc of this.scenes) if (sc.meta.eyes) {
      const k = sc.meta.marks?.neck01 as V3 | undefined, a = k ? this.person.turn : 0, c: V3 = [k?.[0] ?? 0, (k?.[1] ?? 0) - 0.012, 0], put = (e: V3): V3 => add(c, spun(sub(e, c), a));
      p = this.room(this.pr.eye.use()).m("uVP", vp).m("uShadowVP", svp).f("uLo", 0, 0, 0).f("uExt", 1, 1, 1).f("uMorph", 0, 0, 0, 0).f("uGaze", ...spun(glance(spun(this.person.gaze, -a)), a)).f("uUp", 0, 0, 1).f("uIris", 0.0115, 0.0050, 0.0024).f("uPupil", this.person.pupil);
      gl.bindVertexArray(ball.vao);
      p.tex("uEyeLight", sc.eyeLight?.tex ?? this.white).f("uEyeTop", sc.eyeLight?.top ?? 0);
      for (const [i, e] of (sc.meta.eyes as { at: V3; r: number }[]).entries()) { const q = put(e.at); p.f("uHalf", i).f("uC", ...q).f("uR", e.r).m("uModel", new Float32Array([e.r, 0, 0, 0, 0, e.r, 0, 0, 0, 0, e.r, 0, ...q, 1])); gl.drawElements(gl.TRIANGLES, ball.count, ball.type, 0); this.stats.draws++; }
    }
    // ---- hair
    const any = this.scenes.some((q) => q.hair.length);
    if (any) {
      gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE);
      p = this.room(this.pr.hair.use()).m("uVP", vp).f("uPx", (2 * Math.tan(this.cam.fov / 2)) / this.h);
      const b3 = (p as unknown as { unit: number }).unit;
      for (const sc of this.scenes) for (const h of sc.hair) {
        (p as unknown as { unit: number }).unit = b3;
        const d = h.def, lid = h.name === "lash"; this.twist(p, h.name === "arm" ? null : sc);
        // far off, fewer and wider strands cover the same head: each never thinner than a picture element can show
        p.f("uSkull", ...(d.mid ?? [0, 0, 0])).f("uHasSkull", d.mid && h.name === "hair" ? 1 : 0);
        const mid: V3 = [d.lo[0] + d.ext[0] / 2, d.lo[1] + d.ext[1] / 2, d.lo[2] + d.ext[2] / 2], pxm = (len(sub(mid, this.cam.eye)) * 2 * Math.tan(this.cam.fov / 2)) / this.h;
        const wide = h.name === "hair" ? Math.min(7, Math.max(1, (pxm * 1.15) / (d.width * 1.35))) : 1, n = Math.ceil(d.n / wide);
        p.tex("uPts", h.pts).tex("uShutPts", h.shut).f("uClose", h.def.shut !== undefined ? this.person.blink : 0).tex("uRootLight", h.light).f("uLo", ...d.lo).f("uExt", ...d.ext).f("uWidth", d.width * (h.name === "hair" ? 1.35 * wide : h.name === "arm" ? 1 : 1.25)).f("uTopL", d.top).f("uGrey", d.grey).i("uK", d.k).i("uW", h.w).f("uCol", ...d.colour);
        if (h.name === "arm" && pxm > 0.0006) continue; // too fine to see from here
        gl.bindVertexArray(h.vao);
        if (lid && h.def.shut === undefined && this.person.blink > 0.4) continue;
        gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, d.k * 2, n);
        this.stats.draws++; this.stats.tris += n * (d.k - 1) * 2;
      }
      gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);
    }
    // ---- spectacles, and the wet line along the lids
    const clear = (m: Mesh): boolean => (m.kind === "glass" || m.kind === "tear") && !m.hidden;
    if (this.scenes.some((q) => q.meshes.some(clear))) {
      p = this.room(this.pr.glass.use()).m("uVP", vp).m("uShadowVP", svp).m("uModel", ID); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
      for (const tear of [1, 0]) for (const sc of this.scenes) for (const m of sc.meshes) if (clear(m) && (m.kind === "tear") === (tear === 1)) { this.twist(p, sc).f("uTear", tear).f("uMorph", 0, this.person.blink * m.morph[1], 0, 0).f("uLo", ...m.lo).f("uExt", ...m.ext); gl.bindVertexArray(m.vao); gl.drawElements(gl.TRIANGLES, m.count, m.type, 0); this.stats.draws++; }
      gl.disable(gl.BLEND); gl.depthMask(true);
    }
    // ---- the camera
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, this.msaa!.fb);
    gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.hdr!.fb);
    gl.blitFramebuffer(0, 0, this.w, this.h, 0, 0, this.w, this.h, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT, gl.NEAREST);
    gl.disable(gl.DEPTH_TEST); gl.depthMask(false);
    gl.bindVertexArray(this.empty);
    let from = this.hdr!;
    this.chain.forEach((t, i) => { gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, t.w, t.h); this.pr.down.use().tex("uT", from.tex).f("uE", 0.5 / from.w, 0.5 / from.h).f("uCut", i ? 0 : 0.0); gl.drawArrays(gl.TRIANGLES, 0, 3); from = t; });
    let up = this.chain[4];
    for (let i = 3; i >= 0; i--) { const t = this.ups[i]; gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, t.w, t.h); this.pr.up.use().tex("uT", up.tex).tex("uB", this.chain[i].tex).f("uE", 1 / up.w, 1 / up.h).f("uMix", 0.8); gl.drawArrays(gl.TRIANGLES, 0, 3); up = t; }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight);
    this.pr.final.use().tex("uT", this.hdr!.tex).tex("uB", up.tex).tex("uD", this.depth).f("uExp", this.exposure).f("uBloom", this.bloom * 0.3).f("uVig", this.vignette).f("uTime", time).f("uWB", ...this.wb).f("uE", 1 / this.w, 1 / this.h).f("uSharp", this.sharpen).f("uClip", this.cam.near, this.cam.far).f("uFocus", this.cam.focus ?? 1).f("uAper", (this.cam.aperture ?? 0) * this.h);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.bindVertexArray(null);
    gl.depthMask(true);
  }
  private ball: Geo | null = null;
  private table(l: Lamp): WebGLTexture {
    let t = this.luts.get(l);
    if (!t) { const gl = this.gl; t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, 0); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, LUT.blood * LUT.yellow, LUT.coat, 0, gl.RGBA, gl.UNSIGNED_BYTE, lut(l)); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); this.luts.set(l, t); }
    return t;
  }
}

/** Eyes turn only so far in the head before it follows, and at rest the lower lid just meets the iris: the look eased to a limit, for someone who faces -y. */
function glance(g: V3): V3 { const h = Math.hypot(g[0], g[1]), a = 0.30 * Math.tanh(Math.atan2(g[0], -g[1]) / 0.30), b = 0.05 * Math.tanh(Math.atan2(g[2], h) / 0.09) - 0.045; return [Math.sin(a) * Math.cos(b), -Math.cos(a) * Math.cos(b), Math.sin(b)]; }

/** Turned about the upright. */
const spun = (v: V3, a: number): V3 => [v[0] * Math.cos(a) - v[1] * Math.sin(a), v[0] * Math.sin(a) + v[1] * Math.cos(a), v[2]];

export function sphere(nu: number, nv: number): Shape {
  const pos: number[] = [], idx: number[] = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const a = (i / nu) * Math.PI * 2, b = (j / nv) * Math.PI; pos.push(Math.cos(a) * Math.sin(b), Math.sin(a) * Math.sin(b), Math.cos(b)); }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + nu + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
  return { pos, nor: pos, idx };
}
export type { Mesh };
