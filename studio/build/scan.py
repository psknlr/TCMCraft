"""The patients' heads, from scanned and photographed people.

Shape: USC ICT's FaceKit light model (MIT licence), a mean head and 100 directions in which light-stage scans of many
people differ. Skin: head photographs mapped on Microsoft's Rocketbox library characters (MIT licence). Each patient is
a mixture: the shape blends fits to two or three of those heads, and the skin takes its tone, its pores and its lines
from different ones, so that no patient is a copy of any one source. studio/SOURCES.md says where the files come from."""
import glob
import os
from multiprocessing import Pool
import numpy as np
from scipy.spatial import cKDTree

ICT = os.environ.get("FACE_SCAN", os.path.expanduser("~/w/ext/ict/repo/FaceXModel"))
PHOTO = os.environ.get("FACE_PHOTO", os.path.expanduser("~/w/ext/photo"))
CACHE = os.environ.get("CACHE", "/tmp/cache")
L = np.array
# the pieces of the scan model we use, by face index
PIECE = dict(face=(0, 9230), head=(9230, 11144), mouth=(11144, 13226), socket=(13226, 14034), gums=(14034, 17006), teeth=(17006, 21496))
# the 68 points face trackers use, as vertices of the scan model
LM = [1225, 1888, 1052, 367, 1719, 1722, 2199, 1447, 966, 3661, 4390, 3927, 3924, 2608, 3272, 4088, 3443, 268, 493, 1914, 2044, 1401, 3615, 4240, 4114, 2734, 2509, 978, 4527, 4942, 4857, 1140, 2075, 1147, 4269, 3360, 1507, 1542, 1537, 1528, 1518, 1511, 3742, 3751, 3756, 3721, 3725, 3732, 5708, 5695, 2081, 0, 4275, 6200, 6213, 6346, 6461, 5518, 5957, 5841, 5702, 5711, 5533, 6216, 6207, 6470, 5517, 5966]
PAIR = {36: 45, 37: 44, 38: 43, 39: 42, 40: 47, 41: 46, 31: 35, 32: 34, 48: 54, 49: 53, 50: 52, 58: 56, 59: 55, 60: 64, 61: 63, 67: 65}
# where those points are in each photograph (2048 px maps), read off by eye: lids, nostrils, lips
POINTS = {36: (822, 586), 37: (858, 565), 38: (915, 563), 39: (945, 584), 40: (912, 597), 41: (860, 601), 27: (1024, 585), 30: (1024, 697), 31: (968, 739), 32: (996, 743), 33: (1024, 746), 48: (918, 832), 49: (958, 812), 50: (998, 795), 51: (1024, 799), 57: (1024, 863), 58: (990, 860), 59: (952, 849), 60: (926, 831), 61: (988, 829), 62: (1024, 829), 66: (1024, 831), 67: (988, 831)}
OWN = {
    "f011": {36: (824, 584), 39: (946, 582), 37: (858, 568), 38: (914, 562), 50: (1000, 797), 51: (1024, 800), 57: (1024, 870), 58: (985, 866), 59: (950, 852), 31: (972, 744), 32: (998, 747), 33: (1024, 748)},
    "m008": {},
    "m017": {36: (829, 584), 48: (914, 831), 57: (1024, 870), 58: (985, 867), 59: (945, 851), 50: (1000, 791), 51: (1024, 800), 39: (945, 584)},
    "m018": {36: (831, 588), 39: (958, 581), 38: (913, 562), 48: (900, 830), 49: (952, 820), 50: (997, 808), 51: (1024, 811), 57: (1024, 849), 58: (985, 847), 59: (942, 842), 60: (912, 832)},
}
to_m = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1) * .01


def _verts(p):
    return np.array([[float(x) for x in l.split()[1:4]] for l in open(p) if l.startswith("v ")], np.float32)


_m = None


