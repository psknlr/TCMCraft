"""Repeating materials, computed: colour, relief and roughness for wood, plaster, cloth, floor, stone and paper.
Each covers `size` metres and wraps on all sides."""
import os, sys
import numpy as np
from PIL import Image
from fields import _hash, smooth, srgb, linear

S = 1024
Y, X = np.meshgrid(np.arange(S) / S, np.arange(S) / S, indexing="ij")


def tn(x, y, fx, fy, seed=0):
    qx, qy = x * fx, y * fy
    i, j = np.floor(qx), np.floor(qy)
    u, v = (qx - i).astype(np.float32), (qy - j).astype(np.float32)
    u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)
    h = lambda a, b: _hash(((i + a) % fx).astype(np.uint32), ((j + b) % fy).astype(np.uint32), np.zeros(1, np.uint32), seed)
    return ((h(0, 0) * (1 - u) + h(1, 0) * u) * (1 - v) + (h(0, 1) * (1 - u) + h(1, 1) * u) * v) * 2 - 1


def tf(x, y, fx, fy, o=4, seed=0, g=.5):
    s, a, t = 0, 1, 0
    for k in range(o):
        s = s + a * tn(x, y, fx * 2 ** k, fy * 2 ** k, seed + 13 * k)
        t += a
        a *= g
    return s / t


