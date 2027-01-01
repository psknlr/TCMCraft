/** Where the things on the treatment room's trolley lie, and a door for rooms built without one. All made here from simple shapes. */
import type { Stage } from "./stage.ts";
import { block, joined, moved, turned } from "./shapes.ts";
import { turn, type V3 } from "../core/math.ts";
import type { Shape } from "../core/render.ts";
const at = (s: Shape, d: V3): Shape => moved(s, (p) => [p[0] + d[0], p[1] + d[1], p[2] + d[2]]);
const TRAY = 0.845;
/** The room's own trolley (build/rooms.py, `trolley`), its middle on the floor at `c` and turned by `deg`: the places of
 * its things, by name. Only the hand gel is added here. */
export function trolley(s: Stage, c: V3, deg: number): Record<"hands" | "pack" | "bin" | "swab", V3> {
  const m = turn([0, 0, 1], (deg * Math.PI) / 180); m[12] = c[0]; m[13] = c[1]; m[14] = c[2];
  const q = { hands: [0.15, -0.11, 0.09], pack: [-0.12, -0.08, 0.02], swab: [-0.10, 0.13, 0.08], bin: [0.19, 0.10, 0.12] } as Record<"hands" | "pack" | "bin" | "swab", V3>, g = q.hands;
  s.prop(s.geo(at(turned([[0, 0], [0.032, 0], [0.034, 0.004], [0.034, 0.115], [0.028, 0.130], [0.013, 0.138], [0.013, 0.150], [0, 0.150]], 28), [g[0], g[1], TRAY])), { tint: [0.42, 0.62, 0.66], rough: 0.10, coat: 0.7 }, m);
  s.prop(s.geo(at(joined([turned([[0, 0], [0.010, 0], [0.010, 0.022], [0.004, 0.024], [0.004, 0.040], [0, 0.040]], 16), at(block(0.040, 0.012, 0.010), [0.012, 0, 0.044])]), [g[0], g[1], TRAY + 0.149])), { tint: [0.82, 0.83, 0.82], rough: 0.35 }, m);
  return Object.fromEntries(Object.entries(q).map(([k, v]) => [k, [c[0] + m[0] * v[0] + m[4] * v[1], c[1] + m[1] * v[0] + m[5] * v[1], TRAY + v[2]]])) as never;
}
/** A slatted door like the hall's, on a wall; `yaw` turns its face from -y. */
export function door(s: Stage, c: V3, yaw = 0): void {
  const w = 0.98, hh = 2.12, m = turn([0, 0, 1], yaw); m[12] = c[0]; m[13] = c[1]; m[14] = c[2];
  s.prop(s.geo(joined([...[-1, 1].map((k) => at(block(0.07, 0.10, hh), [k * (w / 2 + 0.035), -0.03, hh / 2])), at(block(w + 0.14, 0.10, 0.07), [0, -0.03, hh + 0.035])])), { tile: "oak" }, m).shadow = false;
  s.prop(s.geo(at(block(w, 0.03, hh), [0, -0.02, hh / 2])), { tint: [0.035, 0.075, 0.065], rough: 0.6 }, m).shadow = false;
  s.prop(s.geo(joined([...Array.from({ length: 15 }, (_, i) => at(block(0.046, 0.022, hh - 0.03), [-w / 2 + ((i + 0.5) * w) / 15, -0.045, hh / 2])), ...[0.1, hh - 0.08, 1.02].map((z) => at(block(w, 0.024, 0.10), [0, -0.052, z]))])), { tile: "walnut" }, m).shadow = false;
  s.prop(s.geo(at(turned([[0, 0], [0.008, 0], [0.008, 0.3], [0, 0.3]], 12), [w / 2 - 0.12, -0.10, 0.92])), { tile: "brass" }, m).shadow = false;
}