def model():
    global _m
    if _m:
        return _m
    c = f"{CACHE}/scan_model.npz"
    if not os.path.exists(c):
        g = [l.split() for l in open(ICT + "/generic_neutral_mesh.obj")]
        quad = lambda q: q if len(q) == 4 else q + [q[-1]]
        f = np.array([quad([int(a.split("/")[0]) - 1 for a in l[1:]]) for l in g if l and l[0] == "f"])
        fu = np.array([quad([int(a.split("/")[1]) - 1 for a in l[1:]]) for l in g if l and l[0] == "f"])
        vt = np.array([[float(x) for x in l[1:3]] for l in g if l and l[0] == "vt"])
        ids = sorted(glob.glob(ICT + "/identity*.obj"))
        mv = [p for p in sorted(glob.glob(ICT + "/*.obj")) if "identity" not in p and "generic" not in p]
        with Pool(4) as P:
            I, E = np.stack(P.map(_verts, ids)), np.stack(P.map(_verts, mv))
        v = _verts(ICT + "/generic_neutral_mesh.obj")
        os.makedirs(CACHE, exist_ok=True)
        np.savez(c, v=to_m(v), f=f, uv=vt[fu], I=to_m(I - v).astype(np.float32), E=to_m(E - v).astype(np.float32), names=[os.path.basename(p)[:-4] for p in mv])
    z = np.load(c)
    _m = dict(v=z["v"].astype(np.float64), f=z["f"], uv=z["uv"], I=z["I"], E=dict(zip(z["names"].tolist(), z["E"])))
    return _m


def ears():
    """Which points of the scan model's skin are ear: those that stand out from a smooth side of the skull."""
    p = model()["v"][:11248]
    a, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    box = (a > .055) & (y > -.034) & (y < .030) & (z < .048) & (z > -.030)
    ring = (a > .045) & (y > -.055) & (y < .055) & (z < .075) & (z > -.045) & ~box
    Q = np.stack([(y / .05) ** i * (z / .05) ** j for i in range(4) for j in range(4 - i)], 1)
    out = a - Q @ np.linalg.lstsq(Q[ring], a[ring], rcond=None)[0]
    return box & ((out > .0022) | (((y + .002) / .017) ** 2 + ((z - .008) / .026) ** 2 < 1))


def photo_mesh(k):
    """The library character's own mesh, which says where on a head each pixel of its photograph lies."""
    c = f"{CACHE}/scan_{k}_mesh.npz"
    if not os.path.exists(c):
        import bpy
        had = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=f"{PHOTO}/{k}.fbx")
        new = [o for o in bpy.data.objects if o not in had]
        o = max((o for o in new if o.type == "MESH" and "hipoly" in o.name.lower()), key=lambda o: len(o.data.vertices))
        me = o.data
        me.calc_loop_triangles()
        v = L([o.matrix_world @ x.co for x in me.vertices])
        keep = [l for l in me.loop_triangles if me.materials[l.material_index].name.endswith("_head")]
        uv = L([d.uv[:] for d in me.uv_layers[0].data])
        np.savez(c, v=v, t=L([l.vertices[:] for l in keep]), uv=uv[L([l.loops[:] for l in keep])])
        for a in new:
            bpy.data.objects.remove(a, do_unlink=True)
    z = np.load(c)
    return z["v"], z["t"], z["uv"]


def simi(X, Y, w):
    w = w / w.sum()
    mx, my = (X * w[:, None]).sum(0), (Y * w[:, None]).sum(0)
    U, s, Vt = np.linalg.svd(((X - mx) * w[:, None]).T @ (Y - my))
    D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T
    sc = (s * np.diag(D)).sum() / ((X - mx) ** 2 * w[:, None]).sum()
    return sc, R, my - sc * R @ mx


