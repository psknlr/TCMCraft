"""Hair, brows and lashes as strands: each a line of points with a width, grown along the head's own surface."""
import numpy as np
from fields import *


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


class Scalp:
    def __init__(self, v, tri, n, F):
        self.v, self.tri, self.n, self.F = v, tri, n, F
        self.k = cKDTree(v)
        e = (F.eye["L"] + F.eye["R"]) / 2
        self.c = np.array([0, e[1] + 0.092, e[2] + 0.028])   # middle of the skull

    def near(self, p):
        d, i = self.k.query(p, k=3, workers=4)
        w = 1 / (d + 1e-5)
        w /= w.sum(1, keepdims=True)
        s, n = (self.v[i] * w[..., None]).sum(1), unit((self.n[i] * w[..., None]).sum(1))
        return ((p - s) * n).sum(1), n

    def azimuth(self, p):
        return np.degrees(np.arctan2(np.abs(p[:, 0]), -(p[:, 1] - self.c[1])))

    def line(self, p, ctrl):
        """height above the hairline (metres); ctrl: (azimuth from the front, height over the eyes)."""
        a, h = np.array(ctrl, float).T
        return p[:, 2] - self.F.eye["L"][2] - np.interp(self.azimuth(p), a, h)

    def roots(self, n, ctrl, seed, soft=0.006, extra=None):
        t = self.tri
        up = self.v[t].mean(1)
        t = t[self.line(up, ctrl) > -0.012]
        a = np.linalg.norm(np.cross(self.v[t[:, 1]] - self.v[t[:, 0]], self.v[t[:, 2]] - self.v[t[:, 0]]), axis=1).sum() / 2
        p, _, _, _ = scatter(self.v, t, n * 1.5 / a, seed)
        r = np.random.default_rng(seed)
        h = self.line(p, ctrl) + 0.0035 * fbm(p, 120, 3, seed)
        keep = r.random(len(p)) < smooth(-soft, soft * 1.7, h) ** 1.4
        if extra is not None:
            keep &= r.random(len(p)) < extra(p)
        return p[keep][:n]

    def grow(self, p, flow, length, steps, lift, seed, gravity=0.0, stiff=0.6, curl=0.0, hug=0.0004, cap=None):
        """March each strand from its root: along `flow` (projected on the skin), rising by `lift`, falling back to
        rest `hug`..lift above the scalp."""
        r = np.random.default_rng(seed)
        L = length[:, None] / (steps - 1)
        _, n = self.near(p)
        out = [p.copy()]
        q = p + n * 0.0002
        d = unit(unit(flow(q) - (flow(q) * n).sum(1, keepdims=True) * n) + n * lift[:, None])
        side = unit(np.cross(d, n))
        ph = r.random(len(p)) * 6.28
        for s in range(1, steps):
            q = q + d * L
            h, n = self.near(q)
            low = np.maximum(hug - h, 0)
            q = q + n * low[:, None]
            if cap is not None:
                q = q - n * np.maximum(h - cap, 0)[:, None] * 0.8
            f = flow(q)
            f = unit(f - (f * n).sum(1, keepdims=True) * n)
            t = s / (steps - 1)
            want = unit(f + n * (lift * (1 - 1.6 * t))[:, None] + [0, 0, -gravity * t] + side * (curl * np.sin(ph + t * 5))[:, None])
            d = unit(d * stiff + want * (1 - stiff))
            out.append(q.copy())
        return np.stack(out, 1)


def clump(S, size, k, seed):
    """Draw neighbouring strands together towards their tips."""
    r = np.random.default_rng(seed)
    c = r.choice(len(S), max(1, int(len(S) / size)), replace=False)
    _, i = cKDTree(S[c, 0]).query(S[:, 0], workers=4)
    t = np.linspace(0, 1, S.shape[1])[None, :, None]
    lead = S[c][i]
    off = S[:, :1] - lead[:, :1]
    kk = (k * (0.5 + r.random(len(S))))[:, None, None]
    return S * (1 - kk * t ** 1.4) + (lead + off * (1 - 0.75 * t)) * kk * t ** 1.4


