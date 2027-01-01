/** The tongue's surface: papillae, coating, moisture and the veins beneath, worked out in millimetres at each point. */
import { LIGHT } from "../core/shaders.ts";
import type { V3 } from "../core/math.ts";

/** A tongue as a finding describes it. */
export interface TongueLook {
  /** Blood by volume in the body: 0.016 pale, 0.048 light red, 0.09 red. */ blood: number;
  /** More at the sides, more at the tip. */ edge: number; tip: number;
  /** Swelling and tooth marks, 0..1. */ swell: number; teeth: number;
  /** Coating thickness, mm; how greasy; how yellow at the root; a drink's stain over middle and root. */ coat: number; greasy: number; yellow: number; stain: number;
  /** 0 dry .. 1 glistening. */ wet: number;
  /** Width of the veins beneath, mm. */ veins: number;
}
export const FINDINGS: Record<string, TongueLook> = {
  "lbp": { blood: 0.0165, edge: 0.0, tip: 0.05, swell: 0.55, teeth: 0.85, coat: 0.085, greasy: 0.65, yellow: 0.03, stain: 0, wet: 0.95, veins: 1.9 },
  "lbp-review": { blood: 0.019, edge: 0.0, tip: 0.05, swell: 0.45, teeth: 0.7, coat: 0.06, greasy: 0.35, yellow: 0.02, stain: 0, wet: 0.8, veins: 1.9 },
  "lbp-heat": { blood: 0.034, edge: 1.0, tip: 0.35, swell: 0.4, teeth: 0.55, coat: 0.11, greasy: 0.8, yellow: 0.75, stain: 0, wet: 0.7, veins: 2.0 },
  "insomnia": { blood: 0.0155, edge: 0, tip: 0, swell: 0.45, teeth: 0.7, coat: 0.055, greasy: 0.05, yellow: 0.02, stain: 0, wet: 0.7, veins: 1.5 },
  "insomnia-review": { blood: 0.021, edge: 0, tip: 0, swell: 0.3, teeth: 0.4, coat: 0.055, greasy: 0.05, yellow: 0.02, stain: 0, wet: 0.7, veins: 1.5 },
  "gi": { blood: 0.016, edge: 0, tip: 0, swell: 0.75, teeth: 0.9, coat: 0.12, greasy: 0.4, yellow: 0.02, stain: 0, wet: 0.8, veins: 2.0 },
  "gi-review": { blood: 0.020, edge: 0, tip: 0, swell: 0.55, teeth: 0.5, coat: 0.055, greasy: 0.05, yellow: 0.02, stain: 0, wet: 0.7, veins: 2.0 },
};
export interface TongueState extends TongueLook { /** 0 out, 1 lifted. */ under: boolean; /** Where the scraper went: x mm, from s mm, to s mm, half width. */ scrape: [number, number, number, number][] }