def register(k):
    """Shape the scan model to one photographed head, then read where each of its points is in the photograph (px)."""
    c = f"{CACHE}/scan_{k}_fit.npz"
    if os.path.exists(c):
        return dict(np.load(c))
    M = model()
    v, I = M["v"], M["I"]
    rv, rt, ru = photo_mesh(k)
    pts = {**POINTS, **OWN[k]}
    for a, b in PAIR.items():
        pts[b] = (2048 - pts[a][0], pts[a][1])
    ids = sorted(pts)
    px, lm = L([pts[i] for i in ids], float), L([LM[i] for i in ids])
    uvp = np.stack([ru[..., 0] * 2048, (1 - ru[..., 1]) * 2048], -1)
    a, b, c_ = uvp[:, 0], uvp[:, 1], uvp[:, 2]
    den = (b[:, 1] - c_[:, 1]) * (a[:, 0] - c_[:, 0]) + (c_[:, 0] - b[:, 0]) * (a[:, 1] - c_[:, 1])
    den = np.where(abs(den) < 1e-9, 1e-9, den)
    def lift(p):
        w0 = ((b[:, 1] - c_[:, 1]) * (p[0] - c_[:, 0]) + (c_[:, 0] - b[:, 0]) * (p[1] - c_[:, 1])) / den
        w1 = ((c_[:, 1] - a[:, 1]) * (p[0] - c_[:, 0]) + (a[:, 0] - c_[:, 0]) * (p[1] - c_[:, 1])) / den
        w = np.stack([w0, w1, 1 - w0 - w1], 1)
        i = np.argmax(np.minimum(w.min(1), 0) - 1e-6 * np.abs(w).sum(1))
        return (rv[rt[i]] * np.clip(w[i], 0, 1)[:, None]).sum(0)
    P3 = L([lift(p) for p in px])
    r = np.random.default_rng(0)
    n = np.cross(rv[rt[:, 1]] - rv[rt[:, 0]], rv[rt[:, 2]] - rv[rt[:, 0]])
    vn = np.zeros_like(rv)
    for j in range(3):
        np.add.at(vn, rt[:, j], n)
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
    ar = np.linalg.norm(n, axis=1)
    t, bc = r.choice(len(rt), 300000, p=ar / ar.sum()), r.dirichlet((1, 1, 1), 300000)[..., None]
    S, Sn, Su = (rv[rt[t]] * bc).sum(1), (vn[rt[t]] * bc).sum(1), (uvp[t] * bc).sum(1)
    Sn /= np.linalg.norm(Sn, axis=1, keepdims=True)
    ok = (Su[:, 1] > 120) & (Su[:, 1] < 1280) & (Su[:, 0] > 60) & (Su[:, 0] < 1988)
    S, Sn, Su = S[ok], Sn[ok], Su[ok]
    tree = cKDTree(S)
    w, T, use = np.zeros(100), simi(v[lm], P3, np.ones(len(lm))), np.arange(0, 9409, 2)
    wl = np.where(np.isin(ids, (27, 30)), .6, 3.0)
    for it in range(25):
        s, R, tt = T
        Y = s * (v[use] + np.tensordot(w, I[:, use], 1)) @ R.T + tt
        d, i = tree.query(Y, workers=2)
        p, nn = S[i], Sn[i]
        ok = (d < (.02 if it < 8 else .010)) & (Su[i][:, 1] > 400)        # the hair is not his skull
        to = Y[ok] + ((p[ok] - Y[ok]) * nn[ok]).sum(1, keepdims=True) * nn[ok]
        kk = 20 / ok.sum()
        X = v[use] + np.tensordot(w, I[:, use], 1)
        T = s, R, tt = simi(np.concatenate([X[ok], v[lm] + np.tensordot(w, I[:, lm], 1)]), np.concatenate([to, P3]), np.concatenate([np.full(ok.sum(), kk), wl]))
        Mo = s * np.einsum("kni,ji->knj", I[:, use][:, ok], R)
        G = [np.einsum("knj,nj->nk", Mo, nn[ok]) * np.sqrt(kk)]
        h = [((p[ok] - (s * v[use][ok] @ R.T + tt)) * nn[ok]).sum(1) * np.sqrt(kk)]
        Ml = s * np.einsum("kni,ji->knj", I[:, lm], R)
        G.append((Ml * np.sqrt(wl)[None, :, None]).reshape(100, -1).T)
        h.append(((P3 - (s * v[lm] @ R.T + tt)) * np.sqrt(wl)[:, None]).ravel())
        G, h = np.concatenate(G), np.concatenate(h)
        w = np.linalg.solve(G.T @ G + .0016 ** 2 * np.eye(100), G.T @ h)
    s, R, tt = T
    Y = s * (v + np.tensordot(w, I, 1)) @ R.T + tt
    from scipy.interpolate import RBFInterpolator
    Yl, ix = Y[lm], np.unique(np.round(Y[lm] * 1e4), axis=0, return_index=True)[1]
    f = RBFInterpolator(Yl[ix], P3[ix] - Yl[ix], kernel="linear", degree=0)
    Yw = Y[:11248] + f(Y[:11248]) * np.exp(-(np.maximum(cKDTree(Yl).query(Y[:11248])[0] - .01, 0) / .03) ** 2)[:, None]
    d, i = tree.query(Yw, k=12, workers=2)
    q = 1 / (d + 2e-4) ** 2
    U = (Su[i] * (q / q.sum(1, keepdims=True))[..., None]).sum(1)
    g = RBFInterpolator(U[lm][ix], px[ix] - U[lm][ix], kernel="linear")
    U = U + g(U) * np.exp(-(np.maximum(cKDTree(px).query(U)[0] - 40, 0) / 60) ** 2)[:, None]
    res = dict(w=w, U=U, d=d[:, 0], miss=np.linalg.norm(Yl - P3, axis=1).mean())
    np.savez(c, **res)
    return res


