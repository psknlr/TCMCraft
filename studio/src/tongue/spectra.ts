/** Why the tongue looks different under the kiosk's lamp: its colour worked out wavelength by wavelength.
 *
 * Blood is oxygenated and deoxygenated haemoglobin (molar extinction compiled by S. Prahl, Oregon Medical Laser Center),
 * in a scattering tissue whose reflectance is Kubelka and Munk's; the coating is a second scattering layer over it with a
 * yellow-brown pigment. Lamps are CIE D65 and two modelled white LEDs; the observer is the CIE 1931 one in Wyman, Sloan and
 * Shirley's analytic fit (2013). Amounts of blood and coating are set by eye to the findings, not measured on people. */
export type RGB = [number, number, number];
export const WL = Array.from({ length: 31 }, (_, i) => 400 + i * 10);
const HBO2 = [266232, 466840, 480360, 246072, 102580, 62816, 44480, 33209, 26629, 23684, 20932, 20035, 24202, 39956, 53236, 43016, 32613, 44496, 50104, 14400, 3200, 1506, 942, 610, 442, 368, 320, 294, 278, 276, 290];
const HB = [223296, 303956, 407560, 528600, 413280, 103292, 23389, 16156, 14550, 16684, 20862, 25774, 31590, 39036, 46592, 53412, 53788, 45072, 37020, 28324, 14677, 9444, 6510, 5149, 4345, 3750, 3227, 2795, 2408, 2052, 1794];
const D65 = [82.75, 91.49, 93.43, 86.68, 104.86, 117.01, 117.81, 114.86, 115.92, 108.81, 109.35, 107.8, 104.79, 107.69, 104.41, 104.05, 100, 96.33, 95.79, 88.69, 90.01, 89.6, 87.7, 83.29, 83.7, 80.03, 80.21, 82.28, 78.28, 69.72, 71.61];
const bell = (x: number, m: number, a: number, b = a): number => Math.exp(-0.5 * ((x - m) / (x < m ? a : b)) ** 2);
export const LAMPS = {
  /** A window, the case's "natural light". */
  daylight: D65,
  /** The capture station's ring: a high-fidelity white near 5000 K. */
  standard: WL.map((l) => 0.62 * bell(l, 448, 13) + 0.42 * bell(l, 485, 26) + 0.62 * bell(l, 535, 34, 50) + 0.66 * bell(l, 618, 48, 46)),
  /** The waiting-area lamp: a warm white near 2700 K. */
  warm: WL.map((l) => 0.20 * bell(l, 452, 10) + 0.34 * bell(l, 545, 34, 40) + 0.98 * bell(l, 612, 42, 46)),
} as const;
export type Lamp = keyof typeof LAMPS;
const CMF = WL.map((l): RGB => {
  const g = (m: number, a: number, b: number): number => { const t = (l - m) * (l < m ? a : b); return Math.exp(-0.5 * t * t); };
  return [0.362 * g(442, 0.0624, 0.0374) + 1.056 * g(599.8, 0.0264, 0.0323) - 0.065 * g(501.1, 0.049, 0.0382), 0.821 * g(568.8, 0.0213, 0.0247) + 0.286 * g(530.9, 0.0613, 0.0322), 1.217 * g(437, 0.0845, 0.0278) + 0.681 * g(459, 0.0385, 0.0725)];
});
export function xyz(refl: ArrayLike<number> | null, lamp: ArrayLike<number>): RGB {
  let n = 0; const o: RGB = [0, 0, 0];
  for (let i = 0; i < 31; i++) { n += lamp[i] * CMF[i][1]; const r = refl ? refl[i] : 1; for (let k = 0; k < 3; k++) o[k] += lamp[i] * CMF[i][k] * r; }
  return [o[0] / n, o[1] / n, o[2] / n];
}
export const toRGB = (c: RGB): RGB => [3.2406 * c[0] - 1.5372 * c[1] - 0.4986 * c[2], -0.9689 * c[0] + 1.8758 * c[1] + 0.0415 * c[2], 0.0557 * c[0] - 0.204 * c[1] + 1.057 * c[2]];
export function lab(c: RGB, w: RGB = [0.95047, 1, 1.08883]): RGB {
  const f = (t: number): number => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116), a = f(c[0] / w[0]), b = f(c[1] / w[1]), d = f(c[2] / w[2]);
  return [116 * b - 16, 500 * (a - b), 200 * (b - d)];
}
/** Set so that a light red tongue has the mean colour of 218 healthy adults' (Kainuma and others 2015, L* 67-69, a* 24-30,
 * b* 5-6 under a D65 white; doi 10.1186/s12906-015-0904-0). */
