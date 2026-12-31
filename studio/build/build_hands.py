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
p = Person("you")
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
    "feel": (dict(curls=[(18, 22, 12), (24, 26, 14), (22, 24, 12), (30, 30, 16)], thumb=(10, 8, 8), wrist=-12), ("tips", (2, 3, 4)), 52),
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


reset()
coat = material("coat", "cotton", (.86, .88, .90), sheen=.2)
sm = skin_material("skin_you", b2)
P_ = Pack(out)
shown = []
only = [a[5:] for a in sys.argv if a.startswith('only=')]
for name, (kw, (kind, fs), tilt) in SHAPES.items():
    if only and name not in only:
        continue
    q_, _ = pinch(kw) if kind == "pinch" else hand(**kw)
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
    if kind == "tips":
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
    V, N = (m["v"] - c) @ R.T, n @ R.T
    if kind in ("tips", "ulnar"):                # the lowest flesh touches nought
        near = np.linalg.norm(V[:, :2], axis=1) < .028
        V[:, 2] -= np.percentile(V[near][:, 2], .4)
    else:
        E = (np.array(ends) - c) @ R.T
        print(name, "pinch gap mm", round(float(np.linalg.norm(E[0] - E[1]) * 1000), 1))
    # the sleeve: a cuff round the forearm
    a_ = ((wr + (el - wr) / np.linalg.norm(el - wr) * np.array([.062, .075, .10, .150, .20])[:, None]) - c) @ R.T
    if kind in ("tips", "ulnar"):
        a_ = a_ - [0, 0, 0]
    sl = tube(a_, [.0400, .0395, .0410, .0440, .0480], coat, 40, "sleeve")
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
