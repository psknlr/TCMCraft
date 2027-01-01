/** Everything that is drawn. One surface shader with a branch for each kind of thing, fed by light baked in the room. */
export const VERT = `
layout(location=0) in vec4 aPos; layout(location=1) in vec4 aNor; layout(location=2) in vec2 aUv; layout(location=3) in vec2 aLm;
layout(location=4) in vec4 aM0; layout(location=5) in vec4 aM1; layout(location=6) in vec4 aM2; layout(location=7) in vec4 aVl;
uniform mat4 uVP, uModel, uShadowVP; uniform vec3 uLo, uExt; uniform vec4 uMorph; // weights x scale: breath, blink, speak
uniform vec4 uPress; uniform vec4 uPressN; uniform vec3 uPressA; // half the line that several fingertips press along
// a hand pressing: centre and radius, direction and depth
uniform vec4 uTwist; uniform float uTwistH; // the head turned on the neck: angle, the neck's middle, where the turn begins; how high it is whole
mat2 twist(vec3 p) { float k = smoothstep(0.0, 1.0, (p.z - uTwist.w + 0.5 * max(0.0, uTwist.z - 0.03 - p.y)) / max(uTwistH, 1e-3)), a = uTwist.x * k, c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
out vec3 vW, vN; out vec2 vUv, vLm; out vec4 vS; out float vDent; out vec3 vLit;
void main() {
  vLit = aVl.rgb; vec3 p = uLo + aPos.xyz * uExt;
  p += aM0.xyz * uMorph.x + aM1.xyz * uMorph.y + aM2.xyz * uMorph.z;
  vec3 n = aNor.xyz;
#ifdef SKIN
  vec3 pq = p - uPress.xyz; pq -= uPressA * clamp(dot(pq, uPressA) / max(dot(uPressA, uPressA), 1e-9), -1.0, 1.0);
  float dd = length(pq) / max(uPress.w, 1e-4), g = exp(-dd * dd * 1.8);
  p += uPressN.xyz * uPressN.w * g;
  n = normalize(n + pq / max(uPress.w, 1e-4) * uPressN.w / max(uPress.w, 1e-4) * 3.0 * g * -1.0 * step(1e-5, uPressN.w));
  vDent = g * step(1e-5, uPressN.w);
#else
  vDent = 0.0;
#endif
  if (uTwist.x != 0.0) { mat2 m = twist(p); p.xy = uTwist.yz + m * (p.xy - uTwist.yz); n.xy = m * n.xy; }
  vec4 w = uModel * vec4(p, 1.0);
  vW = w.xyz; vN = mat3(uModel) * n; vUv = aUv; vLm = vec2(aLm.x, 1.0 - aLm.y); vS = uShadowVP * w;
  gl_Position = uVP * w;
}`;

