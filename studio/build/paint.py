"""Paints a head and a body: colour, relief and roughness at each texel of the charts in skin.py."""
from skin import *

DERMIS = L([0.86, 0.70, 0.60])
MEL, HB = L([0.30, 0.50, 0.80]), L([0.05, 0.80, 0.62])


def pigment(m, h):
    return DERMIS * np.exp(-m[..., None] * MEL - h[..., None] * HB)


# Chinese skin measured with a spectrophotometer (Xiao et al. 2017, doi 10.1111/srt.12295): L*, a*, b* under D65
SKIN = dict(forehead=(56.4, 11.7, 16.3), cheek=(58.9, 11.4, 14.2), hand=(57.9, 9.3, 16.1), arm=(60.9, 7.0, 15.0))


def lab_rgb(c):
    """CIELAB (D65) to linear sRGB."""
    fy = (c[0] + 16) / 116
    f = L([fy + c[1] / 500, fy, fy - c[2] / 200])
    X = np.where(f > 6 / 29, f ** 3, 3 * (6 / 29) ** 2 * (f - 4 / 29)) * L([.9505, 1, 1.089])
    return L([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]]) @ X


def gain(o):
    """The two-pigment model gives how skin varies; its middle is set to the measured colour of a cheek. One gain for
    the whole person, so the neck has no seam."""
    c = L(SKIN["cheek"]) + [o.get("lighter", 0), 0, 0]
    return lab_rgb(c) / pigment(L([o["tone"]]), L([o.get("blood", .24) + .09 * o.get("ruddy", 1)]))[0]


class Surface:
    """A chart set at a size: each texel's place, normal and carried masks."""
    def __init__(self, mesh, parts, size, names):
        k = np.isin(mesh["part"], parts)
        self.f, self.uvq = mesh["f"][k], mesh["uv"][k]
        t, u = tris(self.f, self.uvq)
        T, B = raster(u, size)
        self.mask = T >= 0
        ti = t[np.maximum(T, 0)]
        v, n = mesh["v"], normals(mesh["v"], tris(mesh["f"], mesh["uv"])[0])
        self.P = np.einsum("...k,...kc->...c", B, v[ti])
        self.N = np.einsum("...k,...kc->...c", B, n[ti])
        E = np.einsum("...k,...kc->...c", B, mesh["extra"][ti])
        self.m = {nm: E[..., i] for i, nm in enumerate(names)}
        self.size, self.tri = size, t
        # the painters work on the texels that are covered, in one row; `sheet` puts a row back on the chart
        self.P2, self.v = self.P, mesh["v"]
        self.P2[~self.mask] = 0
        self.P, self.N = self.P[self.mask], self.N[self.mask]
        for nm in self.m:
            self.m[nm] = np.clip(self.m[nm][self.mask], 0, 1)

    def sheet(self, row, fill=0.0):
        out = np.full(self.mask.shape + row.shape[1:], fill, np.float32)
        out[self.mask] = row
        return out


class Face:
    """Places on this face, in Blender metres."""
    def __init__(self, v, jo):
        self.eye = {s: to_b(jo[f"eye.{s}"][0]) for s in "LR"}
        body = np.unique(base()["f"][group_faces("body")])
        p = to_b(v[body])
        mid = p[np.abs(p[:, 0]) < 0.004]
        ez = self.eye["L"][2]
        n = mid[(mid[:, 2] < ez - 0.02) & (mid[:, 2] > ez - 0.07)]
        self.nose = n[n[:, 1].argmin()]
        lip = to_b(v[target("mouth/mouth-upperlip-volume-incr")[0]])
        low = to_b(v[target("mouth/mouth-lowerlip-volume-incr")[0]])
        self.mouth = L([0, min(lip[:, 1].min(), low[:, 1].min()), (np.median(lip[:, 2]) + np.median(low[:, 2])) / 2])
        self.corner = np.abs(lip[:, 0]).max()
        self.top = p[:, 2].max()
        self.chin = self.mouth[2] - (self.nose[2] - self.mouth[2]) * 1.35
        front = p[(p[:, 1] < self.eye["L"][1] + 0.03) & (p[:, 2] > ez - 0.2)]
        self._f = front
        self._k = cKDTree(front[:, [0, 2]])

    def on(self, pts, n=60):
        """A curve given as (x, z) drawn on the front of the face."""
        pts = L(pts, float)
        s = np.linspace(0, 1, len(pts))
        t = np.linspace(0, 1, n)
        q = np.stack([np.interp(t, s, pts[:, k]) for k in (0, 1)], 1)
        k = np.ones(9) / 9
        if n > 20:
            q = np.stack([np.convolve(np.pad(q[:, c], 4, "edge"), k, "valid") for c in (0, 1)], 1)
        d, i = self._k.query(q, k=4)
        w = 1 / (d + 1e-5)
        y = (self._f[i, 1] * w).sum(1) / w.sum(1)
        if n > 40:
            y = np.convolve(np.pad(y, 7, "edge"), np.ones(15) / 15, "valid")
        return np.stack([q[:, 0], y, q[:, 1]], 1)


