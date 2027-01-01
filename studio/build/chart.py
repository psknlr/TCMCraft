"""The point chart on the treatment room wall, drawn from the same measured back the learner needles.
   chart.py <assets/treat-tan> <out.png>"""
import gzip, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from prints import F, KAI, centred, old_paper
src, out = sys.argv[1:3]
js, raw = json.load(open(src + "/scene.json")), gzip.open(src + "/scene.bin.gz").read()
W, H, S = 900, 1300, 780
def mesh(m):
    q = np.frombuffer(raw, np.uint16, m["nv"] * 4, m["pos"]).reshape(-1, 4)[:, :3] / 65535 * m["ext"] + m["lo"]
    n = np.frombuffer(raw, np.int8, m["nv"] * 4, m["nor"]).reshape(-1, 4)[:, :3] / 127
    return q, n, np.frombuffer(raw, np.uint32 if m["wide"] else np.uint16, m["ni"], m["idx"]).reshape(-1, 3)
pt = js["points"]
mid = (np.array(pt["BL23.L"]["at"]) + pt["BL23.R"]["at"]) / 2
to = lambda p: np.stack([W / 2 + (p[..., 0] - mid[0]) * S, H * .47 + (p[..., 1] - mid[1]) * S], -1)
Z, G = np.full((H, W), -9.), np.zeros((H, W))
for m in js["meshes"]:
    if m["kind"] not in ("skin", "cloth"):
        continue
    v, n, f = mesh(m)
    r = np.random.default_rng(1)
    f = f[(n[f].mean(1)[:, 2] > 0)]
    b = r.dirichlet((1, 1, 1), (len(f), 110))
    c, h, u = to(np.einsum("nsk,nkc->nsc", b, v[f])).reshape(-1, 2), np.einsum("nsk,nk->ns", b, v[f][..., 2]).ravel(), np.einsum("nsk,nk->ns", b, n[f][..., 2]).ravel()
    i = np.round(c).astype(int)
    ok = (i[:, 0] >= 0) & (i[:, 0] < W) & (i[:, 1] >= 0) & (i[:, 1] < H)
    i, h, u = i[ok], h[ok], u[ok].clip(0, 1)
    o = np.argsort(h)
    i, h, u = i[o], h[o], u[o]
    z = np.full((H, W), -9.)
    g = np.zeros((H, W))
    z[i[:, 1], i[:, 0]], g[i[:, 1], i[:, 0]] = h, (.35 + .65 * u ** .8) * (1 if m["kind"] == "skin" else .62)
    k = z > Z
    Z[k], G[k] = z[k], g[k]
a = np.asarray(Image.fromarray((G * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0))) / 255.
paper = np.asarray(old_paper(W, H, (240, 234, 216), 4)).astype(float)
k = np.asarray(Image.fromarray(((Z > -5) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4)))[..., None] / 255.
im = Image.fromarray((paper * (1 - k) + k * (np.array([222, 190, 160]) * (.25 + .75 * a[..., None]) + 6)).clip(0, 255).astype(np.uint8))
d = ImageDraw.Draw(im)
P = {n: to(np.array(q["at"])) for n, q in pt.items()}
for s in "LR":
    x = [P[n + "." + s] for n in ("BL23", "BL25")]
    top = x[0] + (x[0] - x[1]) * 4.2
    d.line([tuple(top), tuple(x[0]), tuple(x[1]), tuple(x[1] + (x[1] - x[0]) * .7)], fill=(60, 84, 128), width=3)
ZH = {"BL23": "肾俞", "BL25": "大肠俞", "BL40": "委中", "GB30": "环跳"}
for n, q in P.items():
    b, s = n.split(".")
    if not (0 < q[1] < H - 40):
        continue
    d.ellipse((q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8), fill=(176, 34, 28), outline=(255, 240, 225), width=2)
    side = 1 if q[0] > W / 2 else -1
    e = (W / 2 + side * 352, q[1] + (22 if b == "BL25" else -22 if b == "BL23" else 0))
    d.line([(q[0] + side * 10, q[1]), (e[0] - side * 72, e[1])], fill=(90, 70, 60), width=2)
    centred(d, (e[0], e[1] - 17), ZH[b], F(KAI, 42), (36, 28, 24))
    centred(d, (e[0], e[1] + 20), b, F(KAI, 28), (110, 60, 50))
centred(d, (W / 2, 62), "腰背部取穴图", F(KAI, 64), (32, 26, 22))
centred(d, (W / 2, H - 34), "Teaching chart: synthetic, not reviewed by a clinician", F(KAI, 24), (96, 84, 74))
im.save(out)