# the hairline: height over the eyes against the angle round the skull from the front
CTRL = {
    'man': lambda recede: [(0, .060 + recede), (18, .061 + recede), (32, .066 + recede * 1.3), (46, .052), (58, .034), (70, .004), (77, -.016), (84, -.014), (90, .012), (112, .014), (126, .000), (142, -.034), (160, -.050), (180, -.054)],
    'tied': lambda recede: [(0, .056), (18, .056), (34, .050), (48, .036), (60, .016), (70, -.006), (78, -.012), (86, .008), (112, .014), (126, .000), (142, -.036), (160, -.056), (180, -.060)],
}


def tan_hair(sc, n=24000, seed=5, thin=0.0, long=0.036, recede=0.0):
    """A middle-aged man's short cut, parted on his left."""
    ctrl = CTRL['man'](recede)
    crown = np.array([0.006, sc.c[1] + 0.050, sc.c[2] + 0.082])
    def bald(p):
        return 1 - thin * np.exp(-(np.linalg.norm(p - crown, axis=1) / 0.045) ** 2) - thin * 0.5 * smooth(0.02, 0.0, sc.line(p, ctrl)) * (sc.azimuth(p) < 50)
    p = sc.roots(n, ctrl, seed, extra=bald)
    r = np.random.default_rng(seed)
    rel = p - sc.c
    top = smooth(0.045, 0.085, rel[:, 2])
    part = 0.030
    def flow(q):
        e = q - sc.c
        t = smooth(0.040, 0.080, e[:, 2])[:, None]
        sgn = np.tanh((e[:, 0] - part) / .007)
        over = np.stack([sgn * 1.0, -0.35 - 0.5 * smooth(0.0, -0.08, e[:, 1]), np.zeros(len(e))], 1)
        away = unit(q - crown) * [1, 1, 1]
        down = np.stack([np.zeros(len(e)), 0.45 * np.ones(len(e)), -np.ones(len(e))], 1)
        back = smooth(0.02, 0.07, e[:, 1])[:, None]
        return unit(over * t * (1 - back) + down * (1 - t) + away * 0.9 * back)
    ln = (0.007 + (long - 0.007) * top) * (0.75 + 0.5 * r.random(len(p))) * np.interp(sc.line(p, ctrl), [-.006, .014], [.40, 1])
    lift = 0.24 + 0.26 * top * r.random(len(p)) + 0.08 * r.random(len(p))
    S = sc.grow(p, flow, ln, 6, lift, seed, gravity=0.35, stiff=0.55, curl=0.07, cap=0.011)
    S = clump(S, 26, 0.5, seed)
    return S, ctrl


def lim_hair(sc, n=20000, seed=9):
    """A woman's shoulder-length hair drawn back and tied low at the nape."""
    K = 9
    ctrl = CTRL['tied'](0)
    p = sc.roots(n, ctrl, seed)
    r = np.random.default_rng(seed)
    tie = np.array([0, sc.c[1] + 0.092, sc.c[2] - 0.062])
    def flow(q):
        d = tie - q
        e = q - sc.c
        d = unit(d)
        k = smooth(0.055, 0.09, e[:, 2]) * smooth(0.030, 0.006, np.abs(e[:, 0]))      # over the crown each goes straight back
        d[:, 0] *= 1 - k
        return unit(d)
    dist = np.linalg.norm(p - tie, axis=1)
    ln = dist * 1.18 + 0.01
    S = sc.grow(p, flow, ln, K, 0.20 + 0.12 * r.random(len(p)), seed, stiff=0.35, curl=0.05, hug=0.0015, cap=0.008)
    # gather the ends in the tie
    t = np.linspace(0, 1, K)[None, :, None]
    end = tie + np.stack([(r.random(len(p)) - .5) * .024, (r.random(len(p)) - .5) * .014, (r.random(len(p)) - .5) * .02], 1)
    S = S + (end - S[:, -1])[:, None] * smooth(0.55, 1, t)
    face = (sc.line(S.reshape(-1, 3), ctrl) < -0.0005).reshape(S.shape[:2]) & (sc.azimuth(S.reshape(-1, 3)).reshape(S.shape[:2]) < 66)
    x0, xm = S[:, 0, 0], S[:, 1:5, 0]
    over = ((np.sign(x0)[:, None] != np.sign(xm)) & (np.abs(xm) > .008)).any(1)       # none cross the middle of the head
    S = clump(S[~face[:, 1:].any(1) & ~over], 40, 0.18, seed)
    # the tail below the tie
    m = 4200
    a = tie + np.stack([(r.random(m) - .5) * .022, (r.random(m) - .3) * .016, (r.random(m) - .5) * .012], 1)
    k = np.linspace(0, 1, K)[None, :, None]
    fan = (a - tie) * [1.6, 1.6, 0]
    ln2 = (0.13 + 0.05 * r.random(m))[:, None, None]
    T = a[:, None] + k * ln2 * np.array([0, 0.10, -1.0]) + fan[:, None] * np.sin(k * 2.2) * 0.9 + np.stack([0.004 * np.sin(k[..., 0] * 6 + r.random(m)[:, None] * 6)] * 1 + [0.012 * np.sin(k[..., 0] * 2.6) * np.ones((m, 1)), 0 * k[..., 0] * np.ones((m, 1))], -1)
    T = clump(T, 60, 0.5, seed + 1)
    return np.concatenate([S, T]), ctrl