/** Shared light: the room as a lamp (its panorama blurred for each gloss, its nine diffuse terms) and the tone scale. */
export const LIGHT = `
uniform sampler2D uEnv; uniform float uEnvTop, uEnvK; uniform vec3 uEnvAt, uBox0, uBox1, uSH[9]; uniform vec3 uEye;
const float PI = 3.14159265;
vec3 envAt(vec3 d, float level) {
  vec2 uv = vec2(atan(d.x, d.y) / (2.0 * PI) + 0.5, 0.5 - asin(clamp(d.z, -1.0, 1.0)) / PI);
  float w = exp2(-level), y0 = level < 0.5 ? 0.0 : 1.0 - exp2(1.0 - level) + 0.0;
  // sheets: level 0 fills the upper half; level l is w/2^l wide, below the one before
  float H = 2.0; float y = level < 0.5 ? 0.0 : 1.0 + (1.0 - exp2(1.0 - level));
  float h = w; vec2 px = vec2(1.0 / 512.0, 1.0 / 512.0);
  vec2 q = vec2(clamp(uv.x * w, px.x * 0.5, w - px.x * 0.5), (y + clamp(uv.y, 0.5 / (256.0 * w), 1.0 - 0.5 / (256.0 * w)) * h) / H);
  vec3 c = textureLod(uEnv, q, 0.0).rgb; return c * c * uEnvTop;
}
vec3 envBox(vec3 p, vec3 d, float amount) {
  vec3 a = (uBox1 - p) / d, b = (uBox0 - p) / d, m = max(a, b);
  float t = min(min(m.x, m.y), m.z);
  return normalize(mix(d, p + d * t - uEnvAt, amount));
}
vec3 reflectLight(vec3 p, vec3 n, vec3 v, float rough, float box) {
  vec3 r = reflect(-v, n); r = normalize(mix(r, n, rough * rough * 0.6));
  r = envBox(p, r, box);
  float l = clamp(rough, 0.0, 1.0) * 5.0, f = floor(l);
  return mix(envAt(r, f), envAt(r, min(f + 1.0, 5.0)), l - f) * uEnvK;
}
vec3 skyLight(vec3 n) { // over pi, as the baked light is
  vec3 c = uSH[0] * 0.282095 + 0.488603 * (uSH[1] * n.y + uSH[2] * n.z + uSH[3] * n.x) + 1.092548 * (uSH[4] * n.x * n.y + uSH[5] * n.y * n.z + uSH[7] * n.x * n.z) + uSH[6] * 0.315392 * (3.0 * n.z * n.z - 1.0) + uSH[8] * 0.546274 * (n.x * n.x - n.y * n.y);
  return max(c, vec3(0.002)) * uEnvK;
}
vec2 dfg(float r, float nv) { vec4 a = r * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04); float k = min(a.x * a.x, exp2(-9.28 * nv)) * a.x + a.y; return vec2(-1.04, 1.04) * k + a.zw; }
float lum(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float hash3(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vnoise(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash3(i), hash3(i + vec3(1,0,0)), f.x), mix(hash3(i + vec3(0,1,0)), hash3(i + vec3(1,1,0)), f.x), f.y), mix(mix(hash3(i + vec3(0,0,1)), hash3(i + vec3(1,0,1)), f.x), mix(hash3(i + vec3(0,1,1)), hash3(i + vec3(1,1,1)), f.x), f.y), f.z); }
`;