def crease(P, curve, width, depth, h, taper=0.25):
    """Press a line into the relief, softer at its ends, with the small swell of skin either side of it."""
    lo, hi = curve.min(0) - width * 6, curve.max(0) + width * 6
    w = np.nonzero(((P > lo) & (P < hi)).all(1))[0]
    out = np.zeros(len(P), np.float32)
    d, i = cKDTree(curve).query(P[w], workers=4, distance_upper_bound=width * 6)
    ok = np.isfinite(d)
    w, d, t = w[ok], d[ok], i[ok] / (len(curve) - 1)
    k = np.minimum(1, np.minimum(t, 1 - t) / taper) ** 0.7
    k = k * np.clip(0.8 + 0.5 * noise(P[w], 90, 77), 0.2, 1.2)
    g = np.exp(-(d / width) ** 2)
    h[w] += depth * k * (0.35 * np.exp(-((d - 2.2 * width) / (1.2 * width)) ** 2) - g)
    out[w] = g * k
    return out


def head(s, F, o, jo):
    """o: tone (melanin), age 0..1 of wrinkling, beard 0..1, sallow, seed."""
    P, m, sd = s.P, s.m, o.get("seed", 1)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    ax = np.abs(x)
    ez, mz, nz = F.eye["L"][2], F.mouth[2], F.nose[2]
    lips = smooth(0.50, 0.68, m["lips"] + 0.05 * fbm(P, 260, 2, 77))
    if o.get("rim") is not None:        # an open mouth shows the lips to their inner edge
        lips = np.maximum(lips, smooth(0.0056, 0.0034, cKDTree(o["rim"]).query(P, workers=4)[0]))
    # ---- pigment
    mel = np.full(x.shape, o["tone"], np.float32)
    hb = np.full(x.shape, o.get("blood", 0.24), np.float32)
    big, mid, fine = fbm(P, 28, 4, sd), fbm(P, 140, 4, sd + 1), fbm(P, 700, 3, sd + 2)
    mel += 0.22 * big + 0.17 * mid + 0.10 * fine
    hb += 0.15 * fbm(P, 45, 4, sd + 3) + 0.14 * fbm(P, 260, 3, sd + 4) + 0.08 * fbm(P, 1300, 2, sd + 5) - .03
    brow_ = smooth(ez + .014, ez + .030, z)          # the forehead: browner and redder than the cheek
    mel += 0.13 * brow_
    hb += 0.10 * brow_
    dn = np.linalg.norm(P - F.nose, axis=-1)
    hb += 0.30 * np.exp(-(dn / 0.017) ** 2) * o.get("ruddy", 1)
    for sx in (-1, 1):
        c = L([sx * 0.043, F.nose[1] + 0.028, nz + 0.004])
        hb += 0.24 * o.get("ruddy", 1) * np.exp(-(np.linalg.norm(P - c, axis=-1) / 0.022) ** 2) * (1 + 0.9 * mid)
        e = F.eye["L" if sx > 0 else "R"]
        de = np.linalg.norm((P - e - [sx * 0.004, 0, -0.012]) / [1.35, 3, 0.75], axis=-1)
        bag = np.exp(-(de / 0.012) ** 2)
        mel += o.get("bags", 0.25) * bag
        hb += 0.14 * bag
        dl = np.linalg.norm((P - e - [0, 0, 0.004]) / [1.5, 3, 0.8], axis=-1)
        mel += 0.12 * np.exp(-(dl / 0.013) ** 2)
        # the lid margin, thin and red
    rim = smooth(0.55, 0.95, m["lid"])
    hb += 0.16 * rim
    hb += 0.30 * smooth(0.55, 0.95, m["ear"])
    # freckles and age spots
    r = np.random.default_rng(sd)
    pts = P
    up = pts[(pts[:, 2] > mz - 0.02) & (pts[:, 1] < F.eye["L"][1] + 0.07)]
    for n, rad, k in ((int(70 * o["age"]) + 20, 0.0011, 0.22), (int(12 * o["age"]) + 1, 0.0028, 0.30), (2, 0.0009, 1.3)):
        sites = up[r.integers(0, len(up), n)]
        d, i = cells(P, sites, 1)
        rr = rad * (0.6 + r.random(n))[i]
        mel += k * (0.5 + r.random(n))[i] * smooth(1.3, 0.6, d / rr * (1 + 0.35 * fine))
    col = pigment(np.clip(mel, 0.1, 6), np.clip(hb, 0.02, 3))
    col = col * gain(o)
    # shaved beard: dark roots seen through the skin
    if o.get("beard"):
        jaw = smooth(0.0, 0.012, nz - 0.010 - z) * smooth(F.chin - 0.052, F.chin - 0.012, z) * smooth(F.eye["L"][1] + 0.105, F.eye["L"][1] + 0.075, y)
        cheek = smooth(-0.006, 0.012, (mz + 0.004 + np.maximum(0, ax - 0.03) * 0.75) - z)
        lipz = np.exp(-((ax) / 0.030) ** 4) * smooth(nz - 0.005, nz - 0.013, z) * smooth(mz - 0.001, mz + 0.004, z)
        b = np.clip(jaw * np.maximum(cheek, lipz), 0, 1) * (1 - smooth(0.02, 0.25, m["lips"])) * (0.75 + 0.35 * mid)
        if o.get("join") is not None:            # it has thinned out before the neck's own sheet begins
            b = b * smooth(.003, .024, cKDTree(o["join"]).query(P, workers=4)[0])
        roots, _, _, _ = scatter(s.v, s.tri, 4.2e5, sd)
        d, _ = cells(P, roots, 1)
        dot = smooth(0.00042, 0.00016, d)
        b *= o["beard"]
        col = col * (1 - 0.13 * b[..., None]) + 0.13 * b[..., None] * L([0.20, 0.22, 0.25])
        col = col * (1 - (0.55 * b * dot)[..., None]) + (0.55 * b * dot)[..., None] * L([0.05, 0.045, 0.045])
    if getattr(s, "scalp", None) is not None:
        roots, _, _, _ = scatter(s.v, s.tri, 1.6e6, sd + 31)
        d, _ = cells(P, roots, 1)
        k = s.scalp * (0.62 + 0.38 * smooth(0.0006, 0.0002, d))
        col = col * (1 - k[..., None]) + k[..., None] * L([0.045, 0.034, 0.028])
    # lips
    lc = pigment(np.full(x.shape, 0.55 * o["tone"]) + 0.12 * fbm(P, 300, 3, sd + 9), o.get("lipblood", 0.75) + 0.16 * fbm(P, 220, 3, sd + 8))
    lc = lc * gain(o)
    lc = lc * (1 - 0.18 * np.exp(-((z - mz) / 0.0018) ** 2))[..., None]
    edge = np.clip(lips * (1 + 0.25 * mid), 0, 1)
    col = col * (1 - edge[..., None]) + lc * edge[..., None]
    # ---- relief, metres
    h = np.zeros(x.shape)
    a = o["age"]
    e = F.eye["L"]
    lines = 0
    for k, dz in enumerate((0.030, 0.040, 0.051, 0.060)):
        w = 0.052 - 0.006 * abs(k - 1.3)
        q = [(t * w, e[2] + dz + 0.004 * np.cos(t * 2.2 + k) - 0.004 * t * t + 0.0012 * np.sin(7 * t + 2.1 * k)) for t in np.linspace(-1, 1, 25)]
        lines = lines + crease(P, F.on(q, 240), 0.0011, 0.00034 * a * (0.8, 1.1, 0.8, 0.45)[k], h)
    for sx in (-1, 1):
        lines = lines + crease(P, F.on([(sx * 0.0075, e[2] + 0.010), (sx * 0.0085, e[2] + 0.018), (sx * 0.0070, e[2] + 0.028)]), 0.0010, 0.00032 * a, h)
        ex = sx * 0.049
        for k, ang in enumerate((34, 14, -6, -26)):
            t = np.radians(ang)
            q = [(ex + sx * r2 * np.cos(t), e[2] - 0.002 + r2 * np.sin(t) - 0.12 * r2 * (k - 1.5) * r2 * 60) for r2 in np.linspace(0, 0.017 + 0.003 * (k % 2), 12)]
            lines = lines + crease(P, F.on(q, 80), 0.0007, 0.00034 * a, h)
        for k, (dz, dep) in enumerate(((-0.0125, 0.00040), (-0.0175, 0.00032))):
            q = [(sx * (0.031 + 0.017 * t), e[2] + dz + 0.0048 * t * t - 0.001 * sx * t * 0) for t in np.linspace(-1, 0.9, 20)]
            lines = lines + crease(P, F.on(q, 120), 0.0009, dep * (0.3 + 0.7 * a), h)
        q = [(sx * 0.0195, nz + 0.003), (sx * 0.0255, nz - 0.006), (sx * 0.0300, mz + 0.012), (sx * 0.0325, mz + 0.001), (sx * 0.0325, mz - 0.008)]
        lines = lines + crease(P, F.on(q, 160), 0.0016, 0.00075 * (0.25 + 0.75 * a), h)
        q = [(sx * (F.corner + 0.0005), mz - 0.002), (sx * (F.corner + 0.003), mz - 0.008), (sx * (F.corner + 0.0035), mz - 0.016)]
        lines = lines + crease(P, F.on(q, 80), 0.0011, 0.00045 * a, h)
    col = col * (1 - 0.10 * np.clip(lines, 0, 1)[..., None] * L([0.7, 1, 1.1]))
    # lips: fine upright folds
    th = np.abs(np.sin((x + 0.0012 * fbm(P, 200, 2, sd + 6)) * 2 * np.pi / 0.0023))
    h -= lips * 0.00012 * (1 - th) ** 2
    # pores: big on nose and cheeks, fine criss-cross elsewhere
    roots, _, _, _ = scatter(s.v, s.tri, 1.7e6, sd + 5)
    d, _ = cells(P, roots, 2)
    f1, f2 = d[..., 0], d[..., 1]
    zone = np.clip(np.exp(-(dn / 0.030) ** 2) + 0.75 * np.exp(-((ax - 0.030) / 0.020) ** 2 - ((z - nz - 0.004) / 0.022) ** 2) * (y < F.eye["L"][1] + 0.01) + 0.25, 0, 1.1)
    pore = smooth(0.00036, 0.00008, f1)
    h -= (1 - lips) * pore * 0.000125 * zone
    h += (1 - lips) * 0.000036 * (smooth(0, 0.0003, f2 - f1) - 1)
    h += (1 - lips) * 0.00005 * fbm(P, 900, 3, sd + 7) + 0.00014 * fbm(P, 180, 3, sd + 10)
    col = col * (1 - 0.20 * (pore * zone * (1 - lips))[..., None] * L([.8, 1, 1.1]))
    # ---- gloss: oilier forehead and nose, matt cheeks, moist lips
    T = np.exp(-(dn / 0.028) ** 2) + np.exp(-(ax / 0.030) ** 2) * smooth(e[2] + 0.012, e[2] + 0.030, z) * smooth(F.top - 0.02, F.top - 0.06, z)
    rough = 0.48 - 0.15 * np.clip(T, 0, 1) - 0.14 * lips + 0.05 * mid + 0.06 * pore
    col = col * L(o.get("cast", (1, 1, 1)))
    return np.clip(col, 0.004, 1), h, np.clip(rough, 0.25, 0.8)


