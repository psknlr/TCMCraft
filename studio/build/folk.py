"""The three patients of the seven cases: build, face, skin, hair and clothes. Fictional people."""
from paint import *
import hair as H
from scipy.spatial import cKDTree
from hair import unit

WHO = {
    "tan": dict(sex="male", age=52, height=170, weight=78, muscle=0.30,
        face={"head/head-scale-horiz-incr": .32, "eyes/@eye-trans-out": .25, "measure/measure-shoulder-dist-decr": .60, "measure/measure-upperarm-circ-decr": .60, "eyes/@eye-height1-incr": .4, "nose/nose-width2-incr": .35, "nose/nose-volume-incr": .2, "chin/chin-width-incr": .35, "chin/chin-bones-incr": .2, "eyes/@eye-epicanthus-in": .3, "eyes/@eye-bag-incr": .35, "eyes/@eye-height2-incr": .25, "cheek/@cheek-volume-incr": .15,
              "neck/neck-double-incr": .4, "ears/@ear-scale-decr": .2, "head/head-square": .45, "head/head-fat-incr": .1, "mouth/mouth-angles-down": .25, "mouth/mouth-upperlip-volume-decr": .5, "mouth/mouth-lowerlip-volume-decr": .4, "mouth/mouth-scale-horiz-incr": .25,
              "mouth/mouth-laugh-lines-in": .3, "eyebrows/eyebrows-trans-down": .2, "expression/units/asian/mouth-open": -.06},
        skin=dict(tone=1.12, age=.72, beard=.75, seed=3, ruddy=.8, blood=.25, sun=.4, lipblood=.60),
        hair=dict(kind="man", n=38000, seed=5, long=.036, recede=.002), hair_colour=(.012, .010, .009), grey=.09, brow=1.05, glasses=True),
    "lim": dict(sex="female", age=47, height=158, weight=52, muscle=0.42,
        face={"eyes/@eye-trans-out": .45, "measure/measure-shoulder-dist-decr": .55, "measure/measure-bust-circ-decr": .35, "measure/measure-upperarm-circ-decr": .40, "eyes/@eye-height1-incr": .35, "eyes/@eye-height2-incr": .20, "eyebrows/eyebrows-trans-up": .20, "mouth/mouth-upperlip-volume-incr": .12, "mouth/mouth-lowerlip-volume-incr": .25, "nose/nose-point-width-decr": .25, "eyes/@eye-epicanthus-in": .1, "cheek/@cheek-bones-incr": .35, "cheek/@cheek-inner-decr": .25, "nose/nose-volume-decr": .45, "nose/nose-width3-decr": .35, "nose/nose-scale-vert-incr": .15, "chin/chin-triangle": .55, "chin/chin-width-decr": .3, "head/head-oval": .8, "head/head-scale-horiz-decr": .05,
              "mouth/mouth-angles-down": .05, "mouth/mouth-scale-horiz-decr": .1, "eyes/@eye-scale-incr": .3, "eyes/@eye-eyefold-angle-up": .2, "neck/neck-scale-horiz-decr": .3, "expression/units/asian/mouth-open": -.05},
        skin=dict(tone=.80, age=.42, beard=0, seed=11, ruddy=.45, blood=.15, bags=.42, sun=.2, lipblood=.62),
        hair=dict(kind="tied", n=40000, seed=9), hair_colour=(.014, .010, .008), grey=.05, brow=.72, glasses=False),
    "ong": dict(sex="male", age=63, height=168, weight=68, muscle=0.36,
        face={"eyes/@eye-trans-out": .35, "measure/measure-shoulder-dist-decr": .6, "measure/measure-upperarm-circ-decr": .65, "eyes/@eye-height1-incr": .6, "nose/nose-hump-incr": .45, "nose/nose-width3-incr": .3, "nose/nose-scale-vert-incr": .3, "nose/nose-point-down": .3, "cheek/@cheek-inner-decr": .7, "cheek/@cheek-volume-decr": .5, "cheek/@cheek-bones-incr": .4, "ears/@ear-lobe-incr": .6, "ears/@ear-scale-incr": .2,
              "head/head-rectangular": .7, "head/head-scale-horiz-incr": .30, "head/head-age-incr": .3, "eyes/@eye-eyefold-angle-down": .7, "eyes/@eye-bag-incr": .5, "eyes/@eye-height2-incr": .10, "chin/chin-height-incr": .25, "mouth/mouth-laugh-lines-in": .6,
              "mouth/mouth-upperlip-volume-decr": .6, "mouth/mouth-angles-down": .15, "expression/units/asian/mouth-open": -.06},
        skin=dict(tone=1.30, age=1.0, beard=.6, seed=21, ruddy=.7, blood=.24, bags=.35, sun=.45, lipblood=.56),
        hair=dict(kind="man", n=22000, seed=15, long=.028, recede=.008, thin=.72), hair_colour=(.013, .012, .011), grey=.55, brow=.95, glasses=False),
}