export const FRAG = LIGHT + `
in vec3 vW, vN; in vec2 vUv, vLm; in vec4 vS; in float vDent; in vec3 vLit;
uniform sampler2D uAlb, uRel, uLight, uMicro; uniform sampler2DShadow uShadow;
uniform float uTop, uMetal, uRough, uSheen, uCoat, uHasLm, uHasAlb, uHasRel, uShadowOn, uBoxed, uGlow, uMicroK; uniform vec3 uTint, uEmit;
uniform float uSee; uniform vec4 uMarks[16]; uniform int uMarkN; uniform vec4 uMarkC[16]; uniform vec4 uLamp; uniform vec3 uLampC, uLampN;
out vec4 oC;
vec3 bump(vec3 n, vec3 t, vec2 uv, vec3 p) { // the mapping's own frame, from how it changes across the picture
  vec3 dp1 = dFdx(p), dp2 = dFdy(p); vec2 d1 = dFdx(uv), d2 = dFdy(uv);
  vec3 a = cross(dp2, n), b = cross(n, dp1), T = a * d1.x + b * d2.x, B = a * d1.y + b * d2.y;
  float m = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20));
  return normalize(T * m * t.x + B * m * t.y + n * t.z);
}
float shade() {
  if (uShadowOn < 0.5) return 1.0;
  vec3 q = vS.xyz / vS.w * 0.5 + 0.5; if (any(lessThan(q, vec3(0.0))) || any(greaterThan(q, vec3(1.0)))) return 1.0;
  float s = 0.0, a = hash(gl_FragCoord.xy) * 6.283; vec2 e = vec2(cos(a), sin(a));
  for (int i = 0; i < 8; i++) { float r = sqrt((float(i) + 0.5) / 8.0) * 2.6 / 1024.0; e = vec2(e.x * -0.737 - e.y * 0.676, e.x * 0.676 + e.y * -0.737); s += texture(uShadow, vec3(q.xy + e * r, q.z - 0.0012)); }
  vec2 ed = smoothstep(vec2(0.0), vec2(0.12), min(q.xy, 1.0 - q.xy)); return mix(1.0, s / 8.0, ed.x * ed.y);
}
void main() {
  vec3 v = normalize(uEye - vW), g = normalize(vN); if (dot(g, v) < 0.0) g = -g;
  vec2 tv = vec2(vUv.x, 1.0 - vUv.y); vec3 alb = uTint; float rough = uRough, metal = uMetal; vec3 n = g;
#ifdef SKIN
  vec4 tx = texture(uAlb, tv); alb = tx.rgb;
  vec3 rl = texture(uRel, tv).rgb; vec2 t = rl.xy * 2.0 - 1.0; rough = rl.z;
  vec2 mi = texture(uMicro, vUv * uGlow).xy * 2.0 - 1.0; t += mi * uMicroK;
  n = bump(g, vec3(t, sqrt(max(0.05, 1.0 - dot(t, t)))), vec2(vUv.x, vUv.y), vW);
  for (int i = 0; i < uMarkN; i++) { float d = distance(vW, uMarks[i].xyz), r = uMarks[i].w; vec4 c = uMarkC[i];
    float e = c.a < 0.0 ? smoothstep(r * 1.12, r, d) * smoothstep(r * 0.62, r * 0.80, d) * -c.a : smoothstep(r, r * 0.35, d) * c.a; alb = c.a < 0.0 ? mix(alb, c.rgb, e) : alb * mix(vec3(1.0), c.rgb, e); }
  alb = mix(alb, alb * vec3(1.18, 1.12, 1.08), vDent * 0.8);
#else
  if (uHasAlb > 0.5) alb *= texture(uAlb, tv).rgb;
  if (uHasRel > 0.5) { vec3 rl = texture(uRel, tv).rgb; vec2 t = rl.xy * 2.0 - 1.0; if (uRough < 0.0) rough = rl.z; n = bump(g, vec3(t, sqrt(max(0.05, 1.0 - dot(t, t)))), vUv, vW); }
#endif
  rough = clamp(rough, 0.03, 1.0);
  vec3 dN = fwidth(n); rough = sqrt(clamp(rough * rough + min(dot(dN, dN) * 0.25, 0.12), 0.0, 1.0)); // glints that would flicker are widened
  vec3 sky = skyLight(g), irr; float occ = 1.0;
  if (uHasLm > 2.5) { irr = vLit * vLit * uTop; occ = clamp(pow(lum(irr) / lum(sky), 0.8), 0.0, 1.0); irr *= clamp(skyLight(n) / sky, 0.45, 1.7); } // light kept at the corners
  else if (uHasLm > 1.5) { occ = vLm.x * vLm.x; irr = skyLight(n) * mix(vec3(vLm.x * vLm.x), vec3(1.0), alb * 0.55 * (1.0 - vLm.x)); } // a hand: how open each place is, kept with it
  else if (uHasLm > 0.5) { irr = texture(uLight, vLm).rgb; irr = irr * irr * uTop; occ = clamp(pow(lum(irr) / lum(sky), 0.8), 0.0, 1.0);
#ifdef SKIN
    // light that has wandered under the skin has forgotten the fine relief: red most, blue least
    vec3 kr = clamp(skyLight(normalize(mix(g, n, 0.55))) / sky, 0.4, 1.8), kb = clamp(skyLight(normalize(g + (n - g) * 1.7)) / sky, 0.35, 1.9);
    irr *= vec3(kr.r, mix(kr.g, kb.g, 0.75), kb.b);
    irr.gb = max(irr.gb, irr.r * vec2(0.64, 0.50)); // thin rims glow, but never pure red
#else
    irr *= clamp(skyLight(n) / sky, 0.45, 1.7);
#endif
  }
  else irr = skyLight(n);
  float sh = shade(); irr *= mix(0.42, 1.0, sh); occ *= mix(0.5, 1.0, sh);
  float lampOn = uLamp.w; vec3 lampS = vec3(0.0);
  if (lampOn > 0.0) { vec3 L = uLamp.xyz - vW; float d2 = dot(L, L); L /= sqrt(d2); float c = max(dot(n, L), 0.0), wrap = max((dot(g, L) + 0.35) / 1.35, 0.0); float k = lampOn / (d2 + 0.004) * smoothstep(0.55, 0.85, dot(-L, uLampN)); irr += uLampC * k * mix(c, wrap, 0.5);
    vec3 h = normalize(L + v); float a = rough * rough, nh = max(dot(n, h), 0.0), q = nh * nh * (a * a - 1.0) + 1.0; lampS = uLampC * k * c * a * a / (PI * q * q) * 0.25 * 0.8; }
  float nv = clamp(dot(n, v), 0.02, 1.0);
  vec3 f0 = mix(vec3(0.04), alb, metal), c;
  vec2 ab = dfg(rough, nv);
#ifdef SKIN
  vec3 s = reflectLight(vW, n, v, rough, 0.0) * (0.030 * ab.x + ab.y) * 1.35 + reflectLight(vW, normalize(mix(n, g, 0.5)), v, min(1.0, rough * 1.55), 0.0) * (0.030 * ab.x + ab.y) * 0.60;
  c = alb * irr + s * occ + lampS * 0.03;
  if (uSee < 0.0) { oC = vec4(vec3(0.115, 0.040, 0.034) * (0.35 + 0.65 * nv) * mix(0.5, 1.0, occ), 1.0); return; } // the far wall of the body, from within
  if (uSee > 0.0) { float w = uSee * smoothstep(0.02, 0.35, nv); c = mix(c, c * 0.5, w); oC = vec4(c, 1.0 - 0.80 * w); return; }
#endif
#ifndef SKIN
  vec3 s = reflectLight(vW, n, v, rough, uBoxed) * (f0 * ab.x + ab.y);
  c = alb * (1.0 - metal) * irr + s * occ + lampS * f0;
  if (uCoat > 0.0) { vec2 k = dfg(0.06, clamp(dot(g, v), 0.02, 1.0)); c = c * (1.0 - uCoat * (0.04 * k.x + k.y)) + reflectLight(vW, g, v, 0.06, uBoxed) * (0.04 * k.x + k.y) * uCoat * occ; }
  if (uSheen > 0.0) c += irr * mix(vec3(1.0), alb, 0.5) * uSheen * pow(1.0 - nv, 3.0) * 0.55;
  c += uEmit;
#endif
  oC = vec4(c, 1.0);
}`;