def brows(sc, F, seed, n=420, thick=1.0, arch=0.0):
    out = []
    r = np.random.default_rng(seed)
    for sx in (-1, 1):
        e = F.eye["L" if sx > 0 else "R"]
        t = r.beta(1.25, 1.15, n)
        w = 0.0052 * thick * np.interp(t, [0, .2, .7, 1], [.7, 1, .72, .28]) * (1 + .25 * np.sin(t * 40 + sx))
        x = 0.0135 + t * 0.041
        z = e[2] + 0.0195 + 0.0055 * np.sin(np.clip(t / 0.75, 0, 1.3) * 1.45) - 0.006 * np.maximum(t - 0.65, 0) / 0.35 + arch * t + np.clip(r.normal(size=n) * .46, -1.25, 1.25) * w
        q = np.stack([sx * x, z], 1)
        d, i = F._k.query(q, k=4)
        ww = 1 / (d + 1e-5)
        y = (F._f[i, 1] * ww).sum(1) / ww.sum(1)
        p = np.stack([q[:, 0], y, q[:, 1]], 1)
        up = np.interp(t, [0, .25, 1], [1.7, .55, -.15]) - (q[:, 1] - z.mean()) * 90 * smooth(.15, .4, t) + (r.random(n) - .5) * .6
        def flow(q2, up=up):
            return np.stack([sx * np.ones(len(q2)), np.zeros(len(q2)), up], 1)
        out.append(sc.grow(p, flow, 0.0085 * (0.6 + 0.5 * r.random(n)) * np.interp(t, [0, .3, 1], [.8, 1, .75]), 5, 0.28 + 0.1 * r.random(n), seed, stiff=.6))
    return np.concatenate(out)


def lashes(F, lid_edge_up, lid_edge_low, seed, n=70, long=0.0075):
    """Lashes fan out from each lid margin: forward, away from the middle of the eye, the upper ones curling up."""
    r = np.random.default_rng(seed)
    out = []
    for edges, ln, num, bend in ((lid_edge_up, long, n, 1), (lid_edge_low, long * .5, int(n * .6), -1)):
        for (pts, _), s in zip(edges, "LR"):
            e = F.eye[s]
            k = np.argsort(pts[:, 0])
            q = pts[k]
            # one clean margin: the strip's points, thinned and smoothed
            xs = np.linspace(q[0, 0], q[-1, 0], 24)
            line = np.stack([xs, np.interp(xs, q[:, 0], q[:, 1]), np.interp(xs, q[:, 0], q[:, 2])], 1)
            for _ in range(3):
                line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
            t = (np.arange(num) + .5 + (r.random(num) - .5) * .7) / num * .94 + .03
            p = np.stack([np.interp(t, np.linspace(0, 1, 24), line[:, c]) for c in range(3)], 1)
            u = (p[:, 0] - e[0]) / .014
            d = unit(np.stack([u * .55 + (r.random(num) - .5) * .16, -np.ones(num), np.full(num, .10 * bend) + (r.random(num) - .5) * .12], 1))
            L_ = (ln * (.75 + .35 * r.random(num)) * (.55 + .45 * np.sin(np.pi * np.clip(t, .05, .95))))[:, None]
            c = np.linspace(0, 1, 5)[None, :, None]
            up = np.array([0, .10, 1.0]) * bend
            out.append(p[:, None] + d[:, None] * (c * L_[:, None]) + up * (c ** 2 * L_[:, None] * (.62 if bend > 0 else .4)))
    return np.concatenate(out)