def nrm(h, size):
    """h in metres over `size` metres -> tangent normal (u right, v up; row 0 is the top)."""
    d = size / S
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * d)
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * d)
    n = np.stack([-gx, gy, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def mix(a, b, t):
    return np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]


def wood(light, dark, size=.6, seed=1, ring=9, pores=.5, gloss=.42, planks=0, gap=.0012):
    """Grain runs along u."""
    x, y = X, Y
    pid = np.zeros_like(X)
    edge = np.zeros_like(X)
    if planks:
        pid = np.floor(Y * planks)
        off = _hash(pid.astype(np.uint32), np.zeros_like(pid).astype(np.uint32), np.zeros(1, np.uint32), seed + 5)
        x = X + np.floor(off * 7) / 7
        f = (Y * planks) % 1
        w = gap / (size / planks)
        edge = np.maximum(edge, smooth(w, w * .4, np.minimum(f, 1 - f)))
        g = (x * 1.0) % 1
        w2 = gap / size
        edge = np.maximum(edge, smooth(w2, w2 * .4, np.minimum(g, 1 - g)))
    sh = pid * 7.13
    warp = tf(x, y + sh, 2, 5, 4, seed) * .10 + tf(x, y + sh, 1, 3, 2, seed + 3) * .16
    r = (y + warp) * ring
    lines = .5 + .5 * np.cos(2 * np.pi * r + 1.5 * tf(x, y + sh, 3, 9, 3, seed + 4))
    late = smooth(.45, 1.0, lines)
    fine = tf(x, y + sh, 6, 210, 3, seed + 7)
    fig = tf(x, y + sh, 3, 26, 4, seed + 8)
    t = np.clip(.42 + .30 * (late - .4) + .16 * fine + .26 * fig, 0, 1)
    if planks:
        t = np.clip(t + (_hash(pid.astype(np.uint32), np.ones_like(pid).astype(np.uint32), np.zeros(1, np.uint32), seed) - .5) * .30, 0, 1)
    por = smooth(.45, .75, tn(x, y + sh, 28, 330, seed + 9)) * smooth(-.2, .3, tn(x, y + sh, 60, 20, seed + 11)) * pores
    c = mix(light, dark, t)
    c = c * (1 - .45 * por)[..., None] * (1 - .8 * edge)[..., None]
    h = -.00005 * por - .00002 * late - .0008 * edge + .00001 * fine
    return c, h, np.clip(gloss + .10 * t + .12 * por + .05 * fig + .3 * edge, .1, 1), size


def weave(col, size=.05, n=46, seed=2, twill=0, rough=.86, var=.10):
    u, v = X * n, Y * n
    i, j = np.floor(u), np.floor(v)
    over = ((i + j * (1 if not twill else 1)) % (2 if not twill else 4)) < (1 if not twill else 2)
    fu, fv = u % 1 - .5, v % 1 - .5
    a = np.sqrt(np.clip(1 - (fu * 2) ** 2, 0, 1))
    b = np.sqrt(np.clip(1 - (fv * 2) ** 2, 0, 1))
    hh = np.where(over, a * (.55 + .45 * np.cos(fv * np.pi)), b * (.55 + .45 * np.cos(fu * np.pi)))
    f = tf(X, Y, 160, 160, 2, seed)
    slub = .5 * tn(X, Y, 4, n, seed + 3) + .5 * tn(X, Y, n, 4, seed + 4)
    k = (1 - var * 1.6) + var * 1.6 * hh + var * .7 * f + var * .7 * slub
    return np.asarray(col) * k[..., None], hh * size / n * .32 + f * size / n * .05, np.full(X.shape, rough) - .06 * hh, size


def knit(col, size=.06, n=44, seed=3):
    """pique cotton, as polo shirts are"""
    u, v = X * n, Y * n
    row = np.floor(v)
    fu, fv = (u + .5 * (row % 2)) % 1 - .5, v % 1 - .5
    r = np.sqrt((fu * 1.05) ** 2 + (fv * 1.2) ** 2)
    dim = smooth(.46, .16, r)
    f = tf(X, Y, 180, 180, 2, seed)
    k = .93 + .08 * (1 - dim) + .05 * f + .02 * tf(X, Y, 5, 5, 3, seed + 5)
    return np.asarray(col) * k[..., None], (-dim * .7 + .12 * f) * size / n * .30, np.full(X.shape, .84), size


def plaster(col, size=1.2, seed=4, bump=1.0, rough=.82):
    a, b = tf(X, Y, 5, 5, 5, seed), tf(X, Y, 90, 90, 3, seed + 1)
    return np.asarray(col) * (1 + .022 * a + .012 * b)[..., None], bump * (.00012 * b + .00025 * a), np.clip(rough + .04 * b, 0, 1), size


def leather(col, size=.25, seed=5):
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed)
    p = r.random((5200, 2))
    q = np.concatenate([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    d, _ = cKDTree(q).query(np.stack([X.ravel(), Y.ravel()], 1), k=2, workers=4)
    e = (d[:, 1] - d[:, 0]).reshape(S, S)
    g = smooth(0, .006, e)
    f = tf(X, Y, 8, 8, 4, seed)
    return np.asarray(col) * (.90 + .10 * g + .05 * f)[..., None], .00016 * g + .00005 * f, np.clip(.50 - .06 * g + .05 * f, 0, 1), size


def stone(base, chips, size=.8, seed=6):
    """terrazzo"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed)
    c = np.asarray(base) * (1 + .03 * tf(X, Y, 60, 60, 3, seed))[..., None]
    P = np.stack([X.ravel(), Y.ravel()], 1)
    for n, rad in ((160, .016), (900, .007), (4200, .003)):
        p = r.random((n, 2))
        q = np.concatenate([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
        d, i = cKDTree(q).query(P, workers=4)
        i %= n
        rr = rad * (.6 + .7 * r.random(n))[i]
        w = tf(X, Y, 40, 40, 3, seed + n).ravel()
        m = (d < rr * (1 + .5 * w)).reshape(S, S)
        cc = np.asarray(chips)[r.integers(0, len(chips), n)][i].reshape(S, S, 3)
        c[m] = cc[m] * (1 + .06 * tf(X, Y, 120, 120, 2, seed + 3))[m][:, None]
    return c, np.zeros((S, S)), np.clip(.16 + .05 * tf(X, Y, 6, 6, 4, seed + 1) + .02 * tf(X, Y, 200, 200, 2, seed), .05, 1), size


def paper(col, size=.3, seed=7):
    f = tf(X, Y, 50, 50, 4, seed, .7)
    return np.asarray(col) * (1 + .02 * f)[..., None], .00004 * f, np.full((S, S), .9), size


def metal(col, size=.2, seed=8, rough=.28):
    f = tf(X, Y, 3, 260, 3, seed)
    return np.asarray(col) * (1 + .05 * f)[..., None], .000004 * f, np.clip(rough + .08 * f + .05 * tf(X, Y, 6, 6, 3, seed), 0, 1), size


C = lambda *a: linear(np.array(a) / 255)
ALL = {
    "oak": lambda: wood(C(214, 178, 134), C(160, 117, 76), .7, 1, 8, .5, .40),
    "floor": lambda: wood(C(196, 160, 120), C(138, 100, 68), 1.2, 21, 7, .35, .34, planks=8),
    "walnut": lambda: wood(C(134, 92, 62), C(70, 43, 28), .7, 31, 9, .6, .38),
    "rosewood": lambda: wood(C(126, 58, 34), C(52, 20, 13), .55, 41, 10, .55, .30),
    "plaster": lambda: plaster(C(238, 231, 215)),
    "ceiling": lambda: plaster(C(244, 243, 239), 1.2, 14, .5),
    "linen": lambda: weave(C(226, 219, 203), .05, 44, 2),
    "towel": lambda: knit(C(236, 236, 230), .05, 22, 23),
    "polo": lambda: knit(C(91, 127, 163), .055, 44, 3),
    "cotton": lambda: weave(C(232, 228, 222), .03, 52, 12, 0, .85, .05),
    "drill": lambda: weave(C(58, 63, 74), .04, 60, 22, 1),
    "brocade": lambda: weave(C(122, 30, 34), .04, 48, 32, 1, .62),
    "leather": lambda: leather(C(44, 78, 74)),
    "terrazzo": lambda: stone(C(208, 203, 193), [C(172, 163, 150), C(134, 137, 134), C(229, 225, 215), C(186, 152, 130), C(122, 142, 134)], .5),
    "paper": lambda: paper(C(243, 239, 228)),
    "steel": lambda: metal(C(198, 200, 203)),
    "brass": lambda: metal(C(206, 166, 92), .2, 18, .30),
}


def one(a):
    out, k = a
    c, h, r, size = ALL[k]()
    n = nrm(h, size)
    Image.fromarray((srgb(c) * 255 + .5).astype(np.uint8)).save(f"{out}/{k}_col.png")
    # relief in two channels, roughness in the third
    g = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(r, 0, 1)], -1)
    Image.fromarray(np.clip(g * 255 + .5, 0, 255).astype(np.uint8)).save(f"{out}/{k}_rel.png")
    return k, size


def make(out, names=None):
    """Four at a time; what is already there is kept unless named."""
    from multiprocessing import get_context
    os.makedirs(out, exist_ok=True)
    todo = [k for k in ALL if (names and k in names) or not os.path.exists(f"{out}/{k}_rel.png")]
    with get_context("spawn").Pool(4) as p:
        return dict(p.map(one, [(out, k) for k in todo], chunksize=1))


if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2:]))
