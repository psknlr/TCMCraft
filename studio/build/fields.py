"""Noise and rasterising, in numpy: everything painted on a surface is computed at each texel's own place in space, so
no picture or scan is used and seams between charts do not show."""
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree

_pool = ThreadPoolExecutor(4)
np.seterr(over="ignore")


def _hash(ix, iy, iz, seed):
    h = (ix * np.uint32(374761393) + iy * np.uint32(668265263) + iz * np.uint32(2147483647) + np.uint32(seed * 1274126177 % 2 ** 32))
    h = (h ^ (h >> np.uint32(13))) * np.uint32(1103515245)
    return ((h ^ (h >> np.uint32(16))) & np.uint32(0xFFFFFF)).astype(np.float32) / 0xFFFFFF


def noise(p, freq, seed=0):
    """Smooth value noise in -1..1 at `freq` cells a unit."""
    p = np.asarray(p, np.float32)
    n = p[..., 0].size
    if n > 400000:   # in pieces, on every core
        flat = p.reshape(-1, 3)
        parts = _pool.map(lambda c: noise(c, freq, seed), np.array_split(flat, n // 300000 + 1))
        return np.concatenate(list(parts)).reshape(p.shape[:-1])
    q = p * np.float32(freq) + np.float32(1000)
    i = np.floor(q)
    f = q - i
    i = i.astype(np.uint32)
    f = f * f * f * (f * (f * 6 - 15) + 10)
    x, y, z = i[..., 0], i[..., 1], i[..., 2]
    u, v, w = f[..., 0], f[..., 1], f[..., 2]
    one = np.uint32(1)
    c = [[[_hash(x + one * a, y + one * b, z + one * d, seed) for d in (0, 1)] for b in (0, 1)] for a in (0, 1)]
    l = lambda a, b, t: a + (b - a) * t
    r = l(l(l(c[0][0][0], c[1][0][0], u), l(c[0][1][0], c[1][1][0], u), v), l(l(c[0][0][1], c[1][0][1], u), l(c[0][1][1], c[1][1][1], u), v), w)
    return r * 2 - 1


def fbm(p, freq, octaves=4, seed=0, gain=0.5):
    a, s, t = 1.0, 0, 0
    for o in range(octaves):
        s = s + a * noise(p, freq * 2 ** o, seed + o * 17)
        t += a
        a *= gain
    return s / t


def smooth(a, b, x):
    t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cells(p, sites, k=2, workers=4):
    """Distance to the nearest sites and the first one's index."""
    d, i = cKDTree(sites).query(p, k=k, workers=workers)
    return d, i


def scatter(v, tri, density, seed=0, weight=None):
    """Points spread over a surface, `density` a square metre (times a per-vertex weight)."""
    r = np.random.default_rng(seed)
    a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    if weight is not None:
        ar = ar * weight[tri].mean(1)
    n = int(ar.sum() * density)
    t = r.choice(len(tri), n, p=ar / ar.sum())
    u, w = r.random(n), r.random(n)
    m = u + w > 1
    u[m], w[m] = 1 - u[m], 1 - w[m]
    return a[t] + (b[t] - a[t]) * u[:, None] + (c[t] - a[t]) * w[:, None], t, u, w


def raster(uv, size, pad=0):
    """Which triangle covers each texel. uv: (T,3,2), v up. -> tri index (-1 outside) and barycentrics."""
    S = size
    p = uv * [S, S]
    p = np.stack([p[..., 0], S - p[..., 1]], -1) - 0.5
    lo = np.floor(p.min(1)).astype(int)
    hi = np.ceil(p.max(1)).astype(int)
    wh = np.clip(hi - lo + 1, 1, None)
    T = np.full((S, S), -1, np.int32)
    B = np.zeros((S, S, 3), np.float32)
    key = np.maximum(wh[:, 0], wh[:, 1])
    lev = np.ceil(np.log2(np.maximum(key, 1))).astype(int)
    for l in np.unique(lev):
        ids = np.nonzero(lev == l)[0]
        n = 2 ** l
        gx, gy = np.meshgrid(np.arange(n + 1), np.arange(n + 1))
        g = np.stack([gx.ravel(), gy.ravel()], 1)
        step = max(1, int(4e6 // len(g)))
        for s in range(0, len(ids), step):
            t = ids[s:s + step]
            q = lo[t][:, None] + g[None]
            a, b, c = p[t, 0][:, None], p[t, 1][:, None], p[t, 2][:, None]
            den = (b[..., 1] - c[..., 1]) * (a[..., 0] - c[..., 0]) + (c[..., 0] - b[..., 0]) * (a[..., 1] - c[..., 1])
            den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            w0 = ((b[..., 1] - c[..., 1]) * (q[..., 0] - c[..., 0]) + (c[..., 0] - b[..., 0]) * (q[..., 1] - c[..., 1])) / den
            w1 = ((c[..., 1] - a[..., 1]) * (q[..., 0] - c[..., 0]) + (a[..., 0] - c[..., 0]) * (q[..., 1] - c[..., 1])) / den
            w2 = 1 - w0 - w1
            e = -1e-3
            ok = (w0 >= e) & (w1 >= e) & (w2 >= e) & (q >= 0).all(-1) & (q < S).all(-1)
            k, m = np.nonzero(ok)
            x, y = q[k, m, 0], q[k, m, 1]
            T[y, x] = t[k]
            B[y, x] = np.stack([w0[k, m], w1[k, m], w2[k, m]], -1)
    return T, B


def bleed(img, mask, steps=16):
    """Grow what is painted past the chart's edge so that filtering and mipmaps see no seam."""
    img, mask = img.copy(), mask.copy()
    for _ in range(steps):
        if mask.all():
            break
        s = np.zeros_like(img)
        n = np.zeros(mask.shape, np.float32)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            m = np.roll(mask, (dy, dx), (0, 1))
            s += np.roll(img, (dy, dx), (0, 1)) * (m[..., None] if img.ndim == 3 else m)
            n += m
        new = ~mask & (n > 0)
        img[new] = s[new] / (n[new][:, None] if img.ndim == 3 else n[new])
        mask |= new
    return img


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def linear(x):
    x = np.asarray(x, np.float32)
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
