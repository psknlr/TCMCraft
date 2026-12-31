import { createRequire } from "node:module";
import fs from "node:fs";
import { deflateSync, crc32 } from "node:zlib";
const n = createRequire(import.meta.url)(process.env.SC_GL ?? "/tmp/sc-gl/gl.node");
const lib = fs.readFileSync("/opt/node22/lib/node_modules/typescript/lib/lib.dom.d.ts", "utf8");
const K = {}; for (const m of lib.matchAll(/readonly ([A-Z][A-Z0-9_]+): (0x[0-9A-Fa-f]+|\d+);/g)) K[m[1]] ??= Number(m[2]);
const S = { attachShader:"ii",bindAttribLocation:0,bindBuffer:"ii",bindBufferBase:"iii",bindFramebuffer:0,bindRenderbuffer:"ii",bindTexture:"ii",bindVertexArray:"i",activeTexture:"i",blendColor:"ffff",blendEquation:"i",blendEquationSeparate:"ii",blendFunc:"ii",blendFuncSeparate:"iiii",blitFramebuffer:"iiiiiiiiii",clear:"i",clearColor:"ffff",clearStencil:"i",colorMask:"iiii",compileShader:"i",copyTexSubImage2D:"iiiiiiii",cullFace:"i",deleteProgram:"i",deleteShader:"i",depthFunc:"i",depthMask:"i",detachShader:"ii",disable:"i",disableVertexAttribArray:"i",drawArrays:"iii",drawArraysInstanced:"iiii",drawElements:"iiip",drawElementsInstanced:"iiipi",enable:"i",enableVertexAttribArray:"i",finish:"",flush:"",framebufferRenderbuffer:"iiii",framebufferTexture2D:"iiiii",framebufferTextureLayer:"iiiii",frontFace:"i",generateMipmap:"i",lineWidth:"f",linkProgram:"i",pixelStorei:0,polygonOffset:"ff",readBuffer:"i",renderbufferStorage:"iiii",renderbufferStorageMultisample:"iiiii",scissor:"iiii",stencilFunc:"iii",stencilFuncSeparate:"iiii",stencilMask:"i",stencilMaskSeparate:"ii",stencilOp:"iii",stencilOpSeparate:"iiii",texParameterf:"iif",texParameteri:"iii",texStorage2D:"iiiii",texStorage3D:"iiiiii",uniform1i:"ii",uniform1f:"if",uniform2f:"iff",uniform3f:"ifff",uniform4f:"iffff",uniform1ui:"ii",uniform2i:"iii",uniform3i:"iiii",uniform4i:"iiiii",uniformBlockBinding:"iii",useProgram:"i",validateProgram:"i",vertexAttrib1f:"if",vertexAttrib2f:"iff",vertexAttrib3f:"ifff",vertexAttrib4f:"iffff",vertexAttribDivisor:"ii",vertexAttribIPointer:"iiiip",vertexAttribPointer:"iiiiip",viewport:"iiii" };
class H { constructor(id) { this.id = id; } }
const raw0 = n.call; n.call = (f, s, ...a) => raw0(f, s, ...a.map((x) => (x instanceof H ? x.id : x)));
export function makeContext(w, h) {
  n.init();
  const c = {}, fn = (s) => (c[s] ??= n.proc(s)), gl = { ...K, drawingBufferWidth: w, drawingBufferHeight: h, drawingBufferColorSpace: "srgb" };
  for (const [k, s] of Object.entries(S)) if (typeof s === "string") { let q; const nm = "gl" + k[0].toUpperCase() + k.slice(1), un = /^uniform\d/.test(k); gl[k] = (...a) => { if (un && a[0] === null) return; return n.call((q ??= fn(nm)), s, ...a.map((x) => x ?? 0)); }; }
  const gen = (f) => () => { const a = new Uint32Array(1); n.call(fn(f), "ip", 1, a); return new H(a[0]); }, del = (f) => (x) => { if (x) n.call(fn(f), "ip", 1, new Uint32Array([x.id])); };
  for (const k of ["Buffer", "Texture", "Framebuffer", "Renderbuffer", "VertexArray"]) (gl["create" + k] = gen(`glGen${k}s`)), (gl["delete" + k] = del(`glDelete${k}s`));
  gl.createShader = (t) => new H(n.call(fn("glCreateShader"), "i", t)); gl.createProgram = () => new H(n.call(fn("glCreateProgram"), ""));
  gl.shaderSource = (s, t) => n.source(fn("glShaderSource"), s.id, t);
  const log = (f) => (o) => { const b = new Uint8Array(16384), l = new Int32Array(1); n.call(fn(f), "iipp", o, 16384, l, b); return Buffer.from(b.buffer, 0, l[0]).toString(); };
  const get = (f, bool) => (o, p) => { const a = new Int32Array(1); n.call(fn(f), "iip", o, p, a); return bool.includes(p) ? !!a[0] : a[0]; };
  gl.getShaderInfoLog = log("glGetShaderInfoLog"); gl.getProgramInfoLog = log("glGetProgramInfoLog");
  gl.getShaderParameter = get("glGetShaderiv", [K.COMPILE_STATUS, K.DELETE_STATUS]); gl.getProgramParameter = get("glGetProgramiv", [K.LINK_STATUS, K.DELETE_STATUS, K.VALIDATE_STATUS]);
  gl.getShaderPrecisionFormat = () => ({ precision: 23, rangeMin: 127, rangeMax: 127 });
  const act = (f) => (p, i) => { const l = new Int32Array(1), z = new Int32Array(1), t = new Int32Array(1), b = new Uint8Array(512); n.call(fn(f), "iiipppp", p, i, 512, l, z, t, b); return { name: Buffer.from(b.buffer, 0, l[0]).toString(), size: z[0], type: t[0] }; };
  gl.getActiveUniform = act("glGetActiveUniform"); gl.getActiveAttrib = act("glGetActiveAttrib");
  gl.getUniformLocation = (p, s) => { const r = n.call(fn("glGetUniformLocation"), "is", p, s); return r < 0 ? null : r; };
  gl.getAttribLocation = (p, s) => n.call(fn("glGetAttribLocation"), "is", p, s); gl.bindAttribLocation = (p, i, s) => n.call(fn("glBindAttribLocation"), "iis", p, i, s);
  gl.getUniformBlockIndex = (p, s) => n.call(fn("glGetUniformBlockIndex"), "is", p, s);
  gl.bufferData = (t, d, u) => typeof d === "number" ? n.call(fn("glBufferData"), "iipi", t, d, 0, u) : n.call(fn("glBufferData"), "iipi", t, d.byteLength, d, u);
  gl.bufferSubData = (t, o, d, so = 0, len = 0) => { const v = so || len ? d.subarray(so, len ? so + len : undefined) : d; n.call(fn("glBufferSubData"), "iiip", t, o, v.byteLength, v); };
  // sources that are canvases or images: their pixels, turned over when asked to
  let flip = false, premul = false;
  gl.pixelStorei = (p, v) => { if (p === K.UNPACK_FLIP_Y_WEBGL) flip = !!v; else if (p === K.UNPACK_PREMULTIPLY_ALPHA_WEBGL) premul = !!v; else if (p === K.UNPACK_COLORSPACE_CONVERSION_WEBGL) return; else n.call(fn("glPixelStorei"), "ii", p, typeof v === "number" ? v : +v); };
  const px = (src) => { if (!src || ArrayBuffer.isView(src) || typeof src === "number") return null; const d = src.data && typeof src.data !== "function" ? src.data : src.getContext("2d").getImageData(0, 0, src.width, src.height).data; const W = src.width, H = src.height; let o = new Uint8Array(d.buffer, d.byteOffset, W * H * 4); if (flip) { const f = new Uint8Array(W * H * 4); for (let y = 0; y < H; y++) f.set(o.subarray(y * W * 4, (y + 1) * W * 4), (H - 1 - y) * W * 4); o = f; } return { d: o, W, H }; };
  gl.texImage2D = (...a) => { if (a.length === 6) { const p = px(a[5]); return n.call(fn("glTexImage2D"), "iiiiiiiip", a[0], a[1], a[2], p.W, p.H, 0, K.RGBA, K.UNSIGNED_BYTE, p.d); } const p = px(a[8]); return n.call(fn("glTexImage2D"), "iiiiiiiip", ...a.slice(0, 8), p ? p.d : a[8] ?? 0); };
  gl.texSubImage2D = (...a) => { if (a.length === 7) { const p = px(a[6]); return n.call(fn("glTexSubImage2D"), "iiiiiiiip", a[0], a[1], a[2], a[3], p.W, p.H, K.RGBA, K.UNSIGNED_BYTE, p.d); } const p = px(a[8]); return n.call(fn("glTexSubImage2D"), "iiiiiiiip", ...a.slice(0, 8), p ? p.d : a[8] ?? 0); };
  gl.texImage3D = (...a) => n.call(fn("glTexImage3D"), "iiiiiiiiip", ...a.slice(0, 10).map((x) => x ?? 0)); gl.texSubImage3D = (...a) => n.call(fn("glTexSubImage3D"), "iiiiiiiiiip", ...a.slice(0, 11).map((x) => x ?? 0));
  for (const [k, cnt, F] of [["1f",1,Float32Array],["2f",2,Float32Array],["3f",3,Float32Array],["4f",4,Float32Array],["1i",1,Int32Array],["2i",2,Int32Array],["3i",3,Int32Array],["4i",4,Int32Array],["1ui",1,Uint32Array]]) gl[`uniform${k}v`] = (l, d) => l !== null && n.call(fn(`glUniform${k}v`), "iip", l, d.length / cnt, d instanceof F ? d : new F(d));
  for (const m of [2, 3, 4]) gl[`uniformMatrix${m}fv`] = (l, t, d) => l !== null && n.call(fn(`glUniformMatrix${m}fv`), "iiip", l, d.length / (m * m), t ? 1 : 0, d instanceof Float32Array ? d : new Float32Array(d));
  gl.clearDepth = (d) => n.call(fn("glClearDepthf"), "f", d); gl.depthRange = (a, b) => n.call(fn("glDepthRangef"), "ff", a, b);
  gl.drawBuffers = (l) => n.call(fn("glDrawBuffers"), "ip", l.length, new Uint32Array(l)); gl.invalidateFramebuffer = () => {};
  for (const k of ["Color:clearBufferfv", "Depth:clearBufferiv", "x:clearBufferuiv"]) { const f = k.split(":")[1]; gl[f] = (b, i, v) => n.call(fn("gl" + f[0].toUpperCase() + f.slice(1)), "iip", b, i, v); }
  gl.checkFramebufferStatus = (t) => n.call(fn("glCheckFramebufferStatus"), "i", t); gl.getError = () => n.call(fn("glGetError"), "");
  gl.fenceSync = () => 1; gl.clientWaitSync = () => K.CONDITION_SATISFIED; gl.deleteSync = () => {};
  const EXT = ["EXT_color_buffer_float", "EXT_color_buffer_half_float", "OES_texture_float_linear", "EXT_texture_filter_anisotropic"];
  gl.getSupportedExtensions = () => EXT; gl.getExtension = (x) => (EXT.includes(x) ? { TEXTURE_MAX_ANISOTROPY_EXT: 0x84fe, MAX_TEXTURE_MAX_ANISOTROPY_EXT: 0x84ff } : null);
  gl.getContextAttributes = () => ({ alpha: false, depth: true, stencil: true, antialias: false, premultipliedAlpha: true }); gl.isContextLost = () => false;
  gl.getParameter = (p) => { if (p === K.VERSION) return "WebGL 2.0"; if (p === K.SHADING_LANGUAGE_VERSION) return "WebGL GLSL ES 3.00"; if (p === K.VENDOR || p === K.RENDERER) return "Mesa"; const a = new Int32Array(4); n.call(fn("glGetIntegerv"), "ip", p, a); return p === K.VIEWPORT || p === K.SCISSOR_BOX ? a : a[0]; };
  gl.readPixels = (x, y, W, H, f, t, b) => n.call(fn("glReadPixels"), "iiiiiip", x, y, W, H, f, t, b);
  gl.getInternalformatParameter = () => new Int32Array([4]);
  const bind = (t, f) => n.call(fn("glBindFramebuffer"), "ii", t, f), tex = gl.createTexture(), rb = gl.createRenderbuffer(), fb = gl.createFramebuffer();
  n.call(fn("glEnable"), "i", 0x8642); n.call(fn("glEnable"), "i", 0x884f);
  gl.bindTexture(K.TEXTURE_2D, tex); gl.texStorage2D(K.TEXTURE_2D, 1, K.RGBA8, w, h); gl.bindRenderbuffer(K.RENDERBUFFER, rb); gl.renderbufferStorage(K.RENDERBUFFER, K.DEPTH24_STENCIL8, w, h);
  bind(K.FRAMEBUFFER, fb); gl.framebufferTexture2D(K.FRAMEBUFFER, K.COLOR_ATTACHMENT0, K.TEXTURE_2D, tex, 0); gl.framebufferRenderbuffer(K.FRAMEBUFFER, K.DEPTH_STENCIL_ATTACHMENT, K.RENDERBUFFER, rb); gl.bindTexture(K.TEXTURE_2D, 0);
  gl.bindFramebuffer = (t, f) => bind(t, f || fb);
  gl.still = (file) => { gl.finish(); bind(K.FRAMEBUFFER, fb); const b = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, K.RGBA, K.UNSIGNED_BYTE, b); if (file) fs.writeFileSync(file, png(b, w, h)); return b; };
  return gl;
}
export function png(b, w, h) {
  const raw = Buffer.alloc((w * 3 + 1) * h);
  for (let y = 0; y < h; y++) for (let x = 0, o = y * (w * 3 + 1) + 1, i = (h - 1 - y) * w * 4; x < w; x++, i += 4) (raw[o++] = b[i]), (raw[o++] = b[i + 1]), (raw[o++] = b[i + 2]);
  const chunk = (t, d) => { const c = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(8 + d.length + 4); o.writeUInt32BE(d.length, 0); c.copy(o, 4); o.writeUInt32BE(crc32(c) >>> 0, 8 + d.length); return o; };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", ih), chunk("IDAT", deflateSync(raw, { level: 6 })), chunk("IEND", Buffer.alloc(0))]);
}
