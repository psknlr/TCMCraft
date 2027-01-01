"""The learner's hands in five working shapes, cut at the forearm and sleeved.   build_hands.py <out> [q=1] [look]
Each is packed about its own working point (where it touches), +z out of the skin it works on, fingers towards +y."""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figure import *
from bakery import *

out = sys.argv[1]
q = float(sys.argv[2]) if len(sys.argv) > 2 else 1
CACHE = os.environ.get("CACHE", "/tmp/cache")
os.makedirs(CACHE, exist_ok=True)
sz = lambda n: max(256, int(n * min(1, q)) // 64 * 64)
p = Person("you", "hand")
o_ = rig()["order"]
S = "R"
S2 = sz(1536)
b2 = f"{CACHE}/you_hand{S2}"
if not os.path.exists(b2 + "_col.png"):
    p.paint_body(S2, b2, (2, 1))
jo = p.jo


def hand(curls, thumb=(0, 0, 0), spread=0, wrist=0, dev=0):
    """curls: (knuckle, middle, end) degrees for index, middle, ring, little; thumb: (across, bend, tip)."""
    P = Pose(p.dm)
    k = jo[f"finger2-1.{S}"][0], jo[f"finger5-1.{S}"][0], jo[f"wrist.{S}"][0]
    across = k[1] - k[0]
    n = np.cross(k[0] - k[2], across)            # out of the back of the hand or the palm
    n /= np.linalg.norm(n)
    for fi, c in zip((2, 3, 4, 5), curls):
        for seg, a in zip((1, 2, 3), c):
            b = f"finger{fi}-{seg}.{S}"
            d = jo[b][1] - jo[b][0]
            P.R[b] = rot(np.cross(d, n), a)
        b = f"finger{fi}-1.{S}"
        P.R[b] = rot(n, (fi - 3.4) * spread) @ P.R[b]
    d = jo[f"finger1-2.{S}"][1] - jo[f"finger1-2.{S}"][0]
    P.R[f"finger1-1.{S}"] = rot(across, thumb[0]) @ rot(np.cross(d, n), thumb[1] * .5)
    P.R[f"finger1-2.{S}"] = rot(np.cross(d, n), thumb[1])
    P.R[f"finger1-3.{S}"] = rot(np.cross(d, n), thumb[2])
    P.R[f"wrist.{S}"] = rot(n, dev) @ rot(across, wrist)
    return P, n


SHAPES = {
    "feel": (dict(curls=[(34, 34, 18), (38, 38, 20), (36, 34, 18), (34, 30, 16)], thumb=(10, 8, 8), wrist=-12), ("row", (2, 3, 4)), 0),
    "touch": (dict(curls=[(22, 16, 8), (30, 24, 12), (52, 60, 30), (56, 62, 30)], thumb=(14, 16, 14), wrist=-10), ("tips", (2, 3)), 48),
    "hold": (dict(curls=[(40, 46, 22), (44, 48, 24), (56, 60, 34), (60, 62, 34)], thumb=(30, 18, 20), wrist=-8), ("pinch", (1, 2)), 40),
    "press": (dict(curls=[(18, 26, 16), (20, 28, 16), (22, 30, 16), (24, 32, 18)], thumb=(4, 6, 4), wrist=-28), ("tips", (1,)), 34),
    "roll": (dict(curls=[(34, 48, 26), (40, 54, 28), (46, 58, 30), (50, 60, 30)], thumb=(12, 16, 12), wrist=-6), ("ulnar", ()), 0),
}
def pinch(kw):
    """Bring the pads of thumb and index together on a needle, the middle finger beside them."""
    from scipy.optimize import minimize
    E_ = np.eye(len(o_))
    def ends(P, fs=(1, 2, 3)):
        M = P.mats()
        r = []
        for i in fs:
            b = o_.index(f"finger{i}-3.{S}")
            r.append((M[b] @ np.append(jo[f"finger{i}-3.{S}"][1], 1))[:3])
        return r
    x0 = np.array([*kw["thumb"], *kw["curls"][0], kw["curls"][1][0], kw["curls"][1][1], 0.0])
    def make(x):
        k = dict(kw)
        k["thumb"] = tuple(x[:3])
        k["curls"] = [tuple(x[3:6]), (x[6], x[7], kw["curls"][1][2])] + list(kw["curls"][2:])
        P, n = hand(**k)
        d = jo[f"finger1-2.{S}"][1] - jo[f"finger1-2.{S}"][0]
        P.R[f"finger1-1.{S}"] = rot(d, x[8]) @ P.R[f"finger1-1.{S}"]
        return P, n
    def cost(x):
        a, b, c = ends(make(x)[0])
        g = np.linalg.norm(a - b) * 100
        return (g - 9) ** 2 + .25 * (np.linalg.norm(a - c) * 100 - 14) ** 2 + .010 * ((x - x0) ** 2).sum()
    r = minimize(cost, x0, method="Nelder-Mead", options=dict(maxiter=1500, xatol=.05, fatol=.01, initial_simplex=np.vstack([x0] + [x0 + np.eye(9)[i] * 14 for i in range(9)])))
    print("pinch cost", round(r.fun, 2), np.round(r.x, 0))
    return make(r.x)


PLACES = (-.0142, 0., .0150)     # the three tips along the artery: as near the measured places (.0114, .0149) as tips this wide can lie


def row(kw, slope=np.radians(52)):
    """Set index, middle and ring down in one line, their pads level, each end joint standing at `slope` to the skin.
    Returns the pose and the turn that brings the skin under them to z = 0."""
    from scipy.optimize import minimize
    W = rig()["W"]
    E_ = np.eye(len(o_))
    skin = {}
    for f in (2, 3, 4):
        w = W[:, o_.index(f"finger{f}-3.{S}")]
        skin[f] = np.nonzero(w > .6)[0]
    allk = np.concatenate([skin[f] for f in (2, 3, 4)])
    cut = np.cumsum([0] + [len(skin[f]) for f in (2, 3, 4)])
    x0 = np.array([*kw["curls"][0][:2], *kw["curls"][1][:2], *kw["curls"][2][:2], 0, 0, 0, 0, 0, 0], float)

    def make(x):
        k = dict(kw)
        k["curls"] = [(x[0], x[1], x[1] * .55), (x[2], x[3], x[3] * .55), (x[4], x[5], x[5] * .55), kw["curls"][3]]
        P, n = hand(**k)
        for i, f in enumerate((2, 3, 4)):
            b = f"finger{f}-1.{S}"
            P.R[b] = rot(n, x[6 + i]) @ P.R[b]
        return P, n

    def frame(P, x):
        M = P.mats()
        J = lambda b, t=0: to_b((M[o_.index(b)] @ np.append(jo[b][t], 1))[:3][None])[0]
        k2, k5, wr = J(f"finger2-1.{S}"), J(f"finger5-1.{S}"), J(f"wrist.{S}")
        y = (k2 + k5) / 2 - wr
        y /= np.linalg.norm(y)
        z = np.cross(k2 - k5, y)
        z /= np.linalg.norm(z)
        tip = J(f"finger3-3.{S}", 1)
        if (tip - wr) @ z > 0:                   # z leaves the back of the hand
            z = -z
        R = np.stack([np.cross(y, z), y, z])
        t, r, w = np.radians(x[9] + 30), np.radians(x[10]), np.radians(x[11])
        Rx = np.array([[1, 0, 0], [0, np.cos(t), np.sin(t)], [0, -np.sin(t), np.cos(t)]])
        Ry = np.array([[np.cos(r), 0, np.sin(r)], [0, 1, 0], [-np.sin(r), 0, np.cos(r)]])
        Rz = np.array([[np.cos(w), -np.sin(w), 0], [np.sin(w), np.cos(w), 0], [0, 0, 1]])
        return Rz @ Ry @ Rx @ R, J

    def touch(P, x):
        R, J = frame(P, x)
        v = to_b(P.apply(pts=p.dm[allk], W=W[allk])) @ R.T
        c, st = [], []
        for i, f in enumerate((2, 3, 4)):
            q = v[cut[i]:cut[i + 1]]
            low = q[:, 2] < q[:, 2].min() + .0010
            c.append([*q[low][:, :2].mean(0), q[:, 2].min()])
            d = R @ (J(f"finger{f}-3.{S}", 1) - J(f"finger{f}-3.{S}"))
            st.append(np.arcsin(np.clip(-d[2] / np.linalg.norm(d), -1, 1)))
        return np.array(c), np.array(st), R

    def cost(x):
        P, _ = make(x)
        c, st, _ = touch(P, x)
        e = (c - c[1]) * 1000 - np.array([[a * 1000, 0, 0] for a in PLACES])
        return (e ** 2).sum() * 2.5 + 60 * ((st - slope) ** 2).sum() + .0015 * ((x[:6] - x0[:6]) ** 2).sum() + .006 * (x[6:9] ** 2).sum() + .004 * (x[9:] ** 2).sum() + sum(max(0, 8 - a) ** 2 for a in x[:6])
    best = None
    for lift in (0, 20):
        x1 = x0.copy()
        x1[9] = lift
        for _ in range(3):
            r = minimize(cost, x1, method="Powell", options=dict(maxiter=16, xtol=.05, ftol=1e-4))
            x1 = r.x
        if best is None or r.fun < best.fun:
            best = r
    P, _ = make(best.x)
    c, st, R = touch(P, best.x)
    print("three fingers mm", np.round((c - c[1]) * 1000, 1).tolist(), "slope", np.round(np.degrees(st)).tolist(), "cost", round(best.fun, 2), np.round(best.x).tolist())
    return P, R, c[1] @ R


reset()
coat = material("coat", "cotton", (.86, .88, .90), sheen=.2)
sm = skin_material("skin_you", b2)
P_ = Pack(out)
shown = []
only = [a[5:] for a in sys.argv if a.startswith('only=')]
for name, (kw, (kind, fs), tilt) in SHAPES.items():
    if only and name not in only:
        continue
    laid = row(kw) if kind == "row" else None
    q_ = laid[0] if laid else (pinch(kw) if kind == "pinch" else hand(**kw))[0]
    v = to_b(q_.apply())
    at = lambda b, t=False: to_b(q_.apply(pts=jo[b][1 if t else 0][None], W=np.eye(len(o_))[[o_.index(b)]]))[0]
    arm = p.ex[:, p.names.index("arm")]
    wr, el = at(f"wrist.{S}"), at(f"lowerarm01.{S}")
    keep = np.isin(p.part, [1, 2]) & (((v[p.f].mean(1) - wr) @ ((el - wr) / np.linalg.norm(el - wr))) < .115) & (v[p.f].mean(1)[:, 0] < at("upperarm01.R")[0] - .05) & (arm[p.f].mean(1) > .5)
    m = refine(v, p.f[keep], p.uv[keep], p.part[keep], 2, p.ex)
    n = normals(m["v"], tris(m["f"], m["uv"])[0])
    k = [at(f"finger2-1.{S}"), at(f"finger5-1.{S}")]
    y = (k[0] + k[1]) / 2 - wr
    y /= np.linalg.norm(y)
    pal = np.cross(k[1] - k[0], y)
    pal /= np.linalg.norm(pal)
    tipc = np.mean([at(f"finger{i}-3.{S}", True) for i in (2, 3)], 0)
    if (tipc - wr) @ pal < 0:                    # the palm is the side the fingers bend towards
        pal = -pal
    ends = [at(f"finger{i}-3.{S}", True) for i in fs]
    if kind in ("tips", "row"):
        c = np.mean(ends, 0)
        z = -pal
    elif kind == "pinch":
        c = np.mean(ends, 0)
        z = -pal
    else:                                        # the little finger's side of the hand
        c = k[1] * .6 + wr * .4 + (k[1] - k[0]) / np.linalg.norm(k[1] - k[0]) * .012 - pal * .0
        z = -(k[1] - k[0]) / np.linalg.norm(k[1] - k[0])
    z = z - y * (z @ y)
    z /= np.linalg.norm(z)
    x = np.cross(y, z)
    R = np.stack([x, y, z])
    t = np.radians(tilt)
    R = np.array([[1, 0, 0], [0, np.cos(t), np.sin(t)], [0, -np.sin(t), np.cos(t)]]) @ R
    if laid:
        R, c = laid[1], laid[2]
    V, N = (m["v"] - c) @ R.T, n @ R.T
    if kind in ("tips", "ulnar", "row"):         # the lowest flesh touches nought
        near = np.linalg.norm(V[:, :2], axis=1) < .028
        V[:, 2] -= np.percentile(V[near][:, 2], .4)
    else:
        E = (np.array(ends) - c) @ R.T
        print(name, "pinch gap mm", round(float(np.linalg.norm(E[0] - E[1]) * 1000), 1))
    if laid:                                     # the finer mesh rounds the pads: centre the three on their measured places
        off = np.zeros(3)
        for x0, want in ((PLACES[0], -.0114), (0, 0), (PLACES[2], .0149)):
            k_ = np.nonzero((np.abs(V[:, 0] - x0) < .006) & (np.abs(V[:, 1]) < .012))[0]
            pad = V[k_[V[k_, 2] < V[k_, 2].min() + .001]].mean(0)
            print("pad mm", np.round(pad * 1000, 1).tolist())
            off += (pad - [want, 0, 0]) / 3
        off[2] = 0
        V -= off
        c = c + off @ R                          # the sleeve goes with it
    # the sleeve: a cuff round the forearm
    d_ = (el - wr) / np.linalg.norm(el - wr)
    along = np.concatenate([[.0610, .0600, .0615, .066, .075, .0795, .082], np.linspace(.090, .56, 44)])
    rad = np.concatenate([[.0385, .0398, .0404, .0404, .0403, .0403, .0395], np.interp(np.linspace(.090, .56, 44), [.09, .20, .32, .56], [.0400, .0470, .0540, .0640])])
    a_ = ((wr + d_ * along[:, None]) - c) @ R.T
    sl = tube(a_, rad.tolist(), coat, 44, "sleeve")
    uv_ = np.zeros(len(sl.data.loops) * 2, np.float32)         # a fine poplin, not a knit
    sl.data.uv_layers["uv"].data.foreach_get("uv", uv_)
    sl.data.uv_layers["uv"].data.foreach_set("uv", (uv_.reshape(-1, 2) * [3, 3]).astype(np.float32).reshape(-1))
    co_ = np.zeros(len(sl.data.vertices) * 3, np.float32)       # it is cloth: folds gather towards the cuff
    sl.data.vertices.foreach_get("co", co_)
    co_ = co_.reshape(-1, 3).astype(float)
    ax_ = (a_[-1] - a_[0]) / np.linalg.norm(a_[-1] - a_[0])
    t_ = (co_ - a_[0]) @ ax_
    rd_ = co_ - a_[0] - t_[:, None] * ax_
    rn_ = rd_ / (np.linalg.norm(rd_, axis=1, keepdims=True) + 1e-9)
    w_ = np.cross(ax_, [0.3, 0.2, 0.9])
    an_ = np.arctan2(rn_ @ (w_ / np.linalg.norm(w_)), rn_ @ np.cross(ax_, w_ / np.linalg.norm(w_)))
    k_ = smooth(.020, .050, t_) * smooth(0, .01, np.linalg.norm(rd_, axis=1))
    fold = .0030 * np.sin(t_ * 95 + 1.6 * np.sin(an_ * 1 + 1) + 2.2 * noise(co_, 14, 5)) * np.exp(-t_ / .16) + .0034 * fbm(co_, 11, 3, 9) + .0010 * fbm(co_, 45, 2, 4)
    sl.data.vertices.foreach_set("co", (co_ + rn_ * (fold * k_)[:, None]).astype(np.float32).reshape(-1))
    sl.data.update()
    hv_ = V - a_[0]                                             # the arm inside it is drawn in, so that no skin comes through the cloth
    ht_ = hv_ @ ax_
    in_ = smooth(.008, .022, ht_)
    V = V - (hv_ - ht_[:, None] * ax_) * (.16 * in_)[:, None]
    f, uv = m["f"], m["uv"]
    key = np.concatenate([f.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 65535).astype(int)], 1)
    _, first, iv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    vi, g4 = f.reshape(-1)[first], iv.reshape(-1, 4)
    idx = np.concatenate([g4[:, [0, 1, 2]], g4[:, [0, 2, 3]]]).reshape(-1)
    # how open each place is to the light: rays against the hand itself
    from mathutils.bvhtree import BVHTree
    co, tr = V.tolist(), np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]).tolist()
    bvh = BVHTree.FromPolygons(co, tr)
    rng = np.random.default_rng(3)
    d = rng.normal(size=(24, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    ao = np.zeros(len(V))
    some = np.random.default_rng(1).permutation(len(V))[:5000]
    for i in some:
        s_ = 0
        for w in d:
            w2 = w + N[i] * 1.02
            w2 /= np.linalg.norm(w2) + 1e-9
            s_ += bvh.ray_cast(Vector(V[i] + N[i] * .0006), Vector(w2), .05)[0] is None
        ao[i] = s_ / 24
    d_, i_ = cKDTree(V[some]).query(V, k=5)
    w_ = 1 / (d_ + 1e-4)
    ao = (ao[some][i_] * w_).sum(1) / w_.sum(1)
    P_.mesh(name, V[vi], N[vi], idx, uv.reshape(-1, 2)[first], np.stack([ao[vi], np.zeros(len(vi))], 1), kind="hand", groups=[dict(mat="hand", start=0, count=int(idx.size))])
    P_.add(sl, None, kind="sleeve", of=name)
    P_.meshes[-1]["name"] = name + "-sleeve"
    if "look" in sys.argv:
        o = raw(name, V, f, uv, sm)
        for w in (o, sl):
            w.location = (len(shown) * .16 - .32, 0, 0)
        shown.append(o)
if "look" in sys.argv:
    fl = sheet((0, 0, -.0005), 2, 2, material("fl", col=(.5, .42, .36), rough=.6))
    world((.8, .85, .9), .5)
    sun_area((-.4, .5, .8), (0, 0, 0), .4, 6)
    camera((.0, .52, .34) if not only else (-.52, .34, .22), (0, -.04, .02) if not only else (-.32, 0, .02), 40 if not only else 60)
    render(out + "/look.png", 1100 if not only else 560, 460, 16)
P_.save(skin=dict(hand=os.path.basename(b2)))