/** Eyes: a ball whose front clears to an iris set behind a cornea. */
export const EYE = LIGHT + `
in vec3 vW, vN; in vec2 vUv, vLm; in vec4 vS; in float vDent; out vec4 oC;
uniform vec3 uC, uGaze, uIris; uniform float uR, uPupil, uHalf, uEyeTop; uniform vec3 uUp; uniform sampler2D uEyeLight; // uHalf: which half of the sheet is this eye's
void main() {
  vec3 v = normalize(uEye - vW), g = normalize(vW - uC), z = normalize(uGaze), x = normalize(cross(uUp, z)), y = cross(z, x);
  vec3 l = vec3(dot(g, x), dot(g, y), dot(g, z)); float ang = acos(clamp(l.z, -1.0, 1.0)), lim = asin(0.00585 / uR); // the iris is 11.7 mm across, whatever the ball the lids were fitted to
  float inside = 1.0 - smoothstep(lim - 0.035, lim + 0.012, ang);
  // through the cornea to the iris plane
  vec3 rv = refract(-v, normalize(mix(g, z, 0.25)), 1.0 / 1.376); vec3 lr = vec3(dot(rv, x), dot(rv, y), dot(rv, z)); vec2 p = l.xy * uR; p += lr.xy / max(-lr.z, 0.35) * 0.0024 * inside;
  float r = length(p) / (sin(lim) * uR), a = atan(p.y, p.x);
  float fib = vnoise(vec3(cos(a) * 26.0, sin(a) * 26.0, r * 2.2)) * 0.6 + vnoise(vec3(cos(a) * 60.0, sin(a) * 60.0, r * 5.0)) * 0.4;
  vec3 iris = uIris * (0.55 + 0.9 * fib) * mix(1.35, 0.75, smoothstep(0.35, 0.95, r)); iris = mix(iris, uIris * vec3(1.7, 1.3, 0.9), 0.35 * smoothstep(0.55, 0.40, r) * fib);
  iris *= 1.0 - 0.85 * smoothstep(0.80, 1.02, r); iris = mix(vec3(0.0025), iris, smoothstep(uPupil - 0.02, uPupil + 0.03, r));
  float ve = smoothstep(0.62, 0.80, vnoise(vec3(l.xy * 9.0, 3.0) + vnoise(l * 30.0) * 0.8)) * smoothstep(0.42, 0.9, ang);
  vec3 scl = vec3(0.585, 0.515, 0.485) * (1.0 - 0.10 * smoothstep(0.4, 1.0, ang)); scl = mix(scl, vec3(0.60, 0.22, 0.17), ve * 0.30 + 0.16 * smoothstep(0.55, 1.05, abs(l.x)));
  // lids and lashes keep light off the upper part and the corners
  float up = dot(g, uUp), occ = (0.34 + 0.66 * smoothstep(0.42, -0.02, up)) * (0.45 + 0.55 * smoothstep(0.92, 0.35, abs(l.x)));
  vec3 le = skyLight(g), li = skyLight(normalize(z - (g - z) * 0.8));
  if (uEyeTop > 0.0) { // baked: what the lids, lashes and brow leave of the room's light
    vec2 q = vec2(atan(g.x, -g.y) / (2.0 * PI) + 0.5, 0.5 - asin(clamp(g.z, -1.0, 1.0)) / PI); q.y = (q.y - 0.02) / 0.96;
    vec3 b = texture(uEyeLight, vec2((clamp(q.x, 0.01, 0.99) + uHalf) * 0.5, q.y)).rgb; b = b * b * uEyeTop; occ = clamp(lum(b) / max(lum(le), 1e-3), 0.0, 1.0); li *= mix(occ, 1.0, 0.25); le = b * mix(0.45, 1.0, smoothstep(0.0, 0.30, occ)); } else { le *= occ; li *= occ; }
  vec3 n = normalize(mix(g, normalize(g + (g - z) * 0.55), inside));
  vec3 c = mix(scl * le * 1.02, iris * li * 1.9, inside);
  float nv = clamp(dot(n, v), 0.02, 1.0), f = 0.026 + 0.974 * pow(1.0 - nv, 5.0);
  c += reflectLight(vW, n, v, mix(0.10, 0.02, inside), 0.0) * f * (uEyeTop > 0.0 ? smoothstep(0.10, 0.55, occ) * 1.3 : mix(0.55, 1.5, smoothstep(0.40, 0.05, up)));
  // the window and the lamp over the desk, which the room's small picture is too coarse to hold: a bright pane with a bar across, and a soft spot
  if (uEyeTop > 0.0) { vec3 R = reflect(-v, n), K = normalize(vec3(-0.50, -0.82, 0.24)), kx = normalize(cross(vec3(0.0, 0.0, 1.0), K)), ky = cross(K, kx); float kz = max(dot(R, K), 0.05); vec2 q = vec2(dot(R, kx), dot(R, ky)) / kz, e = fwidth(q) + 0.02;
    vec2 in2 = smoothstep(vec2(0.24, 0.34) + e, vec2(0.24, 0.34) - e, abs(q)); float bar = 1.0 - 0.75 * smoothstep(0.022 + e.x, 0.022, abs(q.x)); float win = in2.x * in2.y * bar * step(0.05, dot(R, K));
    c += vec3(0.95, 0.98, 1.0) * win * mix(0.25, 1.3, inside) * smoothstep(0.0, 0.14, occ); }
  float tear = uEyeTop > 0.0 ? 0.0 : smoothstep(0.045, 0.0, abs(up + 0.335)) * smoothstep(0.75, 0.4, abs(l.x)); c += reflectLight(vW, normalize(g + uUp * 0.9), v, 0.08, 0.0) * 0.10 * tear; // the wet line along the lower lid
  oC = vec4(c, 1.0);
}`;