# shape: how much of each head's fit; size: of the scan model's own centimetres; skin: what each photograph gives
WHO = {
    "lim": dict(shape={"f011": .86, "m008": .06}, size=.965, seed=7, stray=.28, tone="f011", fine="f011", lines={}, rest=dict(eyeBlink=.07, mouthSmile=.14)),
    "tan": dict(shape={"m008": .55, "m017": .45}, size=1.03, seed=3, stray=.25, tone="m008", fine="m008", brow="m017", lines={"m018": .35}, rest=dict(eyeBlink=.10, mouthSmile=.06)),
    "ong": dict(shape={"m017": .34, "m018": .24, "m008": .36}, size=1.0, seed=12, stray=.30, tone="m017", fine="m017", lines={"m018": .9}, rest=dict(eyeBlink=.20, mouthFrown=.10)),
}


def loops(f):
    """The open edges of a piece, each as an ordered ring."""
    e = np.concatenate([np.stack([f[:, i], f[:, (i + 1) % 4]], 1) for i in range(4)])
    e = e[e[:, 0] != e[:, 1]]
    s = set(map(tuple, e.tolist()))
    b = {a: c for a, c in s if (c, a) not in s}
    out = []
    while b:
        l = [next(iter(b))]
        a = l[0]
        while a in b:
            a = b.pop(a)
            if a == l[0]:
                break
            l.append(a)
        out.append(l)
    return sorted(out, key=len, reverse=True)


