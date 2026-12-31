"""What lies under his back: the spine, pelvis, thigh bones, kidneys and cord of the HuBMAP Human Reference Atlas
(Visible Human Male, CC BY 4.0), fitted to this patient's height and carried into his pose; and the places on the skin
that acupuncture measures from.  The atlas has no ribs, shoulder blades or muscles, so nothing here claims them."""
import bpy, os, re, glob
import numpy as np
from scipy.spatial import cKDTree
from skin import to_b, L, normals, tris
from fields import smooth
from person import rig, group_faces, base

HRA = os.environ.get("HRA", os.path.expanduser("~/w/AcuCraft/tools/anatomy/.cache/VH_M_United.glb"))
CACHE = os.environ.get("CACHE", "/tmp/cache")
LEVELS = [f"C{i}" for i in range(1, 8)] + [f"T{i}" for i in range(1, 13)] + [f"L{i}" for i in range(1, 6)]
KEEP = {"cervical_vertebra_(\\d+)": "C", "thoracic_vertebra_(\\d+)": "T", "lumbar_vertebra_(\\d+)": "L"}


def atlas(limit=1500):
    """The atlas parts used, thinned, once: name -> (verts, tris), plus its skin as points."""
    f = f"{CACHE}/hra_back.npz"
    if not os.path.exists(f):
        have = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=HRA)
        new = [o for o in bpy.data.objects if o not in have]
        d = {}
        for o in new:
            if o.type != "MESH":
                continue
            n = o.name.replace("VH_M_", "")
            nm = None
            for p, k in KEEP.items():
                m = re.fullmatch(p, n)
                nm = f"{k}{m[1]}" if m else nm
            nm = nm or {"sacrum": "sacrum", "coccyx": "coccyx", "ilium_compact_bone_L": "ilium.L", "ilium_compact_bone_R": "ilium.R", "ischium_compact_bone_L": "ischium.L", "ischium_compact_bone_R": "ischium.R",
                        "pubis_compact_bone_L": "pubis.L", "pubis_compact_bone_R": "pubis.R", "femur_L": "femur.L", "femur_R": "femur.R", "kidney_capsule_L": "kidney.L", "kidney_capsule_R": "kidney.R"}.get(n)
            if not nm and n != "skin":
                continue
            if n == "skin":
                v = np.array([o.matrix_world @ x.co for x in o.data.vertices])
                d["skin/v"] = v
                continue
            me = o.data
            me.calc_loop_triangles()
            want = (limit if nm[0] in "CTL" else 3200) * 2
            md = o.modifiers.new("d", "DECIMATE")
            md.ratio = min(1, want / len(me.loop_triangles))
            e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            e.calc_loop_triangles()
            d[nm + "/v"] = np.array([o.matrix_world @ x.co for x in e.vertices])
            d[nm + "/f"] = np.array([t.vertices for t in e.loop_triangles])
        np.savez_compressed(f, **d)
        for o in new:
            bpy.data.objects.remove(o)
    z = np.load(f)
    return {k[:-2]: (z[k], z[k[:-2] + "/f"] if k[:-2] + "/f" in z else None) for k in z.files if k.endswith("/v")}


def midback(P, zs, w=.012):
    """How far back the skin of the midline is at each height."""
    k = P[np.abs(P[:, 0]) < w]
    out = []
    for z in zs:
        q = k[np.abs(k[:, 2] - z) < .025]
        out.append(q[:, 1].max() if len(q) else np.nan)
    out = np.array(out)
    g = np.isfinite(out)
    return np.interp(zs, zs[g], out[g])


