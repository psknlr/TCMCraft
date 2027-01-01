"""The head of a figure, lit and packed: face, nape, sockets, eyes, the wet line, hair, brows and lashes."""
from figure import *
from bakery import *


def drawn_back(v, t, by=.008):
    """The dark layer under the hair, its edge kept behind the hairline, where single hairs rise from bare skin."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    _, same = np.unique(np.round(v, 6), axis=0, return_inverse=True)     # one point where the mapping has two
    same = same.reshape(-1)
    e = np.sort(same[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])], 1)
    u, n = np.unique(e, axis=0, return_counts=True)
    at = np.zeros((same.max() + 1, 3))
    at[same] = v
    rim = np.unique(u[n == 1])
    if not len(rim):
        return t
    d = np.linalg.norm(at[u[:, 0]] - at[u[:, 1]], axis=1)
    g = coo_matrix((d, (u[:, 0], u[:, 1])), shape=(len(at),) * 2).tocsr()
    far = dijkstra(g, False, rim, min_only=True)
    return t[(far[same[t]] > by).all(1)]


class Crown:
    def __init__(self, F, skin, full=True):
        """Put the head's pieces in the room, so that they shade each other. skin: the painted sheets' path."""
        self.F, self.p, self.skin = F, F.p, skin
        p, m = F.p, F.m
        part = m["part"]
        self.pieces = {}
        for nm, k, sheet_ in (("head", 0, skin), ("nape", 5, skin + "_nape")):
            self.pieces[nm] = F.cut(part == k, nm, skin_material("skin_" + nm, sheet_))
        wet = material("socket", col=(.44, .16, .13), rough=.28)
        self.pieces["socket"] = F.cut(part == 6, "socket", wet)
        self.pieces["mouth"] = F.cut(part == 4, "mouth", material("mouth", col=(.30, .05, .045), rough=.25))
        # ---- eyeballs
        self.eye = []
        scl = material("eyeball", col=(.66, .60, .56), rough=.12, sss=.0015)
        R = self.R = .01577 * p.scan.o["size"]
        for s in "LR":
            e = F.carry(p.F.eye[s])
            nu, nv = 64, 40
            u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(.02, .98, nv + 1))
            a, b = (u - .5) * 2 * np.pi, (v - .5) * np.pi
            g = np.stack([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)], -1).reshape(-1, 3)
            i = np.arange(nu)[None] + np.arange(nv)[:, None] * (nu + 1)
            f = np.stack([i, i + 1, i + nu + 2, i + nu + 1], -1).reshape(-1, 4)
            uv = np.stack([u, v], -1).reshape(-1, 2)[f]
            self.eye.append((raw("eye" + s, e + g * R, f, uv, scl), e))
        # ---- what grows
        self.hairs, self.S = [], {}
        hc = p.o["hair_colour"]
        for nm, S, w in p.strands():
            if nm == "arm" and not full:
                continue
            S = F.carry(S) if nm != "arm" else carry_skin(F, S)
            self.S[nm] = (S, w)
            self.hairs.append(curves(nm, S, w * 1.3, hc if nm != "lash" else (.004, .003, .003)))
        self.shut = F.carry(p.shut)

    def objects(self):
        return [o for o, _ in self.pieces.values()] + [o for o, _ in self.eye] + self.hairs

    def light(self, size, samples, q=1):
        """The light on the skin pieces. -> {name: sheet}"""
        return {nm: light(self.pieces[nm][0], size if nm == "head" else size // 2, samples, "uv") for nm in ("head", "nape")}

    def pack(self, P, out, Lt, samples, still=False, extra=None):
        F, p, m = self.F, self.p, self.F.m
        for nm in ("head", "nape"):
            ar = self.pieces[nm][1]
            P.mesh(nm, ar["v"], ar["n"], ar["idx"], ar["uv"], ar["uv"], [dict(mat=nm, start=0, count=int(ar["idx"].size))], None if still else ar["d"], kind="skin", sheet=nm, top=save_light(Lt[nm], f"{out}/{nm}.webp", 92), **(extra or {}).get(nm, {}))
        for nm in ("mouth", "socket"):
            ar = self.pieces[nm][1]
            P.mesh(nm, ar["v"], ar["n"], ar["idx"], ar["uv"], None, None, None if still else ar["d"], kind="mouth")
        P.mats["socket"] = dict(tint=[.40, .15, .12], rough=.30)
        # ---- the light on the eyeballs, lids and lashes in the way
        two = np.concatenate([light(o, 128, samples * 2, "uv", 2) for o, _ in self.eye], 1)
        eyes = [dict(at=e.tolist(), r=self.R) for _, e in self.eye]
        eye_sheet = dict(sheet="eyes", top=save_light(two, f"{out}/eyes.webp", 94))
        # ---- the tear film along the lower lid
        M = p.scan.M
        f = M["f"][24692:25018]
        u0, i0 = np.unique(f, return_inverse=True)
        v = F.carry(p.scan.v[u0])
        sh = F.carry(p.scan.v[u0] + p.scan.move["eyeBlink_L"][u0] + p.scan.move["eyeBlink_R"][u0]) - v
        i0 = i0.reshape(-1, 4)
        t = np.concatenate([i0[:, [0, 1, 2]], i0[:, [0, 2, 3]]])
        t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        P.mesh("tear", v, normals(v, t), t.reshape(-1), None, None, [dict(mat="tear", start=0, count=int(t.size))], None if still else dict(blink=sh), kind="tear")
        # ---- the light in the hair: what falls on a shell a finger's breadth off the scalp
        for h in self.hairs:
            h.hide_render = True
        for nm in ("head", "nape"):
            self.pieces[nm][0].hide_render = True
        k0 = np.isin(m["part"], [0, 5])
        shv, f0, uv = m["v"] + m["n"] * .010, m["f"][k0], m["uv"][k0].copy()
        uv[..., 0] = uv[..., 0] * .5 + .5 * (m["part"][k0] == 5)[:, None]
        u0, i0 = np.unique(f0, return_inverse=True)
        o = raw("shell", shv[u0], i0.reshape(-1, 4), uv, material("shell", col=(.8, .8, .8), rough=1))
        a = light(o, 256, samples, "uv", 8)
        ht, uvc = cKDTree(shv[f0].mean(1)), uv.mean(1)
        at = lambda q: a[((1 - uvc[ht.query(q)[1], 1]) * 255).astype(int).clip(0, 255), (uvc[ht.query(q)[1], 0] * 255).astype(int).clip(0, 255)]
        hl, hc = {}, p.o["hair_colour"]
        B0 = F.carry(L([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1.0]]))
        Ri = np.linalg.inv((B0[1:] - B0[0]).T)
        back = lambda q: (q - B0[0]) @ Ri.T          # from the room to the resting head
        for nm, (S, w) in self.S.items():
            if nm == "arm":
                c = np.full((len(S), 3), .6 * (200 / 255) ** 2)
            else:
                c = at(S[:, S.shape[1] // 2])
            shut = self.shut if nm == "lash" else None
            if nm == "hair":
                o_ = np.random.default_rng(1).permutation(len(S))
                S, c = S[o_], c[o_]
            box_ = S.reshape(-1, 3) if shut is None else np.concatenate([S.reshape(-1, 3), shut.reshape(-1, 3)])
            lo, hi = box_.min(0), box_.max(0)
            # each strand's own thickness: finer along the hairline
            rr = np.random.default_rng(2).random(len(S))
            own = (.62 + .48 * rr) * (np.interp(p.hairy(back(S[:, 0])), [.1, .95], [.5, 1]) if nm == "hair" else 1)
            def words(Z):
                q4 = np.zeros((Z.shape[0], Z.shape[1], 4), np.uint16)
                q4[..., 3] = np.round(np.clip(own / 1.1, 0, 1) * 65535)[:, None]
                q4[..., :3] = np.round((Z - lo) / (hi - lo) * 65535)
                return P.put(q4)
            ct = float(np.percentile(c, 99.5))
            hl[nm] = dict(n=len(S), k=S.shape[1], width=w, lo=lo.tolist(), ext=(hi - lo).tolist(), pts=words(S), light=P.put((np.sqrt(np.clip(c / ct, 0, 1)) * 255).astype(np.uint8)), top=ct, colour=list(hc if nm != "lash" else (.004, .003, .003)), grey=p.o["grey"] if nm not in ("lash", "arm") else 0)
            hl[nm]["mid"] = F.carry(p.skull).tolist()
            if shut is not None:
                hl[nm]["shut"] = words(shut)
        cv, _, ct = p.hair_cap()
        ct = drawn_back(cv, ct, .008 if p.o["hair"]["kind"] == "man" else .020)
        cv = F.carry(cv)
        P.mats["hair_cap"] = dict(tint=[float(x) * .8 for x in hc], rough=.8)
        P.mesh("hair_cap", cv, normals(cv, ct), ct.reshape(-1), None, None, [dict(mat="hair_cap", start=0, count=int(ct.size))], vl=at(cv) * .5, kind="cap")
        return dict(hair=hl, eyes=eyes, eyelight=eye_sheet)

    def names(self):
        return dict(head=os.path.basename(self.skin), nape=os.path.basename(self.skin) + "_nape")