class Head:
    """One patient's head in the resting body's place (Blender metres): points, and how they move."""
    def __init__(self, who, eyes, neck, neckn):
        """eyes: where the body model has the middle of the two eyes; neck: points of its neck, which this one joins."""
        M, o = model(), WHO[who]
        self.o, self.M = o, M
        r = np.random.default_rng(o["seed"])
        fits = {k: register(k) for k in {*o["shape"], *o["lines"], o["tone"], o["fine"], o.get("brow", o["tone"])}}
        self.fits = fits
        w = sum(a * fits[k]["w"] for k, a in o["shape"].items()) + o["stray"] * r.normal(size=100)
        v = M["v"] + np.tensordot(w, M["I"], 1)
        for n, k in o["rest"].items():               # how this face is held at rest
            v = v + k * (M["E"][n + "_L"] + M["E"][n + "_R"])
        s = o["size"]
        self.ball = {}
        for k, (a, b) in dict(L=(21451, 22221), R=(23021, 23791)).items():
            p = v[a:b]
            q = np.linalg.lstsq(np.c_[2 * p, np.ones(len(p))], (p ** 2).sum(1), rcond=None)[0][:3]
            self.ball[k] = q
        mid = (self.ball["L"] + self.ball["R"]) / 2
        at = lambda p: (p - mid) * s + eyes
        v = at(v)
        self.ball = {k: at(q) for k, q in self.ball.items()}
        self.move = {k: E * s * (1 - o["rest"].get(k[:-2], 0)) for k, E in M["E"].items()}
        self.v0 = v.copy()
        self.neckn = neckn
        self.v = self._join(v, neck)
        self.lm = self.v[LM]

    def _join(self, v, neck):
        """Ease the neck on to the body's own, column by column, so the two skins lie together under the collar."""
        chin = v[LM[8]]
        b = np.clip((v[:, 1] - chin[1] - .09) / .07, 0, 1)        # 0 in front, 1 at the nape
        top = np.minimum(chin[2] - .014 + (v[:, 1] - chin[1]) * .42, chin[2] + .030 + .030 * b)
        k = np.clip((top - v[:, 2]) / (.045 + .030 * b), 0, 1)
        k = k * k * (3 - 2 * k)
        k[11248:] = 0
        ax = lambda z: np.interp(z, *self._axis(neck))
        an = np.arctan2(neck[:, 0], -(neck[:, 1] - ax(neck[:, 2])))
        R = np.hypot(neck[:, 0], neck[:, 1] - ax(neck[:, 2]))
        t = cKDTree(np.c_[np.cos(an) * .06, np.sin(an) * .06, neck[:, 2]])
        i = np.nonzero(k > 0)[0]
        a = np.arctan2(v[i, 0], -(v[i, 1] - ax(v[i, 2])))
        d, j = t.query(np.c_[np.cos(a) * .06, np.sin(a) * .06, v[i, 2]], k=8)
        q = 1 / (d + .002) ** 2
        rr = (R[j] * q).sum(1) / q.sum(1) + .0007
        out = v.copy()
        P = np.c_[np.sin(a) * rr, ax(v[i, 2]) - np.cos(a) * rr, v[i, 2]]
        out[i] = v[i] + (P - v[i]) * k[i, None]
        # then on to the surface itself, a hair's breadth proud of it, so that the body's skin shows nowhere through
        t3 = cKDTree(neck)
        for _ in range(3):
            d, j = t3.query(out[i], k=6)
            q = 1 / (d + .0005)
            q /= q.sum(1, keepdims=True)
            s_, n_ = (neck[j] * q[..., None]).sum(1), (self.neckn[j] * q[..., None]).sum(1)
            n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
            out[i] -= n_ * ((((out[i] - s_) * n_).sum(1) - .0009) * np.clip(k[i] * 1.6 - .6, 0, 1))[:, None]
        self.normal = np.zeros_like(v)
        self.normal[i] = n_
        self.joined = k
        return out

    @staticmethod
    def _axis(neck):
        z = np.linspace(neck[:, 2].min(), neck[:, 2].max(), 14)
        c = [neck[np.abs(neck[:, 2] - q) < .012] for q in z]
        ok = [i for i, p in enumerate(c) if len(p) > 8]
        return z[ok], np.array([(c[i][:, 1].min() + c[i][:, 1].max()) / 2 for i in ok])

    def faces(self, *names, low=None):
        """(faces, uv in 0..1 of that piece's own sheet), without what lies under `low` on the neck."""
        fs, us = [], []
        for n in names:
            a, b = PIECE[n]
            f, u = self.M["f"][a:b], self.M["uv"][a:b]
            if low is not None:
                k = self.v[f][..., 2].min(1) > low
                f, u = f[k], u[k]
            fs.append(f), us.append(u - [np.floor(u[..., 0].min()), 0])
        return np.concatenate(fs), np.concatenate(us)

    def rim(self, side="L", what="lid"):
        """The lid margin as a ring of points; or the edge of the lips."""
        rings = loops(self.M["f"][:9230])
        if what == "lips":
            return L(rings[1])
        c = [q for q in rings if len(q) == 42]
        return L(next(q for q in c if (self.v[q][:, 0].mean() > 0) == (side == "L")))

    def lash_strips(self):
        """The scan model's lash cards as sheets of points, root to tip: [(upper?, (along, out, 3))]."""
        out = []
        import scipy.sparse as sp
        from scipy.sparse.csgraph import connected_components
        for a, b in ((25304, 25844), (25844, 26384)):
            f, u = self.M["f"][a:b], self.M["uv"][a:b]
            n = len(self.v)
            _, l = connected_components(sp.coo_matrix((np.ones(f.size), (f.ravel(), np.roll(f, 1, 1).ravel())), (n, n)), directed=False)
            for c in np.unique(l[f[:, 0]]):
                k = l[f[:, 0]] == c
                q, i = np.unique(f[k].ravel(), return_index=True)
                uv = u[k].reshape(-1, 2)[i]
                o = np.lexsort((uv[:, 1].round(4), uv[:, 0].round(3)))
                g = q[o].reshape(-1, 6)
                P = self.v[g]
                e = self.ball["L" if P[..., 0].mean() > 0 else "R"]
                if np.linalg.norm(P[:, 0] - e, axis=1).mean() > np.linalg.norm(P[:, -1] - e, axis=1).mean():
                    P, g = P[:, ::-1], g[:, ::-1]
                out.append((P[:, 0, 2].mean() > e[2], P, g))
        return out
