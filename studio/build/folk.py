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
        hair=dict(kind="man", n=56000, seed=5, long=.036, line=[(0, .078), (18, .080), (34, .078), (48, .062), (62, .034), (74, .018), (90, .016), (112, .014), (126, .000), (142, -.030), (160, -.046), (180, -.050)]), hair_colour=(.012, .010, .009), grey=.05, brow=.6, glasses=True),
    "lim": dict(sex="female", age=47, height=158, weight=52, muscle=0.42,
        face={"eyes/@eye-trans-out": .45, "measure/measure-shoulder-dist-decr": .55, "measure/measure-bust-circ-decr": .35, "measure/measure-upperarm-circ-decr": .40, "eyes/@eye-height1-incr": .35, "eyes/@eye-height2-incr": .20, "eyebrows/eyebrows-trans-up": .20, "mouth/mouth-upperlip-volume-incr": .12, "mouth/mouth-lowerlip-volume-incr": .25, "nose/nose-point-width-decr": .25, "eyes/@eye-epicanthus-in": .1, "cheek/@cheek-bones-incr": .35, "cheek/@cheek-inner-decr": .25, "nose/nose-volume-decr": .45, "nose/nose-width3-decr": .35, "nose/nose-scale-vert-incr": .15, "chin/chin-triangle": .55, "chin/chin-width-decr": .3, "head/head-oval": .8, "head/head-scale-horiz-decr": .05,
              "mouth/mouth-angles-down": .05, "mouth/mouth-scale-horiz-decr": .1, "eyes/@eye-scale-incr": .3, "eyes/@eye-eyefold-angle-up": .2, "neck/neck-scale-horiz-decr": .3, "expression/units/asian/mouth-open": -.05},
        skin=dict(tone=.80, age=.42, beard=0, seed=11, ruddy=.45, blood=.15, bags=.42, sun=.2, lipblood=.62),
        hair=dict(kind="tied", n=60000, seed=9, line=[(0, .066), (18, .067), (34, .062), (48, .047), (62, .029), (74, .018), (90, .016), (112, .014), (126, .000), (142, -.030), (160, -.046), (180, -.050)]), hair_colour=(.014, .010, .008), grey=.012, brow=.45, glasses=False),
    "ong": dict(sex="male", age=63, height=168, weight=68, muscle=0.36,
        face={"eyes/@eye-trans-out": .35, "measure/measure-shoulder-dist-decr": .6, "measure/measure-upperarm-circ-decr": .65, "eyes/@eye-height1-incr": .6, "nose/nose-hump-incr": .45, "nose/nose-width3-incr": .3, "nose/nose-scale-vert-incr": .3, "nose/nose-point-down": .3, "cheek/@cheek-inner-decr": .7, "cheek/@cheek-volume-decr": .5, "cheek/@cheek-bones-incr": .4, "ears/@ear-lobe-incr": .6, "ears/@ear-scale-incr": .2,
              "head/head-rectangular": .7, "head/head-scale-horiz-incr": .30, "head/head-age-incr": .3, "eyes/@eye-eyefold-angle-down": .7, "eyes/@eye-bag-incr": .5, "eyes/@eye-height2-incr": .10, "chin/chin-height-incr": .25, "mouth/mouth-laugh-lines-in": .6,
              "mouth/mouth-upperlip-volume-decr": .6, "mouth/mouth-angles-down": .15, "expression/units/asian/mouth-open": -.06},
        skin=dict(tone=1.30, age=1.0, beard=.6, seed=21, ruddy=.7, blood=.24, bags=.35, sun=.45, lipblood=.56),
        hair=dict(kind="man", n=40000, seed=15, long=.028, thin=.72, line=[(0, .084), (16, .088), (30, .094), (44, .076), (60, .038), (74, .018), (90, .016), (112, .014), (126, .000), (142, -.030), (160, -.046), (180, -.050)]), hair_colour=(.013, .012, .011), grey=.50, brow=.6, glasses=False),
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


INSIDE = False      # teeth and gums too: only where the mouth is opened