def palms(P, N, jo):
    """Each hand's palm: how far each texel faces out of it (0..1), and the creases that fold there, from its joints."""
    side, lines = np.zeros(len(P), np.float32), []
    for sd, k in (("L", 1), ("R", -1)):
        J = {n: to_b(jo[f"{n}.{sd}"][0]) for n in ("wrist", "finger1-2", "finger2-1", "finger3-1", "finger5-1", "lowerarm01")}
        W, I, M, Q = J["wrist"], J["finger2-1"], J["finger3-1"], J["finger5-1"]
        n = np.cross(I - W, Q - W) * k
        n /= np.linalg.norm(n)
        near = np.linalg.norm(P - (W + M) / 2, axis=1) < .16
        beyond = ((P - W) @ (M - W)) / ((M - W) @ (M - W))
        near &= (beyond > -.35) & (P[:, 0] * k > 0)
        if near.sum() < 50:
            continue
        # the palm looks away from the knuckles: the thumb's pad lies on that side of the four fingers' plane
        if (J["finger1-2"] - W) @ n < 0:
            n = -n
        f = smooth(-.15, .45, N @ n) * near * smooth(-.12, .06, beyond)
        side = np.maximum(side, f)
        kP = P[near & (N @ n > .25)]
        t = cKDTree(kP)
        def on(q, m=120):
            q = np.array(q, float)
            u = np.linspace(0, 1, m)
            x = np.stack([np.interp(u, np.linspace(0, 1, len(q)), q[:, i]) for i in (0, 1)], 1)
            for _ in range(12):
                x[1:-1] = (x[:-2] + 2 * x[1:-1] + x[2:]) / 4
            c = W + (M - W) * x[:, :1] + (Q - I) * (x[:, 1:] - .38) + n * .012
            c = kP[t.query(c)[1]]
            for _ in range(6):
                c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
            return c
        lines += [(on([(.78, 1.12), (.80, .80), (.86, .48), (.97, .22)]), .0011, .00058),        # under the fingers
                  (on([(.72, -.10), (.68, .22), (.58, .55), (.44, .88)]), .0011, .00058),        # across the palm
                  (on([(.74, -.12), (.62, .16), (.40, .30), (.18, .32), (.04, .26)]), .0013, .00064),   # round the thumb's pad
                  (on([(-.03, -.05), (-.045, .40), (-.03, .92)]), .0010, .00070), (on([(-.10, .0), (-.115, .42), (-.10, .86)]), .0008, .00035)]
        for fi in (2, 3, 4, 5):
            a = [to_b(jo[f"finger{fi}-{g}.{sd}"][0]) for g in (1, 2, 3)] + [to_b(jo[f"finger{fi}-3.{sd}"][1])]
            for g, w_ in ((1, .0008), (2, .0008)):
                d = a[g + 1] - a[g - 1]
                d /= np.linalg.norm(d)
                ac = np.cross(d, n)
                for off in (-.0011, .0011):
                    c = a[g] + d * off + np.linspace(-.0085, .0085, 40)[:, None] * ac + n * .006
                    c = kP[t.query(c)[1]]
                    lines.append((c, w_, .00038))
    return side, lines