class Back:
    def __init__(self, F):
        """F: a Figure (its person, pose and skin mesh)."""
        self.F, p = F, F.p
        self.parts = {}
        A = atlas()
        jo = {k: to_b(a) for k, (a, b) in p.jo.items()}
        body = to_b(p.dm)[np.unique(base()["f"][group_faces("body")])]
        H = body[:, 2].max() - body[:, 2].min()
        sk = A["skin"][0]
        s = self.scale = H / (sk[:, 2].max() - sk[:, 2].min())
        # the head of the atlas femur sits on this body's hip joint; the trunk keeps its own proportions, scaled by height
        fem = A["femur.L"][0]
        top = fem[fem[:, 2] > fem[:, 2].max() - .045]
        hc = top[top[:, 0] < np.percentile(top[:, 0], 45)].mean(0)
        hip = jo["upperleg01.L"]
        self.z0 = hip[2] - s * hc[2]
        # C7 stands where the neck of this body begins
        # each spinous process lies a finger's breadth or less under the skin of the midline: the curve of this back decides
        tz, to = [], []
        for n in LEVELS[5:]:
            v = A[n][0]
            t = v[np.abs(v[:, 0]) < .012]
            t = t[t[:, 1] > t[:, 1].max() - .006].mean(0)
            z = self.z0 + s * t[2]
            tz.append(z)
            to.append(midback(body, np.array([z]) if False else np.linspace(z - .02, z + .02, 5)).mean() - np.interp(z, [.15, .35, .60], [.013, .009, .007]) - s * t[1])
        i = np.argsort(tz)
        tz, to = np.array(tz)[i], np.array(to)[i]
        k = np.array([1, 2, 3, 2, 1]) / 9
        to = np.convolve(np.pad(to, 2, "edge"), k, "valid")
        self.off = lambda z: np.interp(z, tz, to)
        def trunk(v):
            z = self.z0 + s * v[:, 2]
            return np.stack([s * (v[:, 0] - .004), s * v[:, 1] + self.off(z), z], 1)
        for n, (v, f) in A.items():
            if n == "skin":
                continue
            if n.startswith("femur"):
                S = n[-1]
                sx = 1 if S == "L" else -1
                h2, kn = jo[f"upperleg01.{S}"], jo[f"lowerleg01.{S}"]
                a = v.copy()
                hh = hc * [sx, 1, 1]
                low = v[v[:, 2] < v[:, 2].min() + .03].mean(0)
                from posing import between
                R = between(low - hh, kn - h2)
                k2 = np.linalg.norm(kn - h2) / np.linalg.norm(low - hh)
                a = (v - hh) @ R.T * k2 + h2
            else:
                a = trunk(v)
            self.parts[n] = (a, f)
        self.rest = {n: v for n, (v, f) in self.parts.items()}
        self.posed = {n: self.carry(n, v) for n, v in self.rest.items()}
        self.marks()

    def sculpt(self, k=.85):
        """The form the bones and muscles give a back, laid on the smooth body: furrow, erector columns, shoulder blades,
        dimples over the iliac spines, and a small knob at each spinous process, where this patient's own bones are."""
        m, R = self.F.m, self.rest
        P = m["rest"]
        x, z = np.abs(P[:, 0]), P[:, 2]
        tz = {n: R[n][R[n][:, 1] > R[n][:, 1].max() - .008][:, 2].mean() for n in LEVELS[5:]}
        W = lambda a, b, w=.025: smooth(tz[a] - w, tz[a] + w, z) * smooth(tz[b] + w, tz[b] - w, z)
        g = lambda d, w: np.exp(-(d / w) ** 2)
        h = -.0062 * g(x, .0115) * W("L5", "T3", .03)
        h += .0052 * g(x - .036, .019) * W("L5", "T9", .035) + .0030 * g(x - .034, .018) * W("T9", "T3", .03)
        h -= .0026 * g(x - .078, .018) * W("L4", "T12", .03)
        # the blade: from its medial edge outwards, lifted; its spine and lower corner stand out most
        t = np.clip((tz["T3"] - z) / (tz["T3"] - tz["T8"]), 0, 1)
        edge = .066 + .020 * t
        blade = smooth(edge - .006, edge + .012, x) * smooth(.175, .130, x) * W("T8", "T2", .016)
        h += .0050 * blade + .0028 * g(x - edge - .004, .008) * W("T8", "T3", .016)
        sl = tz["T3"] + .010 + (x - .066) * .42
        h += .0040 * g(z - sl, .011) * smooth(.060, .080, x) * smooth(.185, .165, x)
        h -= .0025 * g(z - sl - .026, .013) * smooth(.060, .080, x) * smooth(.170, .150, x)
        h += .0025 * g(x - .030, .024) * W("T3", "C7", .02)
        ps = R["ilium.L"]
        ps = ps[ps[:, 1] > ps[:, 1].max() - .008].mean(0)
        h -= .0034 * np.exp(-((x - ps[0]) / .010) ** 2 - ((z - ps[2]) / .013) ** 2)
        for n in LEVELS[6:]:
            a = {"C7": .0036, "T1": .0032, "T2": .0018}.get(n, .0013 if n[0] == "T" else .0017)
            h += a * np.exp(-(x / .0065) ** 2 - ((z - tz[n]) / .0085) ** 2)
        back = smooth(-.02, .03, P[:, 1] - np.interp(z, [.0, .3, .6], [.02, -.005, -.01])) * (1 - smooth(.15, .4, m["mask"][:, self.F.p.names.index("arm")]))
        back *= (m["n"][:, 2] > .05)
        # behind the knee: the hamstring tendons stand either side of a hollow
        kn = to_b(self.F.p.jo["lowerleg01.L"][0])
        u, w = x - kn[0], z - kn[2]
        leg = smooth(-.01, .02, P[:, 1] - kn[1]) * (m["n"][:, 2] > .05)
        hk = (.0040 * (g(u - .036, .009) + g(u + .034, .009)) * g(w - .045, .045) - .0045 * g(u, .022) * g(w - .010, .040) + .0030 * (g(u - .022, .018) + g(u + .022, .018)) * g(w + .10, .05)) * leg
        body = np.zeros(len(P), bool)
        body[np.unique(m["f"][m["part"] == 1])] = True
        m["v"] = m["v"] + m["n"] * ((h * back * k + hk) * body)[:, None]
        m["n"] = normals(m["v"], tris(m["f"], m["uv"])[0])
        if hasattr(self, "_k"):
            del self._k
        self.marks()

    def weights(self, n, v):
        o = rig()["order"]
        W = np.zeros((len(v), len(o)))
        if n.startswith("femur"):
            W[:, o.index(f"upperleg02.{n[-1]}")] = 1
        elif n[0] in "CTLk" and "." not in n or n.startswith("kidney"):
            b = ["root", "spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head"]
            jz = [to_b(self.F.p.jo[x][0])[2] for x in b]
            jz[0] = jz[1] - .02
            z = np.full(len(v), v[:, 2].mean())          # each vertebra moves as one piece
            mid = [(a + c) / 2 for a, c in zip(jz, jz[1:] + [jz[-1] + .15])]
            for i, x in enumerate(b):
                w = np.interp(z, mid, np.eye(len(b))[i])
                W[:, o.index(x)] += w
        else:
            W[:, o.index("root")] = 1
        return W

    def carry(self, n, v):
        dm = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) * 10
        return to_b(self.F.q.apply(pts=dm, W=self.weights(n, v))) + self.F.shift

    def skin_over(self, p, d=None):
        """The skin above a deep place, along the outward line of the back there: (place, normal)."""
        m = self.F.m
        if not hasattr(self, "_k"):
            ok = m["part"] == 1
            u = np.unique(m["f"][ok])
            self._k, self._u = cKDTree(m["v"][u]), u
        d = L([0, 0, 1.0]) if d is None else d
        q = p.copy()
        for t in np.arange(0, .16, .002):
            q = p + d * t
            e, i = self._k.query(q)
            n = m["n"][self._u[i]]
            if (q - m["v"][self._u[i]]) @ n > 0:
                break
        e, i = self._k.query(q, k=12)
        w = 1 / (e + 1e-4) ** 2
        V, N = m["v"][self._u[i]], m["n"][self._u[i]]
        n = (N * w[:, None]).sum(0)
        n /= np.linalg.norm(n)
        c = (V * w[:, None]).sum(0) / w.sum()
        return q - n * ((q - c) @ n), n

    def marks(self):
        """Bony places on the skin, and the points measured from them (WHO Standard Acupuncture Point Locations, 2008)."""
        R, P = self.rest, self.posed
        M = self.mark = {}
        def tip(n, low=True):
            """The lower border of a spinous process: among its rearmost bone, the lowest."""
            v = R[n]
            c = np.abs(v[:, 0]) < .009
            q = v[c]
            back = q[:, 1] > q[:, 1].max() - .010
            i = np.nonzero(c)[0][back]
            j = i[np.argsort(R[n][i, 2])[:max(3, len(i) // 10)]]
            return P[n][j].mean(0)
        for n in LEVELS[6:]:
            M["sp-" + n] = tip(n)
        for S in "LR":
            v = R["ilium." + S]
            top = v[:, 2] > np.percentile(v[:, 2], 99.2)
            M["crest." + S] = P["ilium." + S][top].mean(0)
            q = (v[:, 1] > v[:, 1].max() - .008)
            M["psis." + S] = P["ilium." + S][q].mean(0)
            v = R["femur." + S]
            q = (v[:, 2] > v[:, 2].max() - .06)
            x = np.abs(v[:, 0])
            j = np.nonzero(q)[0][np.argsort(-x[q])[:12]]
            M["troch." + S] = P["femur." + S][j].mean(0)
            kn = to_b(self.F.q.apply(pts=self.F.p.jo[f"lowerleg01.{S}"][0][None], W=self.F.bone(f"lowerleg01.{S}")))[0] + self.F.shift
            M["knee." + S] = kn
        v = R["sacrum"]
        q = np.nonzero((np.abs(v[:, 0]) < .012) & (v[:, 2] < v[:, 2].min() + .018))[0]
        M["hiatus"] = P["sacrum"][q[np.argsort(-v[q, 1])[:8]]].mean(0)
        self.deep = {k: v.copy() for k, v in M.items()}
        # cun by bone measure: greater trochanter to the crease of the knee is 19
        fem = np.linalg.norm(self.deep["troch.R"] - self.deep["knee.R"])
        self.cun = fem / 19
        S = self.skin = {k: self.skin_over(v) for k, v in M.items()}
        def off_mid(level, x):
            """x metres from the midline over the skin, level with a spinous process; + is his left."""
            a, n = S[level]
            t = a.copy()
            step = .002 * np.sign(x)
            left, q = abs(x), a.copy()
            while left > 1e-6:
                h = min(.002, left)
                e, m2 = self.skin_over(q + L([np.sign(x) * h, 0, 0]) - n * .02, n)
                left -= max(np.linalg.norm(e - q), 1e-4)
                q, n = e, m2
            return q, n
        c = 1.5 * self.cun
        pts = self.points = {}
        for s, k in (("L", 1), ("R", -1)):
            pts[f"BL23.{s}"] = off_mid("sp-L2", k * c)
            pts[f"BL25.{s}"] = off_mid("sp-L4", k * c)
            pts[f"BL40.{s}"] = self.skin_over(self.deep[f"knee.{s}"] + L([0, 0, 0]))
        a, b = self.deep["troch.R"], self.deep["hiatus"]
        pts["GB30.R"] = self.skin_over(a + (b - a) / 3)
