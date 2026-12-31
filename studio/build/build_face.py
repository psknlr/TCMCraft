"""A patient's mouth at the tongue station: head tilted a little back, mouth open, tongue out; and the same with the
tongue lifted.   build_face.py <who> <out> [q=1] [look]"""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figure import *
from bakery import *

who, out = sys.argv[1], sys.argv[2]
q = float(sys.argv[3]) if len(sys.argv) > 3 else 1
t0 = time.time()
say = lambda *a: print(f"[{time.time() - t0:5.0f}s]", *a, flush=True)
CACHE = os.environ.get("CACHE", "/tmp/cache")
os.makedirs(CACHE, exist_ok=True)
sz = lambda n: max(256, int(n * min(1, q)) // 64 * 64)
reset()
F = Figure(who, "seated", 2)
p = F.p
opened = {"expression/units/asian/mouth-open": 1.35, "expression/units/asian/mouth-depression": .15, "mouth/mouth-scale-horiz-incr": .9}
for n, k in opened.items():
    i, x = target(n)
    p.dm[i] += x * k
F.q = seated(p.dm)
F.posed = to_b(F.q.apply()) + F.shift
F.keys = {}
# the inside of the mouth stays inside the cheeks when it opens
inn = np.setdiff1d(p.f[p.part == 4], p.f[p.part == 0])
F.posed[inn, 0] *= .72
inside_ = F.posed[inn].copy()
# the ring of vertices where the lips' skin meets the inside of the mouth
rim = np.intersect1d(p.f[p.part == 4], p.f[p.part == 0])
R_ = F.posed[rim]
mid = R_[np.abs(R_[:, 0]) < .010]
zm = (mid[:, 2].max() + mid[:, 2].min()) / 2
gap = (np.median(mid[mid[:, 2] > zm][:, 2]), np.median(mid[mid[:, 2] < zm][:, 2]))
face_ = F.posed[np.unique(p.f[p.part == 0])]
lipz = face_[(np.abs(face_[:, 0]) < .012) & (face_[:, 2] < gap[1] + .004) & (face_[:, 2] > gap[1] - .012)]
front = lipz[:, 1].min()
wide = np.abs(R_[:, 0]).max()
say("mouth", "gap", np.round(gap, 4), "front", round(front, 4), "half width", round(wide, 4))
cz = (gap[0] + gap[1]) / 2
C = L([0, front, gap[1]])        # the lower lip's upper edge at its foremost
# then the head goes back, so the chin clears the neck: everything in the mouth goes with it
base_ = L([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
F.M = F.q.mats()
was = F.carry(base_)
F.q.turn("neck01", [1, 0, 0], -5).turn("neck03", [1, 0, 0], -7).turn("head", [1, 0, 0], -9)
F.M = F.q.mats()
F.posed = to_b(F.q.apply()) + F.shift
F.posed[inn] = 0
now = F.carry(base_)
Rt = (now[1:] - now[0]).T @ np.linalg.inv((was[1:] - was[0]).T)
back = lambda v: (np.asarray(v) - was[0]) @ Rt.T + now[0]
F.posed[inn] = back(inside_)
say("tilt", round(float(np.degrees(np.arccos((np.trace(Rt) - 1) / 2))), 1))
m = F.whole()
HW = float(np.clip(wide * 1.02, .0205, .0240))


def path(t, lifted=False):
    """The tongue's midline from root (0) to tip (1): place and direction of its upper side."""
    k = L([[.054, -.004], [.038, .0035], [.022, .0070], [.008, .0062], [-.004, .0010], [-.0135, -.0080], [-.0205, -.0190], [-.0250, -.0315]]) if not lifted else \
        L([[.040, -.012], [.030, -.010], [.022, -.004], [.0165, .005], [.013, .014], [.0125, .0215], [.0145, .0285], [.019, .033]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(k, axis=0).T))])
    from scipy.interpolate import CubicSpline
    f = CubicSpline(s / s[-1], k)
    return f(t), f(t, 1) / np.linalg.norm(f(t, 1), axis=-1, keepdims=True), s[-1]


def tongue(nu=112, nv=150, swell=0., teeth=0., lifted=False):
    """The whole closed surface: u round it (0..0.5 is the upper side, left to right), v along it."""
    v = np.linspace(0, 1, nv) ** .9
    c, d, length = path(v, lifted)
    a = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    # width and thickness along the length; the tip closes round
    tip = np.sqrt(np.clip(1 - np.clip((v - .66) / .34, 0, 1) ** 2.6, 0, 1))
    w = HW * np.interp(v, [0, .35, .50, .70, 1], [.97, .97, .985, 1.06, 1.05]) * tip * (1 + .10 * swell)
    h = np.interp(v, [0, .4, .8, 1], [.0085, .0070, .0055, .0042]) * np.sqrt(tip) * (1 + .16 * swell)
    if lifted:
        w, h = w * .92, h * .8
    along = (v * length)[:, None]
    ca, sa = np.cos(a), np.sin(a)
    x = -np.sign(ca) * np.abs(ca) ** .82
    z = np.sign(sa) * np.abs(sa) ** .80
    side = np.abs(ca)[None] ** 6
    phase = (along * 1000 - 3 + 1.1 * np.sin(along * 210)) / 7.4
    dent = np.exp(-((phase - np.round(phase)) / .30) ** 2) * smooth(.30, .42, v)[:, None] * smooth(.97, .86, v)[:, None]
    X = x[None] * w[:, None] * (1 - teeth * .034 * dent * (.75 + .45 * np.sin(along * 470 + np.sign(ca)[None])) * side) + 0
    Z = z[None] * h[:, None]
    # upper side: a shallow groove down the middle, edges rolled; under side flatter
    g = np.where(sa > 0, 1, .7)[None]
    Z = Z * g - np.where(sa > 0, 1, 0)[None] * .0016 * np.exp(-(X / .0035) ** 2) * smooth(.05, .3, v)[:, None] * smooth(.99, .8, v)[:, None]
    if lifted:                       # the fold that ties it to the floor of the mouth
        Z = Z - np.where(sa < 0, 1, 0)[None] * .0030 * np.exp(-(X / .0016) ** 2) * smooth(.75, .35, v)[:, None]
    n2 = np.stack([-d[:, 1], d[:, 0]], 1)     # along (y, z): the upper side's outward direction
    if n2[len(n2) // 2] @ (L([1, -.3]) if lifted else L([-1, 1.0])) < 0:      # lifted, its upper side turns to the palate
        n2 = -n2
    Y = c[:, None, 0] + Z * n2[:, None, 0]
    ZZ = c[:, None, 1] + Z * n2[:, None, 1]
    V = np.stack([X, Y, ZZ], -1) + C
    U = np.stack([np.broadcast_to(X * 1000 / 60 + .5, X.shape), np.broadcast_to(along * 1000 / 100, X.shape)], -1)
    top = np.broadcast_to((sa >= 0)[None], X.shape)
    f = []
    for j in range(nv - 1):
        i = np.arange(nu)
        k = (i + 1) % nu
        f.append(np.stack([j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i], 1))
    f = np.concatenate(f)
    end = len(V.reshape(-1, 3))
    return V.reshape(-1, 3), f, U.reshape(-1, 2), top.reshape(-1)


def hang_(v, deg=11):
    """The tongue lies over the lower lip: less tilted than the head it is in."""
    a = np.radians(deg)
    y, z = v[..., 1] - C[1], v[..., 2] - C[2]
    k = smooth(.012, -.012, y)
    c, s = np.cos(a * k), np.sin(a * k)
    return np.stack([v[..., 0], C[1] + y * c - z * s, C[2] + y * s + z * c], -1)


def facing(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v)
    for k in range(4):
        np.add.at(n, f[:, k], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-15
    return n


S1 = sz(2048)
b1 = f"{CACHE}/{who}_mouth{S1}"
p.o["skin"] = {**p.o["skin"], "lipblood": .80, "beard": p.o["skin"]["beard"] * .6, "rim": p.rest[np.intersect1d(p.f[p.part == 4], p.f[p.part == 0])]}
if not os.path.exists(b1 + "_col.png"):
    p.paint_head(S1, b1)
S2 = sz(1024)
b2 = f"{CACHE}/{who}_body{S2}"
if not os.path.exists(b2 + "_col.png"):
    p.paint_body(S2, b2)
if "paint" in sys.argv:
    sys.exit()
say("painted")
hm, bm_ = skin_material("skin_head", b1), skin_material("skin_body", b2)
part, r = m["part"], m["rest"][m["f"]].mean(1)
nz = to_b(p.jo["neck01"][0])[2]
head_o, head_a = F.cut(np.isin(part, [0, 5]), "head", hm)
neck_o, neck_a = F.cut((part == 1) & (r[:, 2] > nz - .12) & (np.abs(r[:, 0]) < .20), "neck", bm_)
mm = material("mouth", col=(.34, .055, .05), rough=.2, sss=.002)
mouth_o, mouth_a = F.cut(part == 4, "mouth", mm)
tm = material("tongue", col=(.42, .16, .15), rough=.35, sss=.0025)
T = {}
for nm, k in (("tongue", {}), ("under", dict(lifted=True))):
    v, f, uv, top = tongue(**k)
    v = back(v if k else hang_(v))
    n = facing(v, f)
    c = v.mean(0)
    if ((v - np.repeat(v.reshape(150, 112, 3).mean(1), 112, 0)) * n).sum(1).mean() < 0:
        f = f[:, ::-1]
        n = -n
    lm = np.stack([np.tile((np.arange(112) + .5) / 113, 150), np.repeat((np.arange(150) + .5) / 150, 112)], 1)
    fuv = lm[f].copy()
    w_ = (fuv[..., 0].max(1) - fuv[..., 0].min(1)) > .5
    fuv[w_, :, 0] = np.where(fuv[w_, :, 0] < .5, fuv[w_, :, 0] + 112 / 113, fuv[w_, :, 0])
    o = raw(nm, v, f, fuv, tm)
    T[nm] = dict(o=o, v=v, f=f, n=n, uv=uv, lm=lm, fuv=fuv, top=top, k=k)
# teeth: two arches of rounded crowns
en = material("enamel", col=(.74, .67, .56), rough=.16, coat=.5, sss=.001)
gum = material("gum", col=(.42, .10, .09), rough=.25)
teeth = []
ty = front + .0135
for sgn, z0, hh, ws in ((1, gap[0] + .0030, .0098, (8.6, 6.8, 7.6, 6.6)),):
    R_a = .0225 if sgn > 0 else .0185
    for sx in (-1, 1):
        s_ = 0.0
        for w_ in ws:
            c_ = s_ + w_ / 2000
            s_ += w_ / 1000
            th = c_ / R_a
            x_, y_ = R_a * math.sin(min(th, 1.45)), .031 * (1 - math.cos(min(th, 1.45)))
            teeth.append(lathe([(0, -hh * .5), (w_ / 2000 * .80, -hh * .47), (w_ / 2000 * .96, -hh * .30), (w_ / 2000, 0), (w_ / 2000 * .88, hh * .45), (0, hh * .6)], en, (0, 0, 0), 20))
            o = teeth[-1]
            o.matrix_world = Matrix.Translation((sx * x_, ty + y_, z0)) @ Euler((0, 0, sx * min(th, 1.45))).to_matrix().to_4x4() @ Matrix.Diagonal((1, .62, sgn * 1.0, 1))
    teeth.append(tube([(R_a * math.sin(t), ty + .0022 + .031 * (1 - math.cos(t)), z0 + sgn * .0078) for t in np.linspace(-1.12, 1.12, 30)], .0050, gum, 10))
teeth = join(teeth, "teeth")
teeth.data.transform(teeth.matrix_world)
teeth.matrix_world = Matrix(np.block([[Rt, (now[0] - Rt @ was[0])[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]).tolist())
teeth.data.transform(teeth.matrix_world)
teeth.matrix_world = Matrix.Identity(4)
_, front, cz = back([0, front, cz])
Ct = back(C)
bpy.context.view_layer.update()
# the station's ring light, even and near, with the room dim behind it
ring = lambda y, z, R, w_, pw: [panel_(y, z, R, w_, pw, a) for a in np.linspace(0, 2 * np.pi, 13)[:-1]]
glow = material("ring", col=(.9, .9, .9), rough=.6, emit=[26, 26, 26])
def panel_(y, z, R, w_, pw, a):
    o = sheet((R * math.cos(a), y, z + R * math.sin(a)), w_, w_ * .8, glow)
    aim(o, (0, front, cz))
    o.rotation_euler = (Vector((0, front, cz)) - Vector(o.location)).to_track_quat("Z", "Y").to_euler()
    return o
for o in ring(front - .30, cz + .02, .105, .042, 1):
    o.name = "ring"
sun_area((-.42, front - .30, cz + .62), (0, front, cz), .30, 9)
world((.75, .80, .9), .10)
hide = lambda n: [setattr(T[k]["o"], "hide_render", k != n) for k in T]
if "look" in sys.argv:
    res = []
    for nm in T:
        hide(nm)
        camera((0.03, front - .30, cz + .03), (0, front, cz - .012), 80)
        render(f"{out}/look_{nm}.png", 520, 420, 24)
    say("looked")
    sys.exit()
P = Pack(out)
hide("under")
P2 = light(head_o, sz(1024), int(48 * min(q, 1) + 6), "uv")
top2 = save_light(P2, f"{out}/head2.webp", 92)
hide("tongue")
Lt = {nm: light(o, sz(size), int(sp * min(q, 1) + 6), "uv") for nm, o, size, sp in (("head", head_o, 1024, 64), ("neck", neck_o, 512, 32))}
Lt["head"], Lt["neck"] = knit((Lt["head"], head_a), (Lt["neck"], neck_a))
for nm, o, ar, size, sp in (("head", head_o, head_a, 1024, 64), ("neck", neck_o, neck_a, 512, 32)):
    a = Lt[nm]
    P.mesh(nm, ar["v"], ar["n"], ar["idx"], ar["uv"], ar["uv"], [dict(mat=nm, start=0, count=int(ar["idx"].size))], None, kind="skin", sheet=nm, top=save_light(a, f"{out}/{nm}.webp", 92))
    say("lit", nm)
light_map(teeth, .01)
P.add(teeth, "teeth", kind="cloth", top=save_light(light(teeth, 512, int(48 * min(q, 1) + 6), margin=3), f"{out}/teeth.webp"))
P.mesh("mouth", mouth_a["v"], mouth_a["n"], mouth_a["idx"], mouth_a["uv"], None, None, None, kind="mouth")
for nm, t in T.items():
    hide(nm)
    a = light(t["o"], 384, int(96 * min(q, 1) + 8), "uv", 4)
    f = t["f"]
    morphs = {}
    if nm == "tongue":
        morphs = {"breath": back(hang_(tongue(swell=1)[0])) - t["v"], "blink": back(hang_(tongue(teeth=1)[0])) - t["v"]}
        morphs["speak"] = np.stack([np.zeros(len(t["v"])), .0012 * smooth(.012, -.03, t["v"][:, 1] - Ct[1]), .0016 * smooth(.012, -.03, t["v"][:, 1] - Ct[1])], 1)
    # the seam where the round closes needs its own column for the light sheet
    key = np.concatenate([f.reshape(-1, 1), np.round(t["fuv"].reshape(-1, 2) * 65535).astype(int)], 1)
    _, first, iv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    vi, g4 = f.reshape(-1)[first], iv.reshape(-1, 4)
    idx = np.concatenate([g4[:, [0, 1, 2]], g4[:, [0, 2, 3]]]).reshape(-1)
    uv = t["uv"][vi].copy()
    uv[:, 1] = np.where(t["top"][vi], uv[:, 1], uv[:, 1] + 2)      # the under side is told by v > 2
    P.mesh(nm, t["v"][vi], t["n"][vi], idx, uv, t["fuv"].reshape(-1, 2)[first], None, {k: d[vi] for k, d in morphs.items()}, kind="tongue", sheet=nm, top=save_light(a, f"{out}/{nm}.webp", 93))
    say("lit", nm)
hide("none")
a = panorama((0, front - .06, cz), 512, int(64 * min(q, 1) + 16), [head_o, neck_o, mouth_o, teeth])
sh_, sh9 = prefilter(a)
[x.update(sheet2="head2", top2=top2) for x in P.meshes if x["name"] == "head"]
P.save(who=who, env=dict(top=save_light(sh_, f"{out}/env.webp", 92, 30), at=[0, front - .06, cz], box=[[-1, front - 1, cz - 1], [1, front + 1, cz + 1]], sh=sh9.tolist()), mouth=dict(front=front, gap=gap, half=wide, tongue=Ct.tolist(), long=[float(path(0., k)[2] * 1000) for k in (False, True)]), skin=dict(head=os.path.basename(b1), neck=os.path.basename(b2)))
say("packed")
