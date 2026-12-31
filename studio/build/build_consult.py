"""The consulting room and one patient at the desk.   build_consult.py <who> <out> [q=1] [room]
q scales sheet sizes and samples; `room` also lights and packs the room itself (once is enough)."""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figure import *
from rooms import *
from bakery import *

who, out = sys.argv[1], sys.argv[2]
q = float(sys.argv[3]) if len(sys.argv) > 3 else 1
t0 = time.time()
say = lambda *a: print(f"[{time.time() - t0:5.0f}s]", *a, flush=True)
CACHE = os.environ.get("CACHE", "/tmp/cache")
os.makedirs(CACHE, exist_ok=True)
sz = lambda n: max(256, int(n * min(1, q)) // 64 * 64)
WRIST = (-.12, -.44, .806)

reset()
F = Figure(who, "seated", 2, wrist=WRIST)
F.movements()
m = F.whole()
p = F.p
say("figure", len(m["v"]))
# ---- painted skin
S1, S2 = sz(2048), sz(2048)
b1, b2 = f"{CACHE}/{who}_head{S1}", f"{CACHE}/{who}_body{S2}"
if not os.path.exists(b1 + "_col.png"):
    p.paint_head(S1, b1)
if not os.path.exists(b2 + "_col.png"):
    p.paint_body(S2, b2, (1, 2, 3))
say("painted")
# ---- clothes
c1 = f"{CACHE}/{who}_cloth.npz"
O = Outfit.__new__(Outfit)
O.p = p
mm = p.refined([1, 2, 3], 1, F.posed, np.concatenate([p.rest, p.ex], 1))
O.v, O.f, O.uv, O.part = mm["v"], mm["f"], mm["uv"], mm["part"]
O.rest, O.arm = mm["extra"][:, :3], mm["extra"][:, 3 + p.names.index("arm")]
O.n = normals(O.v, tris(O.f, O.uv)[0])
O.J = {k: (to_b(a), to_b(b)) for k, (a, b) in p.jo.items()}
if not os.path.exists(c1):
    if p.o["sex"] == "female":       # a lined front hides what the body model has under it
        ok_ = (O.arm < .2) & (np.abs(O.rest[:, 0]) < .22)
        w_ = smooth(O.J["neck01"][0][2] - .06, O.J["neck01"][0][2] - .11, O.rest[:, 2]) * smooth(O.J["upperleg01.L"][0][2] - .02, O.J["upperleg01.L"][0][2] + .04, O.rest[:, 2]) * ok_ * (O.rest[:, 1] < O.J["upperarm01.L"][0][1] + .02)
        for _ in range(2):
            O.v = fill_out(O.v, O.f, w_, .020, ok_)
        O.n = normals(O.v, tris(O.f, O.uv)[0])
    s, f, nk, rs = shirt(O, frames=40, sleeve=.60 if p.o["sex"] == "male" else .50)
    cv, cf = collar(O, nk)
    t, tf = trousers(O, frames=18)
    d_, i_ = cKDTree(O.v).query(s, k=4)          # and nowhere under the skin
    q_ = ((s[:, None] - O.v[i_]) * O.n[i_]).sum(-1).min(1)
    s = s + O.n[i_].mean(1) * (np.maximum(.0035 - q_, 0) * (d_[:, 0] < .03))[:, None]
    if p.o["sex"] == "female":       # the garment's corners crowd where the body's do: even out what they crumpled
        w_ = smooth(.165, .145, np.abs(s[:, 0])) * smooth(s[:, 2].max() - .05, s[:, 2].max() - .10, s[:, 2]) * smooth(s[:, 2].min() + .012, s[:, 2].min() + .03, s[:, 2])
        for r_ in (.012, .014, .014):
            s = unfold(s, f, rs, w_, r_)
    w_ = smooth(.170, .135, np.abs(s[:, 0])) * smooth(s[:, 2].max() - .06, s[:, 2].max() - .12, s[:, 2]) * smooth(s[:, 2].min() + .015, s[:, 2].min() + .05, s[:, 2])
    s = ease(s, w_, .016 if p.o["sex"] == "female" else .012)
    np.savez(c1, s=s, f=f, rs=rs, cv=cv, cf=cf, t=t, tf=tf)
if "cloth" in sys.argv:
    sys.exit()
Z = np.load(c1)
say("dressed")
G, k = consult(dict(wrist=WRIST, belly=-.16, seat=.45))
objs = {g: join(o, g) for g, o in G.items()}
lamps_ = [o for o in bpy.data.objects if o.type == "LIGHT"]
tint = SHIRT[who]
shirtm = tile("polo", tint) if tint != (1, 1, 1) else "polo"
sv, bands = hems(Z["s"], Z["f"], skip=[int(np.argmax([Z["s"][l][:, 2].mean() for l in loops(Z["f"])]))])
garments = [hang("shirt", sv, Z["f"], "polo", 0), hang("collar", Z["cv"], Z["cf"], "polo", .0032), hang("trousers", Z["t"], Z["tf"], "drill", 0, 0)]
if shirtm != "polo":
    for g in garments[:2]:
        g.data.materials.clear()
        g.data.materials.append(shirtm)
pv, pf, bts = placket(Z["s"], float(Z["cv"][:, 2].min()) + .030)
for bv, bf in bands:
    garments.append(K.raw("hem", bv, bf, cloth_uv(bv, bf, K.SIZE["polo"]), shirtm if not isinstance(shirtm, str) else tile("polo")))
garments.append(K.raw("placket", pv, pf, cloth_uv(pv, pf, K.SIZE["polo"]), shirtm if not isinstance(shirtm, str) else tile("polo")))
# seams and stitching
strips, rows = sewn(O, sv, Z["f"], Z["rs"])
for bv, bf in strips:
    garments.append(K.raw("seam", bv, bf, cloth_uv(bv, bf, K.SIZE["polo"]), shirtm if not isinstance(shirtm, str) else tile("polo")))
def edge_row(V, m, r, r2, up, closed):
    """A stitched line on a strip made of rows of m points: between two of its rows, standing off along their normal."""
    a, b = V[r * m:(r + 1) * m], V[r2 * m:(r2 + 1) * m]
    c = a * .5 + b * .5
    t_ = np.roll(c, -1, 0) - np.roll(c, 1, 0)
    if not closed:
        t_[0], t_[-1] = c[1] - c[0], c[-1] - c[-2]
    n_ = np.cross(t_, b - a)
    n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
    if (n_ * (up(c))).sum() < 0:
        n_ = -n_
    if closed:
        c, n_ = np.concatenate([c, c[:1]]), np.concatenate([n_, n_[:1]])
    return c + n_ * .0001, n_
away = lambda c: c - c.mean(0)
for bv, bf in bands:                 # hems: two rows
    k_ = len(bv) // 6
    rows += [edge_row(bv, k_, 3, 4, away, True)]
cv_n = len(Z["cv"]) // 9
rows += [edge_row(Z["cv"] + 0, cv_n, 7, 8, lambda c: c - np.array([0, c[:, 1].mean() + .03, c[:, 2].mean() - .05]), False)]
rows[-1] = (rows[-1][0] * 1 + rows[-1][1] * .0033, rows[-1][1])
for k_ in (1, 3):                    # down both edges of the button strip
    pl = pv[k_::5] * .8 + pv[2::5] * .2
    rows.append((pl + [0, -.0003, 0], np.tile([0, -1.0, 0], (len(pl), 1))))
threads = [stitches(even(c_, .003, 0), np.stack([np.interp(np.linspace(0, 1, len(even(c_, .003, 0))), np.linspace(0, 1, len(n_)), n_[:, k]) for k in range(3)], 1)) for c_, n_ in rows if len(c_) > 3]
btn = material("button", col=(.62, .66, .70), rough=.22, coat=.4)
garments += [lathe([(0, .0002), (.0030, .0004), (.0042, .0012), (.0050, .0014), (.0054, .0006), (.0052, 0), (0, 0)], btn, b_, 24, rot=(90, 0, 0)) for b_ in bts]
cloth = join(garments, "cloth")
hm, bm_ = skin_material("skin_head", b1), skin_material("skin_body", b2)
mouth = material("mouth", col=(.30, .05, .045), rough=.25)
r = m["rest"][m["f"]].mean(1)
part = m["part"]
head_o, head_a = F.cut(np.isin(part, [0, 5]), "head", hm)
mouth_o, mouth_a = F.cut(part == 4, "mouth", mouth)
# bare skin that shows: forearms, hands, neck
J, _, sl, arm, hip, neck = regions(type("o", (), dict(J=O.J, rest=m["rest"], f=m["f"], arm=m["mask"][:, p.names.index("arm")]))())
show = (part == 2) | ((part == 1) & ((arm & (sl > .42)) | (~arm & (r[:, 2] > neck[2] - .045) & (np.abs(r[:, 0]) < .13))))
body_o, body_a = F.cut(show, "body", bm_)
# ---- hair, eyes, glasses
st = p.strands()
hc = p.o["hair_colour"]
hairs, H3 = [], {}
for nm, S, w in st:
    S = F.carry(S) if nm != "arm" else carry_skin(F, S)
    H3[nm] = (S, w)
    hairs.append(curves(nm, S, w * 1.3, hc if nm != "lash" else (.004, .003, .003)))
eyes = []
sclera = material("eyeball", col=(.74, .70, .67), rough=.1, sss=.0015)
for s in "LR":
    e = F.carry(p.F.eye[s])
    o = lathe([(.0159 * math.sin(a), -.0159 * math.cos(a)) for a in np.linspace(0, math.pi, 33)], sclera, tuple(e), 48, rot=(90, 0, 0), name="eye" + s)
    eyes.append(o)
if p.o["glasses"]:
    g = join(glasses(p.F), "glasses")
    n = len(g.data.vertices)
    co = np.zeros(n * 3, np.float32)
    g.data.vertices.foreach_get("co", co)
    g.data.vertices.foreach_set("co", F.carry(co.reshape(-1, 3)).astype(np.float32).reshape(-1))
    g.data.update()
say("room and patient together", len(bpy.data.objects))

P = Pack(out)
hp = F.carry(p.F.nose) + L([0, .06, 0])
if "look" in sys.argv:
    camera((.16, hp[1] - 1.05, hp[2] + .06), (-.02, hp[1] + .1, hp[2] - .16), 34)
    render(out + "/look.png", 760, 560, 24)
    say("looked")
    sys.exit()
if "room" in sys.argv:
    R = Pack(out + "/../consult")
    for nm, size, sp in (("room", 1536, 40), ("furniture", 2048, 40), ("desk", 1536, 48)):
        o = objs[nm]
        light_map(o)
        a = light(o, sz(size), int(sp * min(q, 1) + 4), margin=4)
        top = save_light(a, f"{R.out}/{nm}.webp")
        R.add(o, nm, kind="static", top=top)
        say("lit", nm, round(top, 2))
    hide = [head_o, body_o, mouth_o, cloth] + hairs + eyes + ([bpy.data.objects["glasses"]] if p.o["glasses"] else [])
    a = panorama((0, hp[1] - .12, hp[2]), 512, int(128 * min(q, 1) + 16), hide)
    sh_, sh = prefilter(a)
    top = save_light(sh_, f"{R.out}/env.webp", 92, 14)
    R.save(env=dict(top=top, at=[0, float(hp[1] - .12), float(hp[2])], box=[[-2.0, -2.2, 0], [1.9, 2.35, 2.7]], sh=sh.tolist()), desk=k)
    say("room packed")
    sys.exit()
light_map(cloth, .006, 80)
a = light(cloth, sz(1024), int(48 * min(q, 1) + 4), margin=4)
cl0 = at_corners(cloth, a)
P.add(cloth, None, vl=cl0, kind="cloth")
co0 = np.zeros(len(cloth.data.vertices) * 3, np.float32)
cloth.data.vertices.foreach_get("co", co0)
tv, tn, tt, b0 = [], [], [], 0
for v_, n_, t_ in threads:
    tv.append(v_), tn.append(n_), tt.append(t_ + b0)
    b0 += len(v_)
tv, tn, tt = np.concatenate(tv), np.concatenate(tn), np.concatenate(tt)
d_, i_ = cKDTree(co0.reshape(-1, 3)).query(tv, k=3)
P.mats["thread"] = dict(tint=THREAD[who], rough=.55, sheen=.2)
P.mesh("thread", tv, tn, tt.reshape(-1), None, None, [dict(mat="thread", start=0, count=int(tt.size))], vl=cl0[i_].mean(1) * 1.05, kind="cloth")
say("stitches", len(tt))
say("lit clothes")
Lt = {nm: light(o, sz(size), int(sp * min(q, 1) + 6), "uv") for nm, o, size, sp in (("head", head_o, 1024, 72), ("body", body_o, 1024, 56))}
Lt["head"], Lt["body"] = knit((Lt["head"], head_a), (Lt["body"], body_a))
for nm, o, ar, size, sp in (("head", head_o, head_a, 1024, 72), ("body", body_o, body_a, 1024, 56)):
    a = Lt[nm]
    P.mesh(nm, ar["v"], ar["n"], ar["idx"], ar["uv"], ar["uv"], [dict(mat=nm, start=0, count=int(ar["idx"].size))], ar["d"], kind="skin", sheet=nm, top=save_light(a, f"{out}/{nm}.webp", 92))
    say("lit", nm)
P.mesh("mouth", mouth_a["v"], mouth_a["n"], mouth_a["idx"], mouth_a["uv"], None, None, mouth_a["d"], kind="mouth")
# the light in the hair: what falls on a shell a finger's breadth off the scalp, with the hair itself out of the way
for h in hairs:
    h.hide_render = True
k0 = np.isin(part, [0, 5])
shv = m["v"] + m["n"] * .012
f0 = m["f"][k0]
u0, i0 = np.unique(f0, return_inverse=True)
shell_o = raw("shell", shv[u0], i0.reshape(-1, 4), m["uv"][k0], material("shell", col=(.8, .8, .8), rough=1))
head_o.hide_render = True
a = light(shell_o, 256, int(48 * min(q, 1) + 8), "uv", 8)
ht = cKDTree(shv[f0].mean(1))
uvc = m["uv"][k0].mean(1)
hl = {}
for nm, (S, w) in H3.items():
    _, i = ht.query(S[:, S.shape[1] // 2])
    if nm == "arm":
        lo_, hi_ = S.reshape(-1, 3).min(0), S.reshape(-1, 3).max(0)
        q4 = np.zeros((S.shape[0], S.shape[1], 4), np.uint16)
        q4[..., :3] = np.round((S - lo_) / (hi_ - lo_) * 65535)
        hl[nm] = dict(n=len(S), k=S.shape[1], width=w, lo=lo_.tolist(), ext=(hi_ - lo_).tolist(), pts=P.put(q4), light=P.put(np.full((len(S), 3), 200, np.uint8)), top=.6, colour=list(hc), grey=0)
        continue
    x, y = (uvc[i, 0] * 255).astype(int), ((1 - uvc[i, 1]) * 255).astype(int)
    c = a[y.clip(0, 255), x.clip(0, 255)]
    o = np.random.default_rng(1).permutation(len(S)) if nm == "hair" else np.arange(len(S))
    S, c = S[o], c[o]
    lo, hi = S.reshape(-1, 3).min(0), S.reshape(-1, 3).max(0)
    q4 = np.zeros((S.shape[0], S.shape[1], 4), np.uint16)
    q4[..., :3] = np.round((S - lo) / (hi - lo) * 65535)
    ct = float(np.percentile(c, 99.5))
    hl[nm] = dict(n=len(S), k=S.shape[1], width=w, lo=lo.tolist(), ext=(hi - lo).tolist(), pts=P.put(q4), light=P.put((np.sqrt(np.clip(c / ct, 0, 1)) * 255).astype(np.uint8)), top=ct,
                  colour=list(hc if nm != "lash" else (.004, .003, .003)), grey=p.o["grey"] if nm != "lash" else 0)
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
say("hair lit")
if p.o["glasses"]:
    P.add(bpy.data.objects["glasses"], kind="metal")
    lv, lt = lenses(p.F)
    lv = F.carry(lv)
    ln_ = np.zeros_like(lv)
    fn_ = np.cross(lv[lt[:, 1]] - lv[lt[:, 0]], lv[lt[:, 2]] - lv[lt[:, 0]])
    for k_ in range(3):
        np.add.at(ln_, lt[:, k_], fn_)
    ln_ /= np.linalg.norm(ln_, axis=1, keepdims=True) + 1e-12
    P.mesh("lenses", lv, ln_, lt.reshape(-1), kind="glass", groups=[dict(mat="lens", start=0, count=int(lt.size))])
eye = [dict(at=F.carry(p.F.eye[s]).tolist(), r=.0159) for s in "LR"]
mk = {n: F.carry(getattr(p.F, n)).tolist() for n in ("nose", "mouth")}
for s in ("wrist.R", "lowerarm01.R", "finger2-1.R", "finger5-1.R", "neck01", "head"):
    mk[s] = F.at(s).tolist()
n = P.save(who=who, hair=hl, eyes=eye, marks=mk, fitted=p.fitted, skin=dict(head=os.path.basename(b1), body=os.path.basename(b2)))
say("packed", n)