/** Spectacle lenses: only what they mirror, over what is behind them. */
export const GLASS = LIGHT + `
in vec3 vW, vN; out vec4 oC; uniform float uTear;
void main() { if (uTear > 0.5) { vec3 w = normalize(uEye - vW), m = normalize(vN); if (dot(m, w) < 0.0) m = -m; float k = clamp(dot(m, w), 0.02, 1.0), e = 0.03 + 0.97 * pow(1.0 - k, 5.0); oC = vec4(reflectLight(vW, m, w, 0.05, 0.0) * e * 0.8, e * 0.35); return; } // the wet line between lid and eye
  vec3 v = normalize(uEye - vW), n = normalize(vN); if (dot(n, v) < 0.0) n = -n; float nv = clamp(dot(n, v), 0.02, 1.0), f = 0.030 + 0.97 * pow(1.0 - nv, 5.0); // coated, as most are
  oC = vec4(reflectLight(vW, n, v, 0.06, 0.0) * f * vec3(0.78, 1.0, 0.94), 0.03 + 0.5 * f); }`;

/** Hair, brows, lashes: each strand a ribbon that always faces the eye, its points read from a table. */
export const HAIR_V = `
uniform vec4 uTwist; uniform float uTwistH; // the head turned on the neck: angle, the neck's middle, where the turn begins; how high it is whole
mat2 twist(vec3 p) { float k = smoothstep(0.0, 1.0, (p.z - uTwist.w + 0.5 * max(0.0, uTwist.z - 0.03 - p.y)) / max(uTwistH, 1e-3)), a = uTwist.x * k, c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
uniform highp usampler2D uPts, uShutPts; uniform float uClose; uniform sampler2D uRootLight; uniform mat4 uVP; uniform vec3 uLo, uExt, uEye; uniform float uWidth, uTopL, uPx, uGrey; uniform int uK, uW; uniform vec3 uSkull; uniform float uHasSkull;
out vec3 vN; out vec3 vW, vT; out vec3 vL; out float vA, vR, vSide, vAl;
vec3 pt(int s, int k) { int i = s * uK + k; ivec2 c = ivec2(i % uW, i / uW); vec3 q = vec3(texelFetch(uPts, c, 0).xyz); if (uClose > 0.0) q = mix(q, vec3(texelFetch(uShutPts, c, 0).xyz), uClose); return uLo + q / 65535.0 * uExt; }
void main() {
  int k = gl_VertexID / 2, s = gl_InstanceID; float side = float(gl_VertexID % 2) * 2.0 - 1.0;
  vec3 p = pt(s, k), a = pt(s, max(k - 1, 0)), b = pt(s, min(k + 1, uK - 1)), t = normalize(b - a + 1e-7);
  vec3 sk = uSkull; if (uTwist.x != 0.0) { mat2 m = twist(p); p.xy = uTwist.yz + m * (p.xy - uTwist.yz); t.xy = m * t.xy; m = twist(sk); sk.xy = uTwist.yz + m * (sk.xy - uTwist.yz); }
  vec3 v = normalize(uEye - p), x = normalize(cross(t, v));
  float u = float(k) / float(uK - 1), own = float(texelFetch(uPts, ivec2((s * uK + k) % uW, (s * uK + k) / uW), 0).w) / 65535.0 * 1.1, w = uWidth * 0.5 * (own > 0.0 ? own * mix(0.55, 1.0, smoothstep(0.0, 0.3, u)) : 1.0) * (1.0 - 0.75 * u * u);
  vec4 c = uVP * vec4(p, 1.0); float px = c.w * uPx; // one picture element here, in metres
  float ww = max(w, px * 0.75); vAl = clamp(w / ww, 0.0, 1.0);
  vN = uHasSkull > 0.5 ? normalize(p - sk) : vec3(0.0); p += x * side * ww; vW = p; vT = t; vA = u; vSide = side;
  uint h = uint(s) * 2654435761u; vR = float(h >> 8) / 16777216.0;
  vec3 l = texelFetch(uRootLight, ivec2(s % uW, s / uW), 0).rgb; vL = l * l * uTopL;
  gl_Position = uVP * vec4(p, 1.0);
}`;
export const HAIR_F = LIGHT + `
in vec3 vN; in vec3 vW, vT; in vec3 vL; in float vA, vR, vSide, vAl; out vec4 oC; uniform vec3 uCol; uniform float uGrey;
void main() {
  vec3 v = normalize(uEye - vW), t = normalize(vT); float r2 = fract(vR * 57.31), r3 = fract(vR * 213.7);
  vec3 col = vR < uGrey ? vec3(0.085, 0.081, 0.076) * (0.5 + 0.7 * r2) : uCol * (0.6 + 0.8 * r2) * mix(vec3(1.0), vec3(1.25, 1.02, 0.86), r2);
  vec3 nb = normalize(v - t * dot(v, t)), side = normalize(cross(t, nb)); float lies = length(vN);
  // the mat it lies in lets light reach it from outside only: the side of the strand that answers is the one turned out of the head
  vec3 no = lies > 0.5 ? normalize(vN - t * dot(vN, t) + nb * 0.35) : nb; vec3 n = normalize(no + side * vSide * 0.55 + side * (r3 - 0.5) * 0.5);
  // it mirrors a cone of the room: a plain streak near the root's side, and a second, coloured and wider, nearer the tip
  float tilt = (r2 - 0.5) * 0.16; vec3 n1 = normalize(n - t * (0.07 + tilt)), n2 = normalize(n + t * (0.15 + tilt));
  float ao = mix(0.30, 1.0, smoothstep(0.0, 0.5, vA)) * (0.55 + 0.45 * r3);
  vec3 d = col * vL * 1.15 * ao;
  float face = lies > 0.5 ? smoothstep(-0.15, 0.5, dot(vN, v)) * 0.75 + 0.25 : 1.0;
  vec3 s1 = reflectLight(vW, n1, v, 0.30, 0.0) * 0.030, s2 = reflectLight(vW, n2, v, 0.55, 0.0) * 0.16 * sqrt(col + 0.001);
  float dark = uCol.g < 0.0045 ? 0.08 : clamp(uCol.g * 110.0, 0.2, 1.0); s1 *= dark; s2 *= dark; // lashes are too fine and too few to shine
  float fr = 1.0 + 2.2 * pow(1.0 - abs(dot(n, v)), 4.0);
  vec3 c = d + (s1 * fr + s2) * ao * face * clamp(lum(vL) / max(lum(skyLight(no)), 0.01), 0.10, 1.2);
  float e = 1.0 - smoothstep(0.72, 1.0, vA) * 0.7, a = (lies > 0.5 ? pow(vAl, 0.55) : vAl) * e;
  // strands over each other must add up: each lets a different part of its pixels through
  oC = vec4(c, a > 0.98 || lies < 0.5 ? a : clamp((a - hash(gl_FragCoord.xy + vR * 311.0)) * 1.3 + 0.5, 0.0, 1.0));
}`;