export const TONGUE = LIGHT + `
in vec3 vW, vN; in vec2 vUv, vLm; in vec4 vS; in float vDent; out vec4 oC;
uniform sampler2D uLight, uLut; uniform float uTop; uniform vec4 uA, uB, uC2, uLamp; uniform vec3 uLampC, uLampN; uniform vec4 uScr[6]; uniform int uScrN; uniform float uUnder;
// uC2.w: the tongue's length in mm
// uA blood, edge, tip, wet; uB coat mm, greasy, yellow, stain; uC2 teeth, veins mm, swell, length mm
vec2 h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
vec3 mixt(float blood, float coat, float yellow) { // the lamp's table
  float x = clamp(log(max(blood, 0.0041) / 0.004) / log(35.0), 0.0, 1.0) * 23.0 + 0.5, y = sqrt(clamp(coat / 0.40, 0.0, 1.0)) * 15.0 + 0.5, z = clamp(yellow, 0.0, 1.0) * 5.0, f = min(floor(z), 4.0);
  vec3 a = texture(uLut, vec2((x + f * 24.0) / 144.0, y / 16.0)).rgb, b = texture(uLut, vec2((x + (f + 1.0) * 24.0) / 144.0, y / 16.0)).rgb; a = mix(a, b, z - f); a *= a; return pow(a, vec3(1.10)) * vec3(0.81, 0.80, 0.765); } // a little deeper than the published L*: those pictures were lit from all sides
float L0; // the tongue's visible length in mm
// thread-like papillae: a crowd of small cones, leaning to the throat. x: height, y: how near a tip
vec2 filiform(vec2 q, float s) { vec2 p = q / s; p.y += 0.5 * mod(floor(p.x), 2.0); vec2 i = floor(p), f = fract(p); float m = 9.0, id = 0.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(x, y), o = h2(i + g) * 0.62 + 0.19; float d = length((g + o - f) * vec2(1.0, 0.82)); if (d < m) { m = d; id = h2(i + g + 7.3).x; } }
  float t = smoothstep(0.80, 0.0, m); return vec2(t * (0.65 + 0.5 * id), t); }
// mushroom-like papillae: sparse round red domes, many at the tip and sides
vec2 fungiform(vec2 q, float where_) { vec2 p = q / 1.75, i = floor(p), f = fract(p); vec2 r = vec2(0.0);
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(x, y), o = h2(i + g + 31.7); if (h2(i + g + 91.1).x > where_) continue; float R = 0.17 + 0.10 * h2(i + g + 3.1).y; float d = length(g + o * 0.7 + 0.15 - f) / R; float k = smoothstep(1.0, 0.72, d); if (k > r.x) r = vec2(k, sqrt(max(0.0, 1.0 - d * d))); }
  return r; }
struct Sf { float h, tip, fun, funh, reg, scr; };
Sf surf(vec2 q) {
  float s = L0 - q.y; // mm back from the tip
  float ed = abs(q.x) / 24.0; Sf o;
  float big = vnoise(vec3(q * 0.35, 1.0)) - 0.5, mid = vnoise(vec3(q * 1.1, 2.0)) - 0.5;
  o.reg = smoothstep(2.0, 16.0, s) * smoothstep(0.98, 0.60, ed + 0.10 * big) * (0.55 + 0.45 * smoothstep(12.0, 40.0, s)) * (0.85 + 0.6 * big + 0.35 * mid);
  o.scr = 0.0; for (int i = 0; i < uScrN; i++) { vec4 c = uScr[i]; o.scr = max(o.scr, smoothstep(c.w * 1.15, c.w * 0.85, abs(q.x - c.x) + 0.5 * mid) * smoothstep(c.y - 1.5, c.y, s) * smoothstep(c.z + 1.5, c.z, s)); }
  vec2 fi = filiform(q * vec2(1.0, 0.86) + vec2(0.9 * big + 0.35 * mid, 0.9 * mid), 0.37); vec2 fu = fungiform(q, 0.16 + 0.55 * smoothstep(20.0, 2.0, s) + 0.35 * smoothstep(0.55, 0.9, ed));
  o.tip = fi.y; o.fun = fu.x; o.funh = fu.y;
  float lank = mix(0.10, 0.20, o.reg);
  o.h = fi.x * lank * (1.0 - fu.x) + fu.y * 0.20;
  o.h -= 0.55 * exp(-pow((q.x + 1.2 * big) / 0.9, 2.0)) * smoothstep(4.0, 14.0, s) * (0.5 + big);  // the middle groove
  o.h += 0.30 * big + 0.10 * mid;
  return o; }
void main() {
  vec3 v = normalize(uEye - vW), g = normalize(vN); if (dot(g, v) < 0.0) g = -g;
  L0 = uC2.w;
  bool below = vUv.y > 1.5; vec2 q = vec2((vUv.x - 0.5) * 60.0, (below ? vUv.y - 2.0 : vUv.y) * 100.0);
  vec3 dp1 = dFdx(vW), dp2 = dFdy(vW); vec2 d1 = dFdx(q), d2 = dFdy(q); float px = max(length(d1), length(d2)); // mm in one picture element
  vec3 ta = cross(dp2, g), tb = cross(g, dp1), T = ta * d1.x + tb * d2.x, B = ta * d1.y + tb * d2.y; float im = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); T *= im; B *= im;
  float blood, coat = 0.0, yel = 0.0, wet = uA.w, rough; vec3 alb; vec2 gr = vec2(0.0); float fine = smoothstep(0.42, 0.12, px);
  if (!below) {
    float e = max(0.05, px * 0.7); Sf c = surf(q); float hx = surf(q + vec2(e, 0.0)).h, hy = surf(q + vec2(0.0, e)).h; gr = vec2(hx - c.h, hy - c.h) / e;
    float s = L0 - q.y, ed = abs(q.x) / 24.0, n1 = vnoise(vec3(q * 0.6, 5.0)), n2 = vnoise(vec3(q * 2.6, 6.0));
    blood = uA.x * (0.80 + 0.40 * n1 + 0.18 * n2); blood += 0.070 * uA.y * smoothstep(0.62, 0.95, ed + 0.06 * n1) + 0.050 * uA.z * smoothstep(14.0, 1.0, s) + 0.008 * smoothstep(0.7, 1.0, ed);
    blood = mix(blood, blood * 2.1 + 0.030, c.fun * mix(0.35, 1.0, fine));
    float greasy = uB.y, between = mix(smoothstep(0.15, 0.9, c.tip), 1.0, greasy * 0.75);
    coat = uB.x * 0.80 * pow(clamp(c.reg, 0.0, 1.4), 2.2) * mix(mix(0.75, 1.0, greasy), 1.6 * between, fine) * (1.0 - 0.92 * c.fun * fine) * (1.0 - 0.94 * c.scr);
    yel = uB.z * smoothstep(17.0, 34.0, s) * (0.75 + 0.5 * n1) + uB.w * smoothstep(8.0, 26.0, s) * (0.65 + 0.55 * n1); coat += uB.w * 0.05 * c.reg * (1.0 - c.scr);
    alb = mixt(blood, coat, yel);
    gr *= mix(1.0, 0.45, greasy * clamp(coat / 0.06, 0.0, 1.0)); gr *= fine * (0.42 + 0.35 * n2); // slime fills the gaps
    alb *= mix(1.0, 0.86 + 0.20 * smoothstep(0.0, 0.9, max(c.tip, c.fun)) * (0.6 + 0.8 * n2), fine);
    rough = mix(0.58, 0.17, wet); rough = mix(rough, rough * 0.85, greasy * min(1.0, coat / 0.08));
  } else {
    // the under side: thin smooth lining, a vein each side of the fold, a fringe outside each vein
    float s = q.y, wob = 1.3 * (vnoise(vec3(0.0, s * 0.10, sign(q.x) * 3.0 + 9.0)) - 0.5) * 2.0, x = abs(q.x), vx = 5.6 + wob + 0.05 * s, w = uC2.y * mix(1.15, 0.45, smoothstep(10.0, 58.0, s));
    float vd = abs(x - vx) / w, ve = smoothstep(1.25, 0.45, vd), br = smoothstep(0.55, 0.25, abs(vnoise(vec3(q * vec2(0.42, 0.20), 4.0)) - 0.5) * 16.0) * smoothstep(17.0, 9.0, x) * 0.6;
    float n1 = vnoise(vec3(q * 0.7, 8.0)), fr = smoothstep(0.9, 0.2, abs(x - vx - 4.4 - 0.6 * sin(s * 1.9)) / 0.9) * smoothstep(8.0, 16.0, s) * smoothstep(58.0, 44.0, s);
    blood = 0.048 + 0.030 * n1 + 0.030 * br; alb = mixt(blood, 0.0, 0.0);
    alb = mix(alb, alb * vec3(0.42, 0.50, 0.86), ve * 0.85); alb = mix(alb, alb * 1.15, fr * 0.6);
    gr.x = sign(q.x) * (smoothstep(1.4, 0.7, vd) * clamp((vx - x) / w, -1.0, 1.0) * 0.5 + fr * 0.4) * -1.0; wet = max(wet, 0.8); rough = mix(0.45, 0.16, wet);
  }
  vec3 n = normalize(g - (T * gr.x + B * gr.y)), film = normalize(mix(n, g, 0.45 * wet));
  vec3 dN = fwidth(film); rough = sqrt(clamp(rough * rough + min(dot(dN, dN) * 0.25, 0.035), 0.0, 1.0));
  vec3 sky = skyLight(g), irr = texture(uLight, vLm).rgb; irr = irr * irr * uTop; float occ = clamp(pow(lum(irr) / lum(sky), 0.8), 0.0, 1.0); irr *= clamp(skyLight(n) / sky, 0.5, 1.5) * 0.72; // it stands nearer the ring than the face: the camera is set for both
  vec3 lampS = vec3(0.0);
  if (uLamp.w > 0.0) { vec3 L = uLamp.xyz - vW; float d2b = dot(L, L); L /= sqrt(d2b); float k = uLamp.w / (d2b + 0.004), c = max(dot(n, L), 0.0); irr += uLampC * k * c; vec3 h = normalize(L + v); float a = rough * rough, nh = max(dot(film, h), 0.0), u = nh * nh * (a * a - 1.0) + 1.0; lampS = uLampC * k * max(dot(film, L), 0.0) * a * a / (PI * u * u) * 0.25; }
  float nv = clamp(dot(film, v), 0.02, 1.0); vec2 ab = dfg(rough, nv);
  vec3 sp = reflectLight(vW, film, v, rough * 0.8, 0.0) * (0.027 * ab.x + ab.y * 0.45) * mix(0.35, 1.0, wet) * occ + lampS * 0.03;
  oC = vec4(alb * irr + sp, 1.0);
}`;
export type { V3 };
