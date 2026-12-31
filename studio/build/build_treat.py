"""The treatment room with Mr Tan face down, his back bare.   build_treat.py <out> [q=1] [room|look] [heat]
`heat` paints the two red patches of the reaction case on his back; `room` lights and packs the room instead of him."""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figure import *
from rooms import *
from bakery import *
from back import Back

out = sys.argv[1]
q = float(sys.argv[2]) if len(sys.argv) > 2 else 1
heat = "heat" in sys.argv
t0 = time.time()
say = lambda *a: print(f"[{time.time() - t0:5.0f}s]", *a, flush=True)
CACHE = os.environ.get("CACHE", "/tmp/cache")
os.makedirs(CACHE, exist_ok=True)
sz = lambda n: max(256, int(n * min(1, q)) // 64 * 64)
TOP = COUCH["top"]

reset()
F = Figure("tan", "prone", 1)
p = F.p
# ---- laid on the couch: the face in its hole, chest and thighs on the padding
nose = F.carry(p.F.nose)
F.shift = F.shift + L([0, COUCH["y0"] + .16 - nose[1] + .02, 0])
F.posed = to_b(F.q.apply()) + F.shift
bd = np.unique(p.f[p.part == 1])
b = F.posed[bd]
rest = p.rest[bd]
chest = b[(b[:, 1] < COUCH["y0"] + .75) & (b[:, 1] > COUCH["y0"] + .42) & (np.abs(b[:, 0]) < .14)]
F.shift = F.shift + L([0, 0, TOP - .012 - np.percentile(chest[:, 2], .5)])
F.posed = to_b(F.q.apply()) + F.shift
F.movements()
m = F.whole()
B = Back(F)
B.sculpt()
say("laid down", "belly low", round(float(np.percentile(F.posed[bd][:, 2], 1)), 3))
face = F.carry(p.F.nose)
# ---- painted skin
S1, S2 = sz(1024), sz(3072)
b1, b2 = f"{CACHE}/tan_head{S1}", f"{CACHE}/tan_back{S2}" + ("h" if heat else "")
if not os.path.exists(b1 + "_col.png"):
    p.paint_head(S1, b1)
if not os.path.exists(b2 + "_col.png"):
    at = lambda q3: m["rest"][cKDTree(m["v"]).query(q3)[1]]
    lo, up = B.skin["sp-L3"][0], B.skin["sp-T12"][0]
    # the mole the cases describe: a stable pigmented spot on the left flank
    more = dict(spots=[(at(B.skin["sp-L2"][0] + L([.105, .01, -.02])), .0032, 1.9)])
    kz = to_b(p.jo["lowerleg01.L"][0])
    ln = []
    for sx in (-1, 1):
        for dz, w_, dep in ((0, .0012, .0009), (.007, .0009, .0005), (-.009, .0009, .0004)):
            u_ = np.linspace(-.040, .040, 60)
            q_ = np.stack([sx * kz[0] + u_, np.full(60, kz[1] + .06), kz[2] + dz + .004 * np.cos(u_ * 40) + .0006 * np.sin(u_ * 500 + sx)], 1)
            leg = m["rest"][(np.abs(m["rest"][:, 2] - kz[2]) < .03) & (m["rest"][:, 1] > kz[1])]
            _, i_ = cKDTree(leg[:, [0, 2]]).query(q_[:, [0, 2]])
            q_[:, 1] = np.convolve(np.pad(leg[i_, 1], 5, "edge"), np.ones(11) / 11, "valid")
            ln.append((q_, w_, dep))
    hz = to_b(p.jo["upperleg01.L"][0])[2]
    more["lines"] = ln
    more["bands"] = [((0, 0, hz + .085), .012, .10, (0, 0, 1))]
    if heat:
        more["red"] = [(at(lo + L([-.055, 0, 0])), .025, .55), (at(lo + L([-.045, .066, 0])), .025, .50)]
    p.paint_body(S2, b2, (1, 2, 3), **more)
say("painted")
O = Outfit.__new__(Outfit)
O.p = p
mm = p.refined([1, 2, 3], 1, F.posed, np.concatenate([p.rest, p.ex], 1))
O.v, O.f, O.uv, O.part = mm["v"], mm["f"], mm["uv"], mm["part"]
O.rest, O.arm = mm["extra"][:, :3], mm["extra"][:, 3 + p.names.index("arm")]
O.n = normals(O.v, tris(O.f, O.uv)[0])
O.J = {k: (to_b(a), to_b(b)) for k, (a, b) in p.jo.items()}
c1 = f"{CACHE}/tan_shorts.npz"
if not os.path.exists(c1):
    s, f, uv = shorts(O)
    np.savez(c1, s=s, f=f, uv=uv)
Z = np.load(c1)
say("dressed")
kd = cKDTree(m["v"][:, :2])
def low(x, y):
    i = kd.query_ball_point((x, y), .012)
    return float(m["v"][i, 2].min()) if i else 9.0
belly = float(B.skin["sp-L2"][0][1] - .02)
G = treatment((0, face[1] + .012), low, belly)
objs = {g: join(o, g) for g, o in G.items()}
sh = raw("cloth", Z["s"], Z["f"], Z["uv"], material("shorts", "linen", (.20, .27, .38), sheen=.25))
a = sh.modifiers.new("s", "SOLIDIFY")
a.thickness, a.offset = .0014, 1
a = sh.modifiers.new("u", "SUBSURF")
a.levels = a.render_levels = 1
cloth = join([sh], "cloth")
hm, bm_ = skin_material("skin_head", b1), skin_material("skin_body", b2)
part = m["part"]
hd = np.isin(part, [0, 5])
head_o, head_a = F.cut(hd, "head", hm)
r = m["rest"][m["f"]].mean(1)
hip, kz = O.J["upperleg01.L"][0][2], O.J["lowerleg01.L"][0][2]
under = (part == 1) & (r[:, 2] < hip - .10) & (r[:, 2] > kz + .24) & (m["mask"][m["f"], p.names.index("arm")].mean(1) < .1)
body_o, body_a = F.cut(np.isin(part, [1, 2, 3]) & ~under, "body", bm_)
st = p.strands()
hc = p.o["hair_colour"]
nm, S, w = [x for x in st if x[0] == "hair"][0]
S = F.carry(S)
hair_o = curves("hair", S, w * 1.3, hc)
say("built", len(body_a["v"]))
if "look" in sys.argv:
    for k, (a_, n_) in B.points.items():
        box(tuple(a_), (.004, .004, .004), material("mk", col=(.8, .02, .02)), 0)
    camera((-.75, .25, 1.75), (.03, -.18, .78), 34)
    render(out + "/look.png", 780, 560, 20)
    say("looked")
    sys.exit()
if "room" in sys.argv:
    R = Pack(out + "/../treat")
    for g, size, sp in (("room", 1536, 40), ("furniture", 2048, 40), ("couch", 1536, 48)):
        o = objs[g]
        light_map(o)
        a = light(o, sz(size), int(sp * min(q, 1) + 4), margin=4)
        R.add(o, g, kind="static", top=save_light(a, f"{R.out}/{g}.webp"))
        say("lit", g)
    eye = B.skin["sp-L2"][0] + L([0, 0, .25])
    a = panorama(eye, 512, int(128 * min(q, 1) + 16))
    sh_, sh9 = prefilter(a)
    R.save(env=dict(top=save_light(sh_, f"{R.out}/env.webp", 92, 14), at=eye.tolist(), box=[[-2.1, -2.3, 0], [2.3, 2.3, 2.7]], sh=sh9.tolist()))
    say("room packed")
    sys.exit()
P = Pack(out)
light_map(cloth, .006, 80)
P.add(cloth, None, vl=at_corners(cloth, light(cloth, sz(640), int(40 * min(q, 1) + 4), margin=4)), kind="cloth")
say("lit cloth")
Lt = {n_: light(o, sz(size), int(sp * min(q, 1) + 6), "uv") for n_, o, size, sp in (("body", body_o, 1536, 64), ("head", head_o, 512, 48))}
Lt["head"], Lt["body"] = knit((Lt["head"], head_a), (Lt["body"], body_a))
for nm2, o, ar, size, sp in (("body", body_o, body_a, 1536, 64), ("head", head_o, head_a, 512, 48)):
    a = Lt[nm2]
    P.mesh(nm2, ar["v"], ar["n"], ar["idx"], ar["uv"], ar["uv"], [dict(mat=nm2, start=0, count=int(ar["idx"].size))], ar["d"], kind="skin", sheet=nm2, top=save_light(a, f"{out}/{nm2}.webp", 92))
    say("lit", nm2)
# hair: lit by a shell off the scalp
hair_o.hide_render = head_o.hide_render = True
shv = m["v"] + m["n"] * .012
f0 = m["f"][hd]
u0, i0 = np.unique(f0, return_inverse=True)
shell_o = raw("shell", shv[u0], i0.reshape(-1, 4), m["uv"][hd], material("shell", col=(.8, .8, .8), rough=1))
a = light(shell_o, 256, int(48 * min(q, 1) + 8), "uv", 8)
_, i = cKDTree(shv[f0].mean(1)).query(S[:, S.shape[1] // 2])
uvc = m["uv"][hd].mean(1)
x, y = (uvc[i, 0] * 255).astype(int), ((1 - uvc[i, 1]) * 255).astype(int)
c = a[y.clip(0, 255), x.clip(0, 255)]
o_ = np.random.default_rng(1).permutation(len(S))
S, c = S[o_], c[o_]
lo, hi = S.reshape(-1, 3).min(0), S.reshape(-1, 3).max(0)
q4 = np.zeros((S.shape[0], S.shape[1], 4), np.uint16)
q4[..., :3] = np.round((S - lo) / (hi - lo) * 65535)
ct = float(np.percentile(c, 99.5))
hair = dict(hair=dict(n=len(S), k=S.shape[1], width=w, lo=lo.tolist(), ext=(hi - lo).tolist(), pts=P.put(q4), light=P.put((np.sqrt(np.clip(c / ct, 0, 1)) * 255).astype(np.uint8)), top=ct, colour=list(hc), grey=p.o["grey"]))
ht = cKDTree(shv[f0].mean(1))
cv_, cn_, ct_ = p.hair_cap()
cu = ht.query(F.carry(cv_))[1]
cv2 = F.carry(cv_)
cn2 = np.zeros_like(cv2)
fn_ = np.cross(cv2[ct_[:, 1]] - cv2[ct_[:, 0]], cv2[ct_[:, 2]] - cv2[ct_[:, 0]])
for k_ in range(3):
    np.add.at(cn2, ct_[:, k_], fn_)
cn2 /= np.linalg.norm(cn2, axis=1, keepdims=True) + 1e-12
cl_ = a[((1 - uvc[cu, 1]) * 255).astype(int).clip(0, 255), (uvc[cu, 0] * 255).astype(int).clip(0, 255)]
P.mats["hair_cap"] = dict(tint=[float(x) * .8 for x in hc], rough=.8)
P.mesh("hair_cap", cv2, cn2, ct_.reshape(-1), None, None, [dict(mat="hair_cap", start=0, count=int(ct_.size))], vl=cl_ * .5, kind="cap")
# ---- what lies beneath, unlit: drawn only when the learner looks through the skin
for n, (v, f) in B.parts.items():
    pv = B.posed[n]
    fn = np.cross(pv[f[:, 1]] - pv[f[:, 0]], pv[f[:, 2]] - pv[f[:, 0]])
    vn = np.zeros_like(pv)
    for k in range(3):
        np.add.at(vn, f[:, k], fn)
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
    P.mesh(n, pv, vn, f.reshape(-1).astype(int), kind="deep", groups=[dict(mat="kidney" if n.startswith("kidney") else "bone", start=0, count=int(f.size))])
P.mats["bone"], P.mats["kidney"] = dict(tint=[.72, .64, .48], rough=.5), dict(tint=[.32, .07, .05], rough=.3)
marks = {k: dict(at=a_.tolist(), n=n_.tolist(), deep=B.deep[k].tolist()) for k, (a_, n_) in B.skin.items()}
points = {k: dict(at=a_.tolist(), n=n_.tolist()) for k, (a_, n_) in B.points.items()}
kid = {s: B.posed["kidney." + s] for s in "LR"}
n = P.save(who="tan", hair=hair, marks=marks, points=points, cun=B.cun, fitted=p.fitted, skin=dict(head=os.path.basename(b1), body=os.path.basename(b2)))
say("packed", n)
