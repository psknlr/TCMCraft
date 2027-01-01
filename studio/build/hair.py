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


# ---- hair on a scanned head: roots where a photograph shows them

def roots_by(sc, hairy, n, seed, power=1.0):
    """n roots over the head, as dense as `hairy` says."""
    t = sc.tri
    w = hairy(sc.v)
    t = t[w[t].mean(1) > .03]
    a = np.linalg.norm(np.cross(sc.v[t[:, 1]] - sc.v[t[:, 0]], sc.v[t[:, 2]] - sc.v[t[:, 0]]), axis=1).sum() / 2
    p, _, _, _ = scatter(sc.v, t, n * 1.6 / a, seed)
    r = np.random.default_rng(seed)
    d = hairy(p)
    return p[r.random(len(p)) < d ** power][:n]


def stray(S, k, size, seed):
    """Loosen some strands: each bends away a little more towards its tip."""
    r = np.random.default_rng(seed)
    t = np.linspace(0, 1, S.shape[1])[None, :, None]
    some = (r.random(len(S)) < k)[:, None, None]
    return S + some * r.normal(size=(len(S), 1, 3)) * size * t ** 1.6


def off_ears(sc, S, gap=.0035, cut=False):
    """Strands that would run into an ear are left out, or, with `cut`, trimmed where they reach it."""
    K, sub = S.shape[1], 4
    t = np.linspace(0, 1, (K - 1) * sub + 1)
    at = lambda f: _along(S, f)
    q = at(np.broadcast_to(t, (len(S), len(t))))
    bad = sc.ear.query(q.reshape(-1, 3), workers=4)[0].reshape(len(S), -1) < gap
    if not cut:
        return S[~bad[:, 1:].any(1)]
    f = np.where(bad.any(1), t[np.maximum(bad.argmax(1) - 1, 0)], 1.0)
    k = f > .12
    return _along(S[k], f[k, None] * np.linspace(0, 1, K)[None])


def _along(S, f):
    """Points at fractions f (n, m) of each strand."""
    a = f * (S.shape[1] - 1)
    i = np.minimum(a.astype(int), S.shape[1] - 2)
    r = np.arange(len(S))[:, None]
    return S[r, i] * (1 - (a - i))[..., None] + S[r, i + 1] * (a - i)[..., None]


def short_hair(sc, hairy, n=52000, seed=5, thin=0.0, long=0.036):
    """A middle-aged man's short cut, combed over from his left: it lies close at the sides and lifts on top."""
    r = np.random.default_rng(seed)
    crown = np.array([0.006, sc.c[1] + 0.050, sc.c[2] + 0.082])
    ok = lambda p: hairy(p) * (1 - thin * np.exp(-(np.linalg.norm(p - crown, axis=1) / 0.045) ** 2)) * (1 - .35 * thin)
    p = roots_by(sc, ok, n, seed, 1.25)
    h = hairy(p)
    top = smooth(0.030, 0.080, (p - sc.c)[:, 2])
    part = 0.032
    wave = lambda q, f, s: fbm(q, f, 2, s)
    def flow(q):
        e = q - sc.c
        t = smooth(0.030, 0.078, e[:, 2])[:, None]
        sgn = np.tanh((e[:, 0] - part) / .009)
        over = np.stack([sgn * 1.0, -0.55 - 0.3 * smooth(0.0, -0.08, e[:, 1]), np.zeros(len(e))], 1)
        away = unit(q - crown)
        down = np.stack([np.zeros(len(e)), 0.55 * np.ones(len(e)), -np.ones(len(e))], 1)
        back = smooth(0.02, 0.07, e[:, 1])[:, None]
        v = unit(over * t * (1 - back) + down * (1 - t) + away * 0.9 * back)
        return unit(v + np.stack([wave(q, 90, 3), wave(q, 90, 4), wave(q, 90, 5)], 1) * .55)
    ln = (0.008 + (long - 0.008) * top) * (0.65 + 0.6 * r.random(len(p))) * np.interp(h, [.1, .9], [.35, 1])
    lift = 0.16 + 0.34 * top * r.random(len(p)) + 0.10 * r.random(len(p))
    S = sc.grow(p, flow, ln, 6, lift, seed, gravity=0.35, stiff=0.55, curl=0.10, cap=0.012)
    S = clump(S, 14, 0.45, seed)
    S = clump(S, 110, 0.22, seed + 1)
    return stray(off_ears(sc, S, .0012, True), .14, .0035, seed + 2)