export const DEPTH_F = `void main() {}`;

export const SCREEN_V = `out vec2 vU; void main() { vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); vU = p; gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }`;
export const DOWN_F = `in vec2 vU; out vec4 oC; uniform sampler2D uT; uniform vec2 uE; uniform float uCut;
void main() { vec3 c = vec3(0.0); for (int i = 0; i < 4; i++) { vec2 o = vec2(float(i & 1) - 0.5, float(i >> 1) - 0.5) * 2.0; c += min(texture(uT, vU + o * uE).rgb, vec3(16.0)); } c *= 0.25; if (uCut > 0.0) { float l = max(c.r, max(c.g, c.b)); c *= max(l - uCut, 0.0) / max(l, 1e-4); } oC = vec4(c, 1.0); }`;
export const UP_F = `in vec2 vU; out vec4 oC; uniform sampler2D uT, uB; uniform vec2 uE; uniform float uMix;
void main() { vec3 c = vec3(0.0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { float w = (2.0 - abs(float(x))) * (2.0 - abs(float(y))) / 16.0; c += texture(uT, vU + vec2(x, y) * uE).rgb * w; } oC = vec4(c * uMix + texture(uB, vU).rgb, 1.0); }`;
/** The camera's last step: glow, lens fall-off, exposure, white balance, and a film-like tone curve. */
export const FINAL_F = `in vec2 vU; out vec4 oC; uniform sampler2D uT, uB, uD; uniform float uExp, uBloom, uVig, uTime, uFocus, uAper; uniform vec3 uWB; uniform vec2 uE, uClip; uniform float uSharp;
vec3 agx(vec3 c) { const mat3 i = mat3(0.842479062253094, 0.0423282422610123, 0.0423756549057051, 0.0784335999999992, 0.878468636469772, 0.0784336, 0.0792237451477643, 0.0791661274605434, 0.879142973793104);
  c = i * c; c = clamp((log2(max(c, 1e-10)) + 12.47393) / 16.5, 0.0, 1.0); vec3 x2 = c * c, x4 = x2 * x2;
  c = 15.5 * x4 * x2 - 40.14 * x4 * c + 31.96 * x4 - 6.868 * x2 * c + 0.4298 * x2 + 0.1191 * c - 0.00232;
  const mat3 o = mat3(1.19687900512017, -0.0528968517574562, -0.0529716355144438, -0.0980208811401368, 1.15190312990417, -0.0980434501171241, -0.0990297440797205, -0.0989611768448433, 1.15107367264116); return o * c; }
float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float far(vec2 u) { float z = texture(uD, u).r * 2.0 - 1.0; return 2.0 * uClip.x * uClip.y / (uClip.y + uClip.x - z * (uClip.y - uClip.x)); }
void main() {
  vec3 c = texture(uT, vU).rgb;
  if (uAper > 0.0) { float z = far(vU), coc = clamp(uAper * abs(z - uFocus) / z, 0.0, 14.0); vec3 s = c; float w = 1.0, a = hash(gl_FragCoord.xy) * 6.283; vec2 e = vec2(cos(a), sin(a));
    if (coc > 0.6) for (int i = 0; i < 20; i++) { float r = sqrt((float(i) + 0.5) / 20.0) * coc; e = vec2(e.x * -0.737 - e.y * 0.676, e.x * 0.676 + e.y * -0.737); vec2 q = vU + e * r * uE; float zz = far(q), k = zz < z - 0.03 ? clamp(uAper * abs(zz - uFocus) / zz / max(r, 1.0), 0.0, 1.0) : 1.0; s += min(texture(uT, q).rgb, vec3(8.0)) * k; w += k; } c = s / w; if (coc < 1.5) { vec3 m = (texture(uT, vU + vec2(uE.x, 0.0)).rgb + texture(uT, vU - vec2(uE.x, 0.0)).rgb + texture(uT, vU + vec2(0.0, uE.y)).rgb + texture(uT, vU - vec2(0.0, uE.y)).rgb) * 0.25; c = max(c + (c - m) * uSharp * smoothstep(1.5, 0.4, coc) / (1.0 + 2.0 * c), 0.0); } }
  else { vec3 m = (texture(uT, vU + vec2(uE.x, 0.0)).rgb + texture(uT, vU - vec2(uE.x, 0.0)).rgb + texture(uT, vU + vec2(0.0, uE.y)).rgb + texture(uT, vU - vec2(0.0, uE.y)).rgb) * 0.25; c = max(c + (c - m) * uSharp / (1.0 + 2.0 * c), 0.0); }
  c += texture(uB, vU).rgb * uBloom;
  vec2 q = (vU - 0.5) * vec2(1.0, 0.9); c *= 1.0 - uVig * dot(q, q) * 1.6;
  c = agx(c * uExp * 1.06 * uWB); c = pow(clamp(c, 0.0, 1.0), vec3(1.42)); c = mix(vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))), c, 1.08);
  c = clamp(c, 0.0, 1.0);
  oC = vec4(c + (hash(gl_FragCoord.xy + fract(uTime) * 61.7) - 0.5) / 160.0, 1.0);
}`;