# the learner's own hands, in a white coat: no face is ever made for them
WHO["you"] = dict(sex="male", age=34, height=172, weight=66, muscle=.45, face={}, skin=dict(tone=.92, age=.3, beard=0, seed=31, ruddy=.5, blood=.24, sun=.15), hair=dict(kind="man", n=10, seed=1), hair_colour=(.01, .01, .01), grey=0, brow=1, glasses=False)


def lash_edges(v, jo):
    """The lid margins and the way the lashes leave them, from the base mesh's own lash strips."""
    b = base()
    up, low = [], []
    for s, S in (("l", "L"), ("r", "R")):
        c = jo[f"eye.{S}"][0]
        for grp, store in (("2", up), ("1", low)):
            f = b["f"][group_faces(f"helper-{s}-eyelashes-{grp}")]
            P, D = [], []
            for q in f:
                p = v[q]
                o = np.argsort(np.linalg.norm(p - c, axis=1))
                for k in (0, 1):
                    a = p[o[k]]
                    t = p[o[2:]][np.linalg.norm(p[o[2:]] - a, axis=1).argmin()]
                    P.append(a)
                    D.append(t - a)
            P, D = L(P), L(D)
            i = np.argsort(P[:, 0])
            store.append((to_b(P[i]), to_b(D[i])))
    return up, low