export const FIT = { inner: 0, skinS: 0.107, base: 0, baseB: 0, scat: 1.766, b: -0.2, lift: -4 };
const saunderson = (r: number): number => ((1 - FIT.inner) * r) / (1 - FIT.inner * r);
/** Reflectance of the tongue's body: blood by volume (0..1), how much of it is oxygenated. */
function bodyK(blood: number, sat: number, i: number): { k: number; s: number } {
  const l = WL[i], mua = blood * 0.0005356 * (sat * HBO2[i] + (1 - sat) * HB[i]) + FIT.baseB * Math.pow(l / 550, -3) + FIT.base; // 1/mm
  return { k: 2 * mua, s: 0.75 * FIT.scat * Math.pow(l / 550, FIT.b) };
}
export function reflectance(blood: number, coat = 0, yellow = 0, sat = 0.72): number[] {
  return WL.map((l, i) => {
    const b = bodyK(blood, sat, i), q = b.k / b.s, deep = 1 + q - Math.sqrt(q * q + 2 * q), e = FIT.skinS * Math.pow(l / 550, FIT.lift), under = deep + ((1 - deep) ** 2 * e) / (1 + (1 - deep) * e); // the pale lining over the blood
    if (coat <= 1e-4) return saunderson(under);
    // keratin, bacteria and food between the papillae: white, or stained
    const S = 9.5 * Math.pow(l / 550, -0.7), K = 0.10 + 0.25 * Math.exp(-(l - 400) / 80) + yellow * 26 * Math.exp(-(l - 400) / 62);
    const a = 1 + K / S, c = Math.sqrt(a * a - 1), x = c * S * coat, coth = (Math.exp(2 * x) + 1) / (Math.exp(2 * x) - 1);
    return saunderson((1 - under * (a - c * coth)) / (a - under + c * coth));
  });
}
/** The colour of white paper under a lamp as this camera records it: `adapt` 1 is a perfect white balance. */
export function white(lamp: Lamp, adapt: number): RGB {
  const c = toRGB(xyz(null, LAMPS[lamp])).map((x) => Math.max(x, 0.02)), y = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  return c.map((x) => Math.pow(x / y, 1 - adapt)) as RGB;
}
export const LUT = { blood: 24, coat: 16, yellow: 6, b0: 0.004, b1: 0.14, coatMax: 0.40 };
/** A congested, red tongue is fed faster than it uses oxygen, so its blood is brighter (authored, not measured).
 * Every mixture of blood, coating and stain under one lamp, relative to white paper there; square-root coded, for the card. */
export function lut(lamp: Lamp): Uint8Array {
  const { blood, coat, yellow } = LUT, o = new Uint8Array(blood * yellow * coat * 4), w = toRGB(xyz(null, LAMPS[lamp])).map((x) => Math.max(x, 0.02));
  for (let z = 0; z < yellow; z++) for (let y = 0; y < coat; y++) for (let x = 0; x < blood; x++) {
    const f = LUT.b0 * Math.pow(LUT.b1 / LUT.b0, x / (blood - 1)), t = LUT.coatMax * (y / (coat - 1)) ** 2, c = toRGB(xyz(reflectance(f, t, z / (yellow - 1), 0.72 + 0.22 * Math.min(1, Math.max(0, (f - 0.048) / 0.04))), LAMPS[lamp])), i = (y * blood * yellow + z * blood + x) * 4;
    for (let k = 0; k < 3; k++) o[i + k] = Math.round(255 * Math.sqrt(Math.min(1, Math.max(0, c[k] / w[k]))));
    o[i + 3] = 255;
  }
  return o;
}
/** CIEDE2000. */
export function deltaE(a: RGB, b: RGB): number {
  const D = Math.PI / 180, C1 = Math.hypot(a[1], a[2]), C2 = Math.hypot(b[1], b[2]), cb = (C1 + C2) / 2, G = 0.5 * (1 - Math.sqrt(cb ** 7 / (cb ** 7 + 25 ** 7)));
  const a1 = (1 + G) * a[1], a2 = (1 + G) * b[1], c1 = Math.hypot(a1, a[2]), c2 = Math.hypot(a2, b[2]), h = (x: number, y: number): number => (x || y ? (Math.atan2(y, x) / D + 360) % 360 : 0), h1 = h(a1, a[2]), h2 = h(a2, b[2]);
  let dh = c1 * c2 === 0 ? 0 : h2 - h1; if (dh > 180) dh -= 360; else if (dh < -180) dh += 360;
  const dL = b[0] - a[0], dC = c2 - c1, dH = 2 * Math.sqrt(c1 * c2) * Math.sin((dh / 2) * D), L = (a[0] + b[0]) / 2, C = (c1 + c2) / 2;
  const H = c1 * c2 === 0 ? h1 + h2 : Math.abs(h1 - h2) <= 180 ? (h1 + h2) / 2 : h1 + h2 < 360 ? (h1 + h2 + 360) / 2 : (h1 + h2 - 360) / 2;
  const T = 1 - 0.17 * Math.cos((H - 30) * D) + 0.24 * Math.cos(2 * H * D) + 0.32 * Math.cos((3 * H + 6) * D) - 0.2 * Math.cos((4 * H - 63) * D);
  const SL = 1 + (0.015 * (L - 50) ** 2) / Math.sqrt(20 + (L - 50) ** 2), SC = 1 + 0.045 * C, SH = 1 + 0.015 * C * T, RT = -2 * Math.sqrt(C ** 7 / (C ** 7 + 25 ** 7)) * Math.sin(60 * D * Math.exp(-(((H - 275) / 25) ** 2)));
  return Math.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + RT * (dC / SC) * (dH / SH));
}