class ScanFace(Face):
    """The same places, on the scanned head."""
    def __init__(self, S, rest):
        lm = S.lm
        self.eye, self.S = S.ball, S
        self.nose, self.chin = lm[30], lm[8][2]
        lips = lm[48:60]
        self.mouth = L([0, lips[:, 1].min(), lm[62][2]])
        self.corner = np.abs(lips[:, 0]).max()
        self.top = S.v[:11248, 2].max()
        p = S.v[:9409]
        front = p[(p[:, 1] < self.eye["L"][1] + .05) & (p[:, 2] > self.eye["L"][2] - .2)]
        self._f = front
        self._k = cKDTree(front[:, [0, 2]])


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
        self.scan = None
        if self.o["face"]:
            self.head_from_scan()

    def head_from_scan(self):
        """Put the scanned head in the place of the body model's own. Its points join the body's list, so that it poses,
        refines and is cut like the rest: part 0 the face, 5 the rest of the head and the ears, 4 the mouth, 6 the
        sockets behind the lids."""
        import scan
        b, n0 = base(), len(self.dm)
        nz, jz = to_b(self.jo["neck01"][0])[2], to_b(self.jo["head"][0])[2]
        k = np.isin(self.part, [0, 1])
        q = refine(self.rest, self.f[k], self.uv[k], self.part[k], 2)
        qn = normals(q["v"], tris(q["f"], q["uv"])[0])
        k = (q["v"][:, 2] > nz - .10) & (q["v"][:, 2] < jz - .005) & (np.abs(q["v"][:, 0]) < .15) & (np.abs(q["v"][:, 1] + .02) < .14)
        nk, nkn = q["v"][k], qn[k]
        S = self.scan = scan.Head(self.name, (self.F.eye["L"] + self.F.eye["R"]) / 2, nk, nkn)
        low = self.low = nz - .022
        # its lower edge tucks under the body's skin, and the body's own neck goes where the scan covers it
        hf = np.concatenate([S.faces("face")[0], S.faces("head", low=low)[0]])
        edge = np.concatenate([q for q in scan.loops(hf) if S.v[q][:, 2].max() < S.lm[8][2] + .02])
        d = cKDTree(S.v[edge]).query(S.v[:11248])[0]
        S.v[:11248] -= S.normal[:11248] * (.0022 * smooth(.009, .001, d) * S.joined[:11248])[:, None]
        cv = np.unique(hf)
        c_ = self.rest[self.f].mean(1)
        # where the two lie together both stay, this one over that; above, where they part, the body's neck goes
        loose = S.joined[cv] < .985
        gone = (self.part == 1) & ((cKDTree(S.v[cv][loose]).query(c_)[0] < .012) | (c_[:, 2] > S.lm[8][2] - .01) & (np.abs(c_[:, 0]) < .1))
        keep = np.isin(self.part, [1, 2, 3]) & ~gone
        fs, us, pt = [self.f[keep]], [self.uv[keep]], [self.part[keep]]
        for part, nm in ((0, ("face",)), (5, ("head",)), (4, ("mouth",)), (6, ("socket",))) + (((7, ("teeth",)), (8, ("gums",))) if INSIDE else ()):
            f, u = S.faces(*nm, low=low if part == 5 else None)
            if part == 8:                    # the model's own tongue goes: ours is the one that is examined
                tv = np.unique(S.faces("teeth")[0])
                lower = np.abs(S.move["jawOpen"][:, 2]) > .008
                near = cKDTree(S.v[tv[lower[tv]]]).query(S.v[f].mean(1))[0]
                k = ~lower[f].all(1) | (near < .0055)
                f, u = f[k], u[k]
            fs.append(f + n0), us.append(u), pt.append(np.full(len(f), part))
        skin = np.unique(self.f[np.isin(self.part, [0, 1, 5])])
        self.f, self.uv, self.part = np.concatenate(fs), np.concatenate(us), np.concatenate(pt)
        W = rig()["W"][:n0]
        d, i = cKDTree(self.rest[skin]).query(S.v, k=4)
        k = 1 / (d + .002)
        Ws = (W[skin[i]] * (k / k.sum(1, keepdims=True))[..., None]).sum(1)
        hd = rig()["order"].index("head")
        neckb = [j for j, n in enumerate(rig()["order"]) if re.match("neck|spine|clavicle|shoulder", n)]
        Wn = np.zeros_like(Ws)
        Wn[:, neckb] = Ws[:, neckb]
        # above the jaw it is all skull
        g = smooth(S.lm[8][2] + .035, S.lm[8][2] - .010, S.v[:, 2] - .10 * (S.v[:, 1] - S.lm[8][1] - .09).clip(0))
        Wn *= g[:, None]
        Wn[:, hd] += 1 - Wn.sum(1)
        j = smooth(.5, .98, S.joined)[:, None]      # where it lies on the body's skin it moves as that skin does
        Wn = Wn * (1 - j) + Ws * j
        rig()["W"] = np.concatenate([W, Wn]).astype(np.float32)
        self.dm = np.concatenate([self.dm, np.stack([S.v[:, 0], S.v[:, 2], -S.v[:, 1]], 1) * 10])
        self.rest = to_b(self.dm)
        # what each photograph shows at each point, in parts of the picture; and where the ears are
        g0 = S.M["v"]
        ear = np.concatenate([scan.ears().astype(float), np.zeros(len(S.v) - 11248)])
        ex = np.zeros((len(S.v), self.ex.shape[1]))
        ex[:11248, self.names.index("ear")] = ear[:11248]
        self.ex = np.concatenate([self.ex, ex])
        for nm, ft in S.fits.items():
            c = np.zeros((len(self.rest), 2))
            c[n0:n0 + 11248] = ft["U"] / 2048
            self.ex = np.concatenate([self.ex, c], 1)
            self.names += [nm + "_u", nm + "_v"]
        c = np.zeros((len(self.rest), 1))
        c[n0:] = S.joined[:, None]
        self.ex, self.names = np.concatenate([self.ex, c], 1), self.names + ["joined"]
        self.n0 = n0
        self.F = ScanFace(S, self.rest)

    def refined(self, parts, levels, P=None, extra=None):
        k = np.isin(self.part, parts)
        return refine(self.rest if P is None else P, self.f[k], self.uv[k], self.part[k], levels, self.ex if extra is None else extra)

    def moved(self, *names, k=1.0):
        """A movement of the scanned face, in the body list's own units and axes."""
        d = sum(self.scan.move[n] for n in names) * k
        return np.stack([d[:, 0], d[:, 2], -d[:, 1]], 1) * 10

    def reader(self):
        """The scanned head's points, and what the photograph that gives the tone shows there."""
        if not hasattr(self, "_rd"):
            import photo
            m = self.refined([0, 5], 1)
            v = m["v"]
            front = (v[:, 1] < self.F.nose[1] + .045) & (v[:, 2] < self.F.eye["L"][2] + .03) & (v[:, 2] > self.F.chin)
            from scipy.ndimage import gaussian_filter
            def dark(k):
                j = self.names.index(k + "_u")
                c, _ = photo.photo(k)
                l = np.log(np.maximum(gaussian_filter(c @ photo.LUM, 2.5), 1e-3))
                uv = np.clip(m["extra"][:, j:j + 2], 0, .9995)
                l = l[(uv[:, 1] * 2048).astype(int), (uv[:, 0] * 2048).astype(int)]
                return l - np.median(l[front])
            o = self.scan.o
            self._rd = dict(k=cKDTree(v), v=v, l=dark(o["tone"]), brow=dark(o.get("brow", o["tone"])), ear=m["extra"][:, self.names.index("ear")])
            e = m["extra"][:, self.names.index("ear")]
            near = cKDTree(v[e > .5]).query(v)[0]
            self._rd["ear"] = np.maximum(e, smooth(.0025, .0008, near))
        return self._rd

    def _at(self, P, a):
        d, i = self.reader()["k"].query(P, k=3, workers=4)
        w = 1 / (d + 1e-5)
        return (a[i] * w).sum(1) / w.sum(1)

    def hairy(self, P):
        """How much hair grows at each place on the head (0..1): where the photograph shows it, and on over the crown."""
        R, e = self.reader(), self.F.eye["L"]
        q = P - [0, e[1] + .092, e[2]]
        az = np.degrees(np.arctan2(np.abs(q[:, 0]), -q[:, 1]))
        k = smooth(-.62, -1.25, self._at(P, R["l"])) * (1 - smooth(.25, .6, self._at(P, R["ear"])))
        k = k * smooth(.040, .050, q[:, 2] + .10 * smooth(48, 66, az)) * smooth(-.075, -.050, q[:, 2] + .01 * (az > 120))
        return np.maximum(k, self.crown(P, q, az))

    def crown(self, P, q, az):
        a, h = L(self.o["hair"]["line"], float).T
        return smooth(-.004, .010, q[:, 2] - np.interp(az, a, h)) * (1 - smooth(.25, .6, self._at(P, self.reader()["ear"])))

    def browy(self, P):
        """Where the brows are in the photograph (0..1)."""
        R, S = self.reader(), self.scan
        z = np.interp(np.abs(P[:, 0]), *zip(*sorted((abs(S.lm[i][0]), S.lm[i][2]) for i in range(22, 27))))
        d = np.abs(P[:, 2] - z)
        return smooth(-.22, -.60, self._at(P, R["brow"])) * smooth(.019, .014, d) * (P[:, 1] < self.F.nose[1] + .05) * smooth(.068, .060, np.abs(P[:, 0]))

    def paint_head(self, size, out):
        if self.scan:
            import photo
            for part, nm, sz_ in ((0, "", size), (5, "_nape", size // 2)):
                s, c, h, r = photo.head_skin(self, part, sz_, self.o["skin"], self.jo)
                k = self.hairy(s.P) * (.72 if self.o["hair"]["kind"] == "man" else .8)
                hair_c = L(self.o["hair_colour"]) * 1.6
                c = c * (1 - k[:, None]) + hair_c * (1 - self.o["grey"] * .5) * k[:, None] + self.o["grey"] * .03 * k[:, None]
                self._save(s, c, h, r, out + nm)
            return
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
        """Everything that grows on the head, in the resting pose: list of (name, strands, width m). Roots go where the
        photograph shows hair, brows and lashes; the lashes also come with their place when the eyes are shut."""
        o = self.o
        m = self.refined([0, 5, 1], 1)
        t = tris(m["f"], m["uv"])[0]
        n = normals(m["v"], t)
        sc = H.Scalp(m["v"], t, n, self.F)
        sc.ear = cKDTree(m["v"][m["extra"][:, self.names.index("ear")] > .35])
        e_ = m["v"][m["extra"][:, self.names.index("ear")] > .35]
        sc.over = e_[e_[:, 2].argmax()] * [0, 1, 1] + [np.abs(e_[:, 0]).min() + .004, 0, 0]       # the top of an ear, by the skull
        self.skull = sc.c
        k = {a: b for a, b in o["hair"].items() if a not in ("kind", "line")}
        S = (H.short_hair if o["hair"]["kind"] == "man" else H.tied_hair)(sc, self.hairy, **k)
        self.grown = S
        B = H.photo_brows(sc, self.F, self.browy, 4, int(900 * o["brow"]))
        A, shut = H.scan_lashes(self.scan, 6, .62 if o["sex"] == "male" else .78, .8 if o["sex"] == "male" else 1.0)
        self.shut = shut
        r2 = [("hair", S, .000095 if o["hair"]["kind"] == "man" else .00009), ("brow", B, .000085), ("lash", A, .00016)]
        if o["sex"] == "male":
            r2.append(("arm", self.arm_hair(), .00006))
        return r2

    def hair_cap(self):
        """The dark of the hair's own depth: a skin just under its surface that dips below the scalp at the hairline."""
        m = self.refined([0, 5], 1)
        t = tris(m["f"], m["uv"])[0]
        n = normals(m["v"], t)
        sc = H.Scalp(m["v"], t, n, self.F)
        h = self.hairy(m["v"])
        # half as deep as the hair lies here
        q = self.grown[:, self.grown.shape[1] // 2:].reshape(-1, 3)[::3]
        hq, _ = sc.near(q)
        i = cKDTree(q).query(m["v"], k=24, workers=4)[1]
        lie = np.percentile(hq[i], 30, axis=1)
        d = -.0014 + (.0014 + np.clip(lie * .6, .0002, .006)) * H.smooth(.55, 1.0, h)
        k = (h[m["f"]] > .15).all(1)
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