class Person:
    def __init__(self, name, layout="whole"):
        self.name, self.o = name, WHO[name]
        o = self.o
        self.dm, self.fitted = fit(o["sex"], o["age"], o["height"], o["weight"], o["muscle"], o["face"])
        self.jo = joints(self.dm)
        self.F = Face(self.dm, self.jo)
        self.f, self.uv, self.part = charts(self.dm, layout)
        mk = masks(self.dm)
        W, od = rig()["W"], rig()["order"]
        g = lambda pat: W[:, [i for i, n in enumerate(od) if re.match(pat, n)]].sum(1)
        mk["arm"], mk["hand"] = g("lowerarm|wrist|metacarpal|finger"), g("wrist|metacarpal|finger")
        self.names = list(mk)
        self.ex = np.stack([mk[k] for k in self.names], 1)
        self.rest = to_b(self.dm)

    def refined(self, parts, levels, P=None, extra=None):
        k = np.isin(self.part, parts)
        return refine(self.rest if P is None else P, self.f[k], self.uv[k], self.part[k], levels, self.ex if extra is None else extra)

    def paint_head(self, size, out):
        m = self.refined([0, 4, 5], 2)
        s = Surface(m, [0, 5], size, self.names)
        s.scalp = self.scalp_shade(s)
        both = np.intersect1d(self.f[self.part == 0], self.f[self.part == 1])
        return self._save(s, *head(s, self.F, {**self.o["skin"], "join": self.rest[both]}, self.jo), out)

    def paint_body(self, size, out, parts=(1, 2, 3), **more):
        m = self.refined(list(parts), 1)
        s = Surface(m, list(parts), size, self.names)
        return self._save(s, *body(s, {**self.o["skin"], **more}, self.jo), out)

    def _save(self, s, c, h, r, out):
        from PIL import Image
        n = relief(s.sheet(h), s.P2, s.mask)
        c = bleed(s.sheet(c), s.mask, 24)
        r = bleed(s.sheet(r), s.mask, 24)
        n = bleed(n, s.mask, 8)
        Image.fromarray((srgb(c) * 255 + .5).astype(np.uint8)).save(out + "_col.png")
        Image.fromarray(np.clip((n * .5 + .5) * 255 + .5, 0, 255).astype(np.uint8)).save(out + "_nrm.png")
        Image.fromarray(np.clip(r * 255 + .5, 0, 255).astype(np.uint8)).save(out + "_rgh.png")

    def scalp_shade(self, s):
        """How much the skin under the hair is darkened: the roots seen between the strands."""
        c = H.CTRL[self.o["hair"]["kind"]](self.o["hair"].get("recede", 0))
        sc = H.Scalp(s.v, s.tri, normals(s.v, s.tri), self.F)
        k = smooth(-0.007, 0.022, sc.line(s.P, c) + 0.006 * fbm(s.P, 120, 3, 5)) * (1 - smooth(0.3, 0.6, s.m["ear"]))
        crown = L([0.006, sc.c[1] + 0.050, sc.c[2] + 0.082])
        return k * (1 - 0.8 * self.o["hair"].get("thin", 0) * np.exp(-(np.linalg.norm(s.P - crown, axis=1) / 0.045) ** 2)) * (0.80 if self.o["hair"]["kind"] == "man" else 0.88)

    def strands(self):
        """Everything that grows on the head, in the resting pose: list of (name, strands, width m, melanin mix)."""
        o = self.o
        m = self.refined([0, 5, 1], 1)
        t = tris(m["f"], m["uv"])[0]
        n = normals(m["v"], t)
        sc = H.Scalp(m["v"], t, n, self.F)
        k = dict(o["hair"])
        kind = k.pop("kind")
        S, ctrl = (H.tan_hair if kind == "man" else H.lim_hair)(sc, **k)
        self.hairline = ctrl
        self.grown = S
        B = H.brows(sc, self.F, 4, int(640 * o["brow"]), o["brow"])
        up, low = lash_edges(self.dm, self.jo)
        A = H.lashes(self.F, up, low, 6, n=70, long=.0062 if o["sex"] == "male" else .0078)
        # the short dark hairs of a man's forearm lie towards the little finger's side
        r2 = [("hair", S, .00013 if kind == "man" else .00012), ("brow", B, .000105), ("lash", A, .00013)]
        if o["sex"] == "male":
            r2.append(("arm", self.arm_hair(), .00006))
        return r2

    def hair_cap(self):
        """The dark of the hair's own depth: a skin just under its surface that dips below the scalp at the hairline."""
        m = self.refined([0, 5], 1)
        t = tris(m["f"], m["uv"])[0]
        n = normals(m["v"], t)
        sc = H.Scalp(m["v"], t, n, self.F)
        h = sc.line(m["v"], self.hairline)
        # half as deep as the hair lies here
        q = self.grown[:, self.grown.shape[1] // 2:].reshape(-1, 3)[::3]
        hq, _ = sc.near(q)
        i = cKDTree(q).query(m["v"], k=24, workers=4)[1]
        lie = np.percentile(hq[i], 30, axis=1)
        d = -.0014 + (.0014 + np.clip(lie * .6, .0002, .006)) * H.smooth(.010 if self.o["hair"]["kind"] == "man" else .004, .034 if self.o["hair"]["kind"] == "man" else .060, h)
        k = (h[m["f"]] > -.004).all(1) & (m["part"] == 0)
        u, i = np.unique(m["f"][k], return_inverse=True)
        i = i.reshape(-1, 4)
        v, nn = (m["v"] + n * d[:, None])[u], n[u]
        return v, nn, np.concatenate([i[:, [0, 1, 2]], i[:, [0, 2, 3]]])

    def arm_hair(self, n=3800):
        m = self.refined([1], 1)
        t = tris(m["f"], m["uv"])[0]
        nn = normals(m["v"], t)
        J = {k: to_b(a) for k, (a, b) in self.jo.items()}
        r = np.random.default_rng(3)
        out = []
        for s, k in (("L", 1), ("R", -1)):
            a, b = J[f"lowerarm01.{s}"], J[f"wrist.{s}"]
            ax = (b - a) / np.linalg.norm(b - a)
            u = ((m["v"] - a) @ ax) / np.linalg.norm(b - a)
            w = (u > -.05) & (u < .97) & (m["v"][:, 0] * k > .15) & (np.linalg.norm(m["v"] - a - np.outer((m["v"] - a) @ ax, ax), axis=1) < .07)
            tt = t[w[t].all(1)]
            ar = np.linalg.norm(np.cross(m["v"][tt[:, 1]] - m["v"][tt[:, 0]], m["v"][tt[:, 2]] - m["v"][tt[:, 0]]), axis=1)
            i = r.choice(len(tt), n // 2, p=ar / ar.sum())
            c = r.dirichlet((1, 1, 1), n // 2)[..., None]
            P, N = (m["v"][tt[i]] * c).sum(1), unit((nn[tt[i]] * c).sum(1))
            keep = N[:, 1] * .6 + N[:, 2] * .6 + .35 > r.random(len(N)) * .9        # the back of the forearm, not its inner side
            P, N = P[keep], N[keep]
            d = ax + np.cross(N, ax) * (.5 * k) + r.normal(size=N.shape) * .28
            d = unit(d - (d * N).sum(1, keepdims=True) * N)
            L_ = (.006 + .007 * r.random(len(P)))[:, None, None]
            q = np.linspace(0, 1, 5)[None, :, None]
            out.append(P[:, None] + d[:, None] * L_ * q + N[:, None] * (.0003 + L_ * .30 * np.sin(q * 2.2)))
        return np.concatenate(out)
