"""A person from MakeHuman's CC0 base mesh and targets (makehumancommunity/makehuman, LICENSE.ASSETS.md): shaped by
age, sex, build and face, scaled to the case's height and weight, and posed with MakeHuman's own skeleton.

The faces are blends of generic targets; none is taken from, or meant to resemble, a real person.
Units out: metres, y up, z forward, +x the person's LEFT. Coordinates in the source are decimetres.
"""
import json, os, re
import numpy as np

DATA = os.environ.get("MAKEHUMAN_DATA", os.path.expanduser("~/w/ext/makehuman/makehuman/data"))
_base = None


def base():
    global _base
    if _base:
        return _base
    v, vt, faces, fuv, groups, g = [], [], [], [], [], None
    names = []
    for line in open(f"{DATA}/3dobjs/base.obj"):
        p = line.split()
        if not p:
            continue
        if p[0] == "v":
            v.append([float(x) for x in p[1:4]])
        elif p[0] == "vt":
            vt.append([float(x) for x in p[1:3]])
        elif p[0] == "g":
            g = p[1]
            if g not in names:
                names.append(g)
        elif p[0] == "f":
            a = [q.split("/") for q in p[1:]]
            faces.append([int(q[0]) - 1 for q in a])
            fuv.append([int(q[1]) - 1 for q in a])
            groups.append(names.index(g))
    _base = dict(v=np.array(v), vt=np.array(vt), f=np.array(faces), fuv=np.array(fuv), g=np.array(groups), names=names)
    return _base


def group_faces(*names):
    b = base()
    ids = [i for i, n in enumerate(b["names"]) if any(re.fullmatch(p, n) for p in names)]
    return np.isin(b["g"], ids)


_cache = {}


def target(path):
    if path not in _cache:
        idx, d = [], []
        for line in open(f"{DATA}/targets/{path}.target"):
            if line.startswith("#") or not line.strip():
                continue
            p = line.split()
            idx.append(int(p[0]))
            d.append([float(x) for x in p[1:4]])
        _cache[path] = (np.array(idx, int), np.array(d).reshape(-1, 3))
    return _cache[path]


def has(path):
    return os.path.exists(f"{DATA}/targets/{path}.target")


def split(x, lo, mid, hi):
    """x in 0..1 as weights of the low, middle and high shapes."""
    return {lo: max(0, 1 - 2 * x), mid: 1 - abs(2 * x - 1), hi: max(0, 2 * x - 1)}


def shape(sex, age, muscle=0.5, weight=0.5, height=0.5, proportions=0.5, face=None):
    """Vertices (dm) of the whole base mesh, helpers and joint cubes included, so that they follow the shape."""
    v = base()["v"].copy()
    old = np.clip((age - 25) / 65, 0, 1)
    ages = {"young": 1 - old, "old": old}
    mus = split(muscle, "minmuscle", "averagemuscle", "maxmuscle")
    wei = split(weight, "minweight", "averageweight", "maxweight")
    hei = split(height, "minheight", "", "maxheight")
    pro = split(proportions, "uncommonproportions", "", "idealproportions")
    todo = []
    for a, wa in ages.items():
        todo.append((f"macrodetails/asian-{sex}-{a}", wa))
        for m, wm in mus.items():
            for w, ww in wei.items():
                k = wa * wm * ww
                todo.append((f"macrodetails/universal-{sex}-{a}-{m}-{w}", k))
                for h, wh in hei.items():
                    if h:
                        todo.append((f"macrodetails/height/{sex}-{a}-{m}-{w}-{h}", k * wh))
                for q, wq in pro.items():
                    if q:
                        todo.append((f"macrodetails/proportions/{sex}-{a}-{m}-{w}-{q}", k * wq))
    for name, k in (face or {}).items():
        if k:
            for side in ("l-", "r-") if "@" in name else ("",):
                todo.append((name.replace("@", side), k))
    for path, k in todo:
        if abs(k) < 1e-6:
            continue
        if not has(path):
            if "proportions" in path or "height" in path:
                continue
            raise SystemExit("no target " + path)
        i, d = target(path)
        v[i] += k * d
    return v


def body_volume(v):
    b = base()
    f = b["f"][group_faces("body")]
    t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    a, c, d = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    return abs(np.einsum("ij,ij->i", a, np.cross(c, d)).sum() / 6)


def stature(v):
    b = base()
    used = np.unique(b["f"][group_faces("body")])
    return v[used, 1].max() - v[used, 1].min()