def backs(P, N, jo, sd=1):
    """The living detail of each hand, from its joints: nails, the folds over the knuckles, tendons and veins.
    Returns per texel: nail plate 0..1, how far along it (0 root .. 1 free edge), its rim, relief in metres, redness,
    vein colour, and how much of a hand's back this is."""
    n_ = len(P)
    plate, along, rim, h, red, vein, back = (np.zeros(n_, np.float32) for _ in range(7))
    for s_, k in (("L", 1), ("R", -1)):
        j = lambda b, t=0: to_b(jo[f"{b}.{s_}"][t])
        W, I, M, R, Q = j("wrist"), j("finger2-1"), j("finger3-1"), j("finger4-1"), j("finger5-1")
        up = np.cross(I - W, Q - W)
        up /= np.linalg.norm(up)
        if (j("finger1-2") - W) @ up > 0:        # away from the thumb's pad
            up = -up
        near = np.nonzero((np.linalg.norm(P - (W + M) / 2, axis=1) < .17) & (P[:, 0] * k > 0) & (((P - W) @ (M - W)) / ((M - W) @ (M - W)) > -.5))[0]
        if len(near) < 50:
            continue
        p, nn = P[near], N[near]
        tone = noise(p, 700, sd + 3)
        ax = M - W
        ln = np.linalg.norm(ax)
        ax = ax / ln
        side = (Q - I) - ax * ((Q - I) @ ax)
        wid = np.linalg.norm(side)
        side /= wid
        u, w = (p - W) @ ax / ln, (p - W) @ side
        dors = smooth(.05, .55, nn @ up)
        back[near] = np.maximum(back[near], dors * smooth(-.35, .05, u))
        hh, rr, vv = np.zeros(len(p)), np.zeros(len(p)), np.zeros(len(p))
        web = lambda a, b, f: W + (a - W) * f * .5 + (b - W) * f * .5
        # tendons fan from the wrist to the knuckles
        for a in (I, M, R, Q):
            d = (a - W) - ax * 0
            L_ = np.linalg.norm(d)
            d = d / L_
            t = (p - W) @ d / L_
            off = np.linalg.norm(np.cross(p - W - up * ((p - W) @ up)[:, None], d), axis=1)
            hh += .00055 * np.exp(-(off / .0021) ** 2) * smooth(.30, .55, t) * smooth(1.02, .86, t) * dors
        # veins: two arches fed from between the fingers
        r = np.random.default_rng(sd + (5 if k > 0 else 9))
        g = lambda *q: np.array([W + ax * ln * a + side * wid * b for a, b in q])
        wob = lambda c, m=140: np.stack([np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(c)), c[:, i]) for i in range(3)], 1)
        nets = [g((.93, -.18), (.80, -.10), (.62, -.12), (.46, -.02), (.28, -.10), (.05, -.20), (-.2, -.22)),
                g((.94, .14), (.80, .10), (.66, .20), (.52, .16), (.46, -.02)),
                g((.90, .46), (.76, .40), (.60, .44), (.42, .34), (.22, .36), (.02, .28), (-.2, .20)),
                g((.66, .20), (.60, .44)), g((.70, -.52), (.52, -.44), (.36, -.30), (.28, -.10))]
        for i, c in enumerate(nets):
            c = wob(c)
            for _ in range(14):
                c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
            t = np.linspace(0, 1, len(c))
            c = c + side * (.0022 * np.sin(t * (9 + 2 * i) + r.random() * 6))[:, None] + ax * (.0016 * np.sin(t * 13 + r.random() * 6))[:, None]
            flat = lambda a: a - up * (a @ up)[:, None]
            d, _ = cKDTree(flat(c)).query(flat(p), workers=4)
            wd = .0016 * (1 - .25 * (i in (1, 3)))
            fade = dors * smooth(-.30, .0, u) * smooth(1.0, .84, u) * (.7 + .3 * noise(p, 60, sd + i))
            hh += .00048 * np.exp(-(d / wd) ** 2) * fade
            vv = np.maximum(vv, np.exp(-(d / (wd * 1.5)) ** 2) * fade)
        # fingers
        pl, al, ri = np.zeros(len(p)), np.zeros(len(p)), np.zeros(len(p))
        for fi in (1, 2, 3, 4, 5):
            a = [j(f"finger{fi}-{g_}") for g_ in ((2, 3) if fi == 1 else (1, 2, 3))] + [to_b(jo[f"finger{fi}-3.{s_}"][1])]
            e = a[-1] - a[-2]
            le = np.linalg.norm(e)
            e = e / le
            # which way this finger's nail looks: across its own bend; the thumb is turned towards the fingers
            z = up if fi > 1 else up * .55 - side * .83
            z = z - e * (z @ e)
            z /= np.linalg.norm(z)
            x = np.cross(e, z)
            q = p - a[-2]
            t, c_ = q @ e, q @ x
            tip = np.linalg.norm(q - e * np.clip(t, 0, le)[:, None], axis=1) < .013
            tm = t[tip & (t > 0)].max() if (tip & (t > 0)).any() else le
            NL, NW = {1: (.0145, .0068), 2: (.0118, .0054), 3: (.0124, .0056), 4: (.0118, .0053), 5: (.0096, .0044)}[fi]
            t1 = tm - .0024
            t0 = t1 - NL
            face_ = smooth(.12, .42, nn @ z) * tip * (np.abs(c_) < .02)
            cu = (t - (t0 + t1) / 2) / (NL / 2)
            wu = c_ / NW
            shape_ = np.where(cu < 0, (np.abs(wu) ** 2.6 + np.abs(cu) ** 2.6), np.maximum(np.abs(wu) ** 5, 0) + np.maximum(cu, 0) ** 6 * (1 - .10 * (1 - wu ** 2)))
            m_ = smooth(1.10, .94, shape_) * face_ * smooth(t1 + .0007, t1 - .0001, t)
            pl = np.maximum(pl, m_)
            al = np.where(m_ > .02, np.clip((t - t0) / NL, 0, 1), al)
            ri = np.maximum(ri, np.exp(-((shape_ - 1.10) / .13) ** 2) * face_ * smooth(.95, .6, cu))
            hh += face_ * .00028 * np.exp(-((shape_ - 1.42) / .28) ** 2) * smooth(.9, .4, cu)       # the fold of skin round the nail
            tf = np.linalg.norm(q - e * np.clip(t, 0, le)[:, None], axis=1) < .012
            rr += .16 * tf * smooth(tm - .016, tm - .002, t)
            # folds over the joints
            for b, (gi, half, many, dep) in enumerate(((1, .0066, 6, .00062), (2, .0038, 4, .00042)) if fi > 1 else ((1, .0050, 5, .00048),)):
                c0 = a[gi]
                e2 = a[gi + 1] - a[gi - 1]
                e2 = e2 / np.linalg.norm(e2)
                z2 = z - e2 * (z @ e2)
                z2 /= np.linalg.norm(z2)
                q2 = p - c0
                t2, x2 = q2 @ e2, q2 @ np.cross(e2, z2)
                on = (np.linalg.norm(q2, axis=1) < .017) * smooth(.10, .55, nn @ z2)
                g2 = 0
                for i in range(many):
                    u2 = (i / (many - 1) * 2 - 1)
                    bow = u2 * half * (1 - .55 * (x2 / .009) ** 2) + .0005 * np.sin(x2 * 900 + i * 2.3 + fi) + .0004 * tone
                    g2 = g2 + np.exp(-((t2 - bow) / .00050) ** 2) * (1 - .45 * abs(u2)) * smooth(.0095, .0050, np.abs(x2)) * (.65 + .5 * noise(p, 420, sd + i))
                hh -= dep * on * np.clip(g2, 0, 1.2)
                rr += on * (.10 * np.exp(-(t2 / (half * 1.2)) ** 2) + .10 * np.clip(g2, 0, 1))
        for a in (I, M, R, Q):                   # the knuckles themselves: redder, finely netted
            d = np.linalg.norm(p - a - up * ((p - a) @ up)[:, None], axis=1)
            rr += .13 * np.exp(-(d / .008) ** 2) * dors
        plate[near], along[near], rim[near] = np.maximum(plate[near], pl), np.where(pl > .02, al, along[near]), np.maximum(rim[near], ri)
        h[near] += hh
        red[near] += rr
        vein[near] = np.maximum(vein[near], vv)
    return plate, along, rim, h, red, vein, back