def tied_hair(sc, hairy, n=60000, seed=9):
    """A woman's hair drawn back from the face and tied low at the nape, with the fine short hairs the tie misses."""
    K = 9
    r = np.random.default_rng(seed)
    p = roots_by(sc, hairy, n, seed, 1.15)
    tie = np.array([0, sc.c[1] + 0.094, sc.c[2] - 0.058])
    wave = lambda q, f, s: fbm(q, f, 2, s)
    def flow(q):
        d = unit(tie - q)
        e = q - sc.c
        k = smooth(0.050, 0.09, e[:, 2]) * smooth(0.030, 0.006, np.abs(e[:, 0]))
        d[:, 0] *= 1 - k
        # what starts before an ear goes over it first
        o = sc.over + [0, .004, .009]
        g = smooth(o[1] + .004, o[1] - .012, q[:, 1]) * smooth(o[2] + .022, o[2] - .004, q[:, 2]) * smooth(.045, .058, np.abs(q[:, 0]))
        to = unit(np.stack([np.sign(q[:, 0]) * o[0], np.full(len(q), o[1] + .004), np.full(len(q), o[2] + .004)], 1) - q)
        d = unit(d * (1 - g[:, None]) + to * g[:, None])
        return unit(d + np.stack([wave(q, 60, 3), wave(q, 60, 4), wave(q, 60, 5)], 1) * .16)
    h = hairy(p)
    dist = np.linalg.norm(p - tie, axis=1)
    fine = (h < .62) & (r.random(len(p)) < .75)      # the baby hairs along the edge never reach the tie
    ln = np.where(fine, .010 + .018 * r.random(len(p)), dist * 1.18 + 0.01)
    S = sc.grow(p, flow, ln, K, 0.16 + 0.16 * r.random(len(p)), seed, stiff=0.35, curl=0.06, hug=0.0009, cap=0.0075)
    t = np.linspace(0, 1, K)[None, :, None]
    end = tie + np.stack([(r.random(len(p)) - .5) * .024, (r.random(len(p)) - .5) * .014, (r.random(len(p)) - .5) * .02], 1)
    S = np.where(fine[:, None, None], S, S + (end - S[:, -1])[:, None] * smooth(0.55, 1, t))
    x0, xm = S[:, 0, 0], S[:, 1:5, 0]
    over = ((np.sign(x0)[:, None] != np.sign(xm)) & (np.abs(xm) > .008)).any(1)
    S = off_ears(sc, S[~over], .0015)
    S = clump(S, 26, 0.16, seed)
    S = stray(S, .07, .0055, seed + 3)
    m = 5200
    a = tie + np.stack([(r.random(m) - .5) * .022, (r.random(m) - .3) * .016, (r.random(m) - .5) * .012], 1)
    k = np.linspace(0, 1, K)[None, :, None]
    fan = (a - tie) * [1.6, 1.6, 0]
    ln2 = (0.13 + 0.05 * r.random(m))[:, None, None]
    T = a[:, None] + k * ln2 * np.array([0, 0.10, -1.0]) + fan[:, None] * np.sin(k * 2.2) * 0.9 + np.stack([0.004 * np.sin(k[..., 0] * 6 + r.random(m)[:, None] * 6), 0.012 * np.sin(k[..., 0] * 2.6) * np.ones((m, 1)), 0 * k[..., 0] * np.ones((m, 1))], -1)
    return np.concatenate([S, clump(T, 60, 0.5, seed + 1)])


def photo_brows(sc, F, browy, seed, n=800):
    """Brow hairs rooted where the photograph's brows are, lying as they do in life: up at the nose, then outwards."""
    p = roots_by(sc, browy, n, seed, 1.0)
    r = np.random.default_rng(seed)
    S = F.S.lm
    ax = np.abs(p[:, 0])
    x0, x1 = abs(S[22][0]), abs(S[26][0])
    t = np.clip((ax - x0) / (x1 - x0), 0, 1)
    zc = np.interp(ax, [abs(S[i][0]) for i in range(22, 27)], [S[i][2] for i in range(22, 27)])
    up = np.interp(t, [0, .25, .6, 1], [1.6, .55, .05, -.45]) - (p[:, 2] - zc) * 110 * smooth(.15, .4, t) + r.normal(size=len(p)) * .22
    sx = np.sign(p[:, 0])
    def flow(q, up=up):
        return np.stack([sx, np.zeros(len(q)), up], 1)
    ln = .0078 * (.55 + .5 * r.random(len(p))) * np.interp(t, [0, .3, 1], [.8, 1, .75])
    return sc.grow(p, flow, ln, 5, .16 + .12 * r.random(len(p)), seed, stiff=.6, hug=.0001)


def scan_lashes(S, K=6, long=.75, many=1.0, seed=3):
    """Single lashes drawn along the scan model's lash cards, and the same with the eyes shut."""
    r = np.random.default_rng(seed)
    move = (S.move["eyeBlink_L"] + S.move["eyeBlink_R"])
    out, shut = [], []
    for upper, P, g in S.lash_strips():
        Q = P + move[g]
        n = int((44 if upper else 34) * many)
        m, k = P.shape[:2]
        u = (np.arange(n) + .5 + (r.random(n) - .5) * .8) / n * .93 + .035
        le = long * (.70 + .38 * r.random(n)) * (1 if upper else .8)
        t = np.linspace(0, 1, K)[None] * le[:, None]
        # neighbours lean together, as wet lashes do
        group = np.round(u * n / 3.2) / (n / 3.2)
        lean = u[:, None] + ((group - u) * .55 * r.random(n))[:, None] * np.linspace(0, 1, K)[None] ** 1.3 + (r.random(n) - .5)[:, None] * .045 * np.linspace(0, 1, K)[None]
        a, b = np.clip(lean, 0, 1) * (m - 1), np.clip(t, 0, 1) * (k - 1)
        i, j = np.minimum(a.astype(int), m - 2), np.minimum(b.astype(int), k - 2)
        fa, fb = (a - i)[..., None], (b - j)[..., None]
        for src, dst in ((P, out), (Q, shut)):
            dst.append((src[i, j] * (1 - fa) + src[i + 1, j] * fa) * (1 - fb) + (src[i, j + 1] * (1 - fa) + src[i + 1, j + 1] * fa) * fb)
    return np.concatenate(out), np.concatenate(shut)
