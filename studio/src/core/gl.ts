/** A thin layer over WebGL2: programs, textures and targets. No dependency. */
export type GL = WebGL2RenderingContext;
export type Pixels = { width: number; height: number; data?: Uint8Array | Uint8ClampedArray } | ImageBitmap | HTMLCanvasElement;

export class Program {
  readonly p: WebGLProgram;
  private readonly at = new Map<string, WebGLUniformLocation | null>();
  private readonly gl: GL;
  private unit = 0;
  constructor(gl: GL, vert: string, frag: string, defines: string[] = []) {
    this.gl = gl;
    const head = `#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2D;\nprecision highp sampler2DShadow;\n${defines.map((d) => `#define ${d}\n`).join("")}`;
    const make = (type: number, src: string): WebGLShader => {
      const s = gl.createShader(type)!;
      gl.shaderSource(s, head + src);
      gl.compileShader(s);
      return s;
    };
    const p = (this.p = gl.createProgram()!), v = make(gl.VERTEX_SHADER, vert), f = make(gl.FRAGMENT_SHADER, frag);
    gl.attachShader(p, v);
    gl.attachShader(p, f);
    ["aPos", "aNor", "aUv", "aLm", "aM0", "aM1", "aM2"].forEach((a, i) => gl.bindAttribLocation(p, i, a));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) {
      const log = [gl.getShaderInfoLog(v), gl.getShaderInfoLog(f), gl.getProgramInfoLog(p)].filter(Boolean).join("\n");
      const line = Number(/0:(\d+)/.exec(log)?.[1] ?? 0);
      throw new Error(`${log}\n${(head + frag).split("\n").slice(Math.max(0, line - 4), line + 2).join("\n")}`);
    }
    gl.deleteShader(v);
    gl.deleteShader(f);
  }
  use(): this { this.gl.useProgram(this.p); this.unit = 0; return this; }
  loc(n: string): WebGLUniformLocation | null {
    let l = this.at.get(n);
    if (l === undefined) this.at.set(n, (l = this.gl.getUniformLocation(this.p, n)));
    return l;
  }
  f(n: string, ...v: number[]): this {
    const g = this.gl, l = this.loc(n);
    if (l === null) return this;
    if (v.length === 1) g.uniform1f(l, v[0]);
    else if (v.length === 2) g.uniform2f(l, v[0], v[1]);
    else if (v.length === 3) g.uniform3f(l, v[0], v[1], v[2]);
    else g.uniform4f(l, v[0], v[1], v[2], v[3]);
    return this;
  }
  i(n: string, v: number): this { const l = this.loc(n); if (l !== null) this.gl.uniform1i(l, v); return this; }
  m(n: string, v: Float32Array): this { const l = this.loc(n); if (l !== null) this.gl.uniformMatrix4fv(l, false, v); return this; }
  v3(n: string, v: Float32Array): this { const l = this.loc(n); if (l !== null) this.gl.uniform3fv(l, v); return this; }
  v4(n: string, v: Float32Array): this { const l = this.loc(n); if (l !== null) this.gl.uniform4fv(l, v); return this; }
  tex(n: string, t: WebGLTexture | null, kind: number = this.gl.TEXTURE_2D): this {
    const l = this.loc(n), g = this.gl;
    if (l === null) return this;
    g.activeTexture(g.TEXTURE0 + this.unit);
    g.bindTexture(kind, t);
    g.uniform1i(l, this.unit++);
    return this;
  }
}

/** A picture on the card: mip-mapped, wrapped or held at its edges. */
export function picture(gl: GL, src: Pixels, o: { wrap?: boolean; srgb?: boolean; mips?: boolean; aniso?: number } = {}): WebGLTexture {
  const t = gl.createTexture()!, inner = o.srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8;
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, 0);
  const d = (src as { data?: Uint8Array }).data;
  if (d && ArrayBuffer.isView(d)) gl.texImage2D(gl.TEXTURE_2D, 0, inner, src.width as number, src.height as number, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(d.buffer, d.byteOffset, d.byteLength));
  else gl.texImage2D(gl.TEXTURE_2D, 0, inner, gl.RGBA, gl.UNSIGNED_BYTE, src as TexImageSource);
  const w = o.wrap ? gl.REPEAT : gl.CLAMP_TO_EDGE;
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, w);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, w);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  if (o.mips === false) gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  else {
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    const e = gl.getExtension("EXT_texture_filter_anisotropic");
    if (e && (o.aniso ?? 4) > 1) gl.texParameterf(gl.TEXTURE_2D, e.TEXTURE_MAX_ANISOTROPY_EXT, o.aniso ?? 4);
  }
  return t;
}

/** Numbers on the card, read with texelFetch. */
export function table(gl: GL, w: number, h: number, inner: number, fmt: number, type: number, d: ArrayBufferView | null): WebGLTexture {
  const t = gl.createTexture()!;
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, 0);
  gl.texImage2D(gl.TEXTURE_2D, 0, inner, w, h, 0, fmt, type, d);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  return t;
}

export interface Target { fb: WebGLFramebuffer; tex: WebGLTexture; w: number; h: number; free(): void }
/** A picture to draw into (half-float where the card can). */
export function target(gl: GL, w: number, h: number, inner: number, fmt: number, type: number): Target {
  const tex = table(gl, w, h, inner, fmt, type, null), fb = gl.createFramebuffer()!;
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  return { fb, tex, w, h, free: () => { gl.deleteTexture(tex); gl.deleteFramebuffer(fb); } };
}