def body(s, o, jo, face=None):
    P, m, sd = s.P, s.m, o.get("seed", 1) + 40
    mel = o["tone"] * o.get("back", 1.14) + 0.20 * fbm(P, 11, 4, sd) + 0.10 * fbm(P, 90, 4, sd + 1) + 0.05 * fbm(P, 500, 3, sd + 2)
    hb = o.get("blood", 0.24) * 0.95 + 0.10 * fbm(P, 16, 4, sd + 3) + 0.07 * fbm(P, 160, 4, sd + 4) + 0.03 * fbm(P, 900, 2, sd + 5)
    sun = m["arm"] * o.get("sun", 0.35)
    mel = mel + sun * (0.55 + 0.5 * fbm(P, 24, 3, sd + 21) + 0.35 * np.clip(s.N[..., 2] * .5 - s.N[..., 1] * .1, -.5, .6))
    # veins on the back of the hand and the inner forearm: bluish, faint
    ve = smooth(0.10, 0.02, np.abs(fbm(P * L([1, 1, .35]), 46, 2, sd + 22))) * m["arm"] * 0.55 * (1 - m["hand"])
    hand = m["hand"]
    plate, along, rim, fine_h, red, vein, back = backs(P, s.N, jo, sd)
    ve = np.maximum(ve, vein)
    hb = hb + red * (.8 + .4 * fbm(P, 220, 3, sd + 41)) + hand * .07 * fbm(P, 420, 3, sd + 42)
    mel = mel + hand * back * (.10 * fbm(P, 260, 3, sd + 43) + .25 * red)
    hb = hb - 0.09 * m["arm"] + 0.05 * hand
    palm, folds = palms(P, s.N, jo)
    mel = mel * (1 - 0.34 * palm)               # the palm hardly browns; its blood shows
    hb = hb + 0.20 * palm + 0.14 * palm * fbm(P, 60, 3, sd + 31)
    ve = ve * (1 - 0.8 * palm)
    r = np.random.default_rng(sd)
    pts = P
    for n, rad, k in ((260, 0.0009, 0.30), (45, 0.0020, 0.5), (16, 0.0016, 1.7), (5, 0.0028, 1.6)):
        sites = pts[r.integers(0, len(pts), n)]
        d, i = cells(P, sites, 1)
        rr = rad * (0.6 + 0.8 * r.random(n))[i]
        mel = mel + k * o.get("moles", 1) * (0.5 + r.random(n))[i] * smooth(1.25, 0.7, d / rr) * (1 - palm) * (1 - hand * (1 - .7 * o["age"]) * (rad > .001))
    for c, rad, k in o.get("spots", []):
        d = np.linalg.norm(P - L(c), axis=-1)
        mel = mel + k * smooth(1.25, 0.75, d / rad * (1 + 0.25 * fbm(P, 500, 2, sd + 8)))
    for c, rad, k in o.get("red", []):
        d = np.linalg.norm(P - L(c), axis=-1)
        hb = hb + k * smooth(1.15, 0.7, d / rad * (1 + 0.18 * fbm(P, 60, 3, sd + 9))) * (0.85 + 0.3 * fbm(P, 200, 3, sd + 11))
    for c, w, k, ax in o.get("bands", []):       # where a waistband pressed, or the sun reached
        d = (P - L(c)) @ L(ax)
        hb = hb + k * np.exp(-(d / w) ** 2) * (0.7 + 0.5 * fbm(P, 70, 3, sd + 12))
    col = pigment(np.clip(mel, 0.1, 6), np.clip(hb, 0.02, 3))
    col = col * gain(o)
    col = col * (1 - 0.13 * ve[..., None] * L([1.25, 0.75, 0.55]))
    h = fine_h + 0.00022 * fbm(P, 110, 3, sd + 6) + 0.00005 * fbm(P, 800, 3, sd + 7)
    roots, _, _, _ = scatter(s.v, s.tri, 2.2e5, sd + 5)
    d, _ = cells(P, roots, 2)
    f1, f2 = d[..., 0], d[..., 1]
    h -= 0.00006 * smooth(0.0007, 0.0001, f1)
    h += 0.00004 * (smooth(0, 0.0008, f2 - f1) - 1)
    for line, w, dep in list(o.get("lines", [])) + folds:
        g = crease(P, L(line), w, dep, h, 0.3)
        col = col * (1 - (0.34 * palm + 0.16 * (1 - palm))[..., None] * np.clip(g, 0, 1)[..., None] * L([0.7, 1, 1.1]))
    rough = 0.55 + 0.05 * fbm(P, 90, 3, sd + 1)
    if plate.max() > 0:
        # the back of a hand is netted with fine lines; its pores are few
        roots, _, _, _ = scatter(s.v, s.tri, 1.0e6, sd + 15)
        w = np.nonzero(hand > .3)[0]
        d, _ = cells(P[w], roots, 2)
        net = smooth(.00030, 0, d[..., 1] - d[..., 0])
        h[w] -= .000045 * net * hand[w]
        col[w] *= 1 - (.05 * net * hand[w])[..., None]
        # nails: the bed's blood under a clear plate, a pale moon at the root, a white free edge
        bed = pigment(np.full(len(P), .50 * o["tone"]), .46 + .05 * fbm(P, 300, 2, sd + 51)) * gain(o)
        moon = smooth(.24, .15, along) * .45
        free = smooth(.885, .925, along)
        nail = bed * (1 - moon[..., None]) + L([.62, .50, .44]) * moon[..., None]
        nail = nail * (1 - .12 * smooth(.80, .88, along) * (1 - free))[..., None]
        nail = nail * (1 - free[..., None] * .85) + L([.66, .58, .48]) * free[..., None] * .85
        k = plate[..., None]
        col = col * (1 - .30 * rim[..., None] * L([.8, 1, 1.05]))
        col = col * (1 - k) + nail * k
        h = h * (1 - .94 * plate) - .00022 * rim + plate * (.00020 + .000012 * fbm(P, 900, 2, sd + 52))
        rough = rough * (1 - plate) + plate * .27 - .05 * hand * (1 - plate)
    return np.clip(col, 0.004, 1), h, np.clip(rough, 0.22, 0.8)