def fit(sex, age, height_cm, weight_kg, muscle, face=None, density=1.01, proportions=0.5):
    """The build whose stature and mass (body volume at `density` kg/l, air in the lungs included) are the case's."""
    h, w = 0.5, 0.5
    for _ in range(25):
        v = shape(sex, age, muscle, w, h, proportions, face)
        eh, ew = height_cm / 10 - stature(v), weight_kg - body_volume(v) * density
        h, w = np.clip(h + eh / 9, 0, 1), np.clip(w + ew / 90, 0, 1)
        if abs(eh) < 0.005 and abs(ew) < 0.05:
            break
    return v, dict(height=float(stature(v) * 10), weight=float(body_volume(v) * density), h=float(h), w=float(w))


_rig = None


def rig():
    global _rig
    if _rig:
        return _rig
    r = json.load(open(f"{DATA}/rigs/default.mhskel"))
    w = json.load(open(f"{DATA}/rigs/default_weights.mhw"))["weights"]
    order, seen = [], set()
    def add(n):
        if n in seen:
            return
        p = r["bones"][n]["parent"]
        if p:
            add(p)
        seen.add(n)
        order.append(n)
    for n in r["bones"]:
        add(n)
    W = np.zeros((len(base()["v"]), len(order)), np.float32)
    for n, l in w.items():
        for i, x in l:
            W[int(i), order.index(n)] = x
    s = W.sum(1, keepdims=True)
    W[s[:, 0] == 0, order.index("root")] = 1
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    _rig = dict(order=order, parent=[r["bones"][n]["parent"] for n in order], joints=r["joints"],
                head=[r["bones"][n]["head"] for n in order], tail=[r["bones"][n]["tail"] for n in order], W=W)
    return _rig


def joints(v):
    r = rig()
    j = {k: v[np.array(ids, int)].mean(0) for k, ids in r["joints"].items()}
    return {n: (j[h], j[t]) for n, h, t in zip(r["order"], r["head"], r["tail"])}


def rot(axis, deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = np.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def pose(v, turns, jo=None):
    """Turn bones about their heads. `turns`: bone -> list of (axis, degrees) in the REST frame's axes, applied in
    order; children follow. Returns posed vertices and each bone's 4x4. Dual-quaternion blending keeps the volume of
    shoulders and hips."""
    r, jo = rig(), jo or joints(v)
    M = {}
    for n, p in zip(r["order"], r["parent"]):
        R = np.eye(3)
        for ax, d in turns.get(n, []):
            R = rot(ax, d) @ R
        h = jo[n][0]
        L = np.eye(4)
        L[:3, :3] = R
        L[:3, 3] = h - R @ h
        M[n] = (M[p] if p else np.eye(4)) @ L
    mats = np.stack([M[n] for n in r["order"]])
    return dqs(v, r["W"], mats), M


def quat(R):
    m = R
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1) * 2
        return np.array([s / 4, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s])
    i = int(np.argmax(np.diag(m)))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = np.sqrt(1 + m[i, i] - m[j, j] - m[k, k]) * 2
    q = np.zeros(4)
    q[0] = (m[k, j] - m[j, k]) / s
    q[1 + i] = s / 4
    q[1 + j] = (m[j, i] + m[i, j]) / s
    q[1 + k] = (m[k, i] + m[i, k]) / s
    return q


def qmul(a, b):
    w1, x1, y1, z1 = np.moveaxis(a, -1, 0)
    w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
    return np.stack([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2], -1)


def dqs(v, W, mats):
    q = np.stack([quat(m[:3, :3]) for m in mats])
    root = q[0]
    q[(q @ root) < 0] *= -1
    t = np.concatenate([np.zeros((len(mats), 1)), mats[:, :3, 3]], 1)
    d = 0.5 * qmul(t, q)
    # signs per vertex against its strongest bone
    top = q[np.argmax(W, 1)]
    s = np.sign(top @ q.T)
    s[s == 0] = 1
    Q, D = (W * s) @ q, (W * s) @ d
    n = np.linalg.norm(Q, axis=1, keepdims=True)
    Q, D = Q / n, D / n
    c = Q * [1, -1, -1, -1]
    tr = 2 * qmul(D, c)[:, 1:]
    p = np.concatenate([np.zeros((len(v), 1)), v], 1)
    return qmul(qmul(Q, p), c)[:, 1:] + tr


if __name__ == "__main__":
    for nm, a in {"tan": ("male", 52, 170, 78, 0.5), "lim": ("female", 47, 158, 52, 0.42), "ong": ("male", 63, 168, 68, 0.42)}.items():
        v, m = fit(*a)
        print(nm, m)
