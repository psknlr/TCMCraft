"""One patient in one pose, ready to be lit and packed: skin that shows, clothes, hair, eyes, and how they move."""
from dress import *
from kit import *

TURN = 100
THREAD = {"tan": (.135, .262, .43), "lim": (.52, .315, .37), "ong": (.44, .43, .33)}
SHIRT = {"tan": (1, 1, 1), "lim": (4.2, 1.2, .85), "ong": (3.4, 1.7, .72)}


class Figure:
    def __init__(self, who, pose, level=2, seat=.45, wrist=None):
        self.p = p = Person(who, "seated" if pose == "seated" else "whole")
        self.pose_name = pose
        self.q = q = (seated if pose == "seated" else prone)(p.dm)
        dm = q.apply()
        body = np.unique(base()["f"][group_faces("body")])
        pel = to_b(q.apply(pts=p.jo["spine05"][0][None], W=self.bone("spine05")))[0]
        low = to_b(dm)[body]
        if pose == "seated":
            low = low[(np.abs(low[:, 1] - pel[1]) < .12) & (np.abs(low[:, 0] - pel[0]) < .16)]
        self.shift = L([-pel[0], -pel[1], (seat + .012 if pose == "seated" else 0) - low[:, 2].min()])
        if wrist is not None:       # the right wrist laid on the pillow, palm up
            T = L(wrist) - self.shift
            T = L([T[0], T[2], -T[1]]) * 10
            q.R.pop("lowerarm02.R", None), q.R.pop("wrist.R", None)
            reach(q, "R", T, [-.55, -.8, -.1])
            palm_up(q, "R", TURN)
            q.aim("wrist.R", [.10, .02, 1], "finger3-1.R")
            q.curl("R", 6, 4)
            dm = q.apply()
        self.M = q.mats()
        self.posed = to_b(dm) + self.shift
        self.keys = {}
        self.level = level

    def bone(self, n, k=1):
        W = np.zeros((k, len(rig()["order"])))
        W[:, rig()["order"].index(n)] = 1
        return W

    def at(self, joint, bone=None, tail=False):
        """A joint's place in the room."""
        a = self.p.jo[joint][1 if tail else 0][None]
        return to_b(self.q.apply(pts=a, W=self.bone(bone or joint)))[0] + self.shift

    def carry(self, pts_b, bone="head"):
        """Points fixed to a bone, from the resting body (Blender metres) to the room."""
        P = np.asarray(pts_b).reshape(-1, 3)
        dm = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1) * 10
        M = self.M[rig()["order"].index(bone)]
        o = dm @ M[:3, :3].T + M[:3, 3]
        return (to_b(o) + self.shift).reshape(np.shape(pts_b))

    def key(self, name, delta_dm):
        """A movement given in the resting body, seen in this pose."""
        self.keys[name] = to_b(self.q.apply(pts=self.p.dm + delta_dm)) + self.shift

    def movements(self):
        d = np.zeros_like(self.p.dm)
        for s in ("left", "right"):
            i, x = target(f"expression/units/asian/eye-{s}-closure")
            d[i] += x
        if self.p.scan:
            d[self.p.n0:] = self.p.moved("eyeBlink_L", "eyeBlink_R")
        self.key("blink", d)
        # a breath: the chest lifts and widens, the belly swells
        v, jo = self.p.dm, self.p.jo
        c = jo["spine01"][0] + [0, -.2, .9]
        b = jo["spine04"][0] + [0, .3, 1.0]
        W, od = rig()["W"], rig()["order"]
        limb = W[:, [i for i, n in enumerate(od) if re.match("upperarm|lowerarm|wrist|finger|meta|upperleg|lowerleg|foot|toe|head|jaw|oris|eye|orbic|oculi|levator|temporalis|risorius|special|tongue", n)]].sum(1)
        gc = np.exp(-(((v - c) / [2.0, 1.5, 2.6]) ** 2).sum(1))
        gb = np.exp(-(((v - b) / [1.7, 1.3, 2.4]) ** 2).sum(1))
        out = v - jo["spine02"][0]
        out[:, 1] = 0
        out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-6
        k = (1 - limb)[:, None]
        br = k * (out * (gc * .055 + gb * .075)[:, None] + np.array([0, .05, .02]) * gc[:, None])
        arms = W[:, [i for i, n in enumerate(od) if re.match("clavicle|shoulder", n)]].sum(1)[:, None]
        br += arms * np.array([0, .035, .01])
        self.key("breath", br)
        i, x = target("expression/units/asian/mouth-open")
        d = np.zeros_like(v)
        d[i] += x * .35
        if self.p.scan:
            d[self.p.n0:] = self.p.moved("jawOpen", k=.22) + self.p.moved("mouthLowerDown_L", "mouthLowerDown_R", k=.25)
        self.key("speak", d)

    def whole(self):
        p = self.p
        ex = np.concatenate([p.rest, p.ex], 1)
        m = refine(self.posed, p.f, p.uv, p.part, self.level, ex)
        m["rest"], m["mask"] = m["extra"][:, :3], m["extra"][:, 3:]
        m["d"] = {k: refine(P, p.f, p.uv, p.part, self.level)["v"] - m["v"] for k, P in self.keys.items()}
        m["n"] = normals(m["v"], tris(m["f"], m["uv"])[0])
        self.m = m
        return m

    def cut(self, faces, name, mat):
        """Part of the skin as an object for the oven, and its arrays for the page (split where the mapping splits)."""
        m = self.m
        f, uv = m["f"][faces], m["uv"][faces]
        used, inv = np.unique(f, return_inverse=True)
        o = raw(name, m["v"][used], inv.reshape(-1, 4), uv, mat)
        o.data.normals_split_custom_set_from_vertices(m["n"][used].tolist())
        key = np.concatenate([f.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 65535).astype(int)], 1)
        _, first, iv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        vi = f.reshape(-1)[first]
        q = iv.reshape(-1, 4)
        idx = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        a = dict(v=m["v"][vi], n=m["n"][vi], uv=uv.reshape(-1, 2)[first], idx=idx.reshape(-1), d={k: x[vi] for k, x in m["d"].items()}, rest=m["rest"][vi])
        return o, a

    def follow(self, v, k="breath"):
        """How a garment moves with the skin under it."""
        b = self.m["part"] == 1
        used = np.unique(self.m["f"][b])
        d, i = cKDTree(self.m["v"][used]).query(v, k=6)
        w = 1 / (d + .004)
        return (self.m["d"][k][used][i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1)


def carry_skin(F, S, parts=(1,)):
    """Hairs on the limbs, moved with the skin they grow from (their resting place to the pose)."""
    p = F.p
    k = np.unique(p.f[np.isin(p.part, parts)])
    _, i = cKDTree(p.rest[k]).query(S[:, 0], k=4)
    W = rig()["W"][k[i]].mean(1)
    n = S.shape[1]
    P = S.reshape(-1, 3)
    dm = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1) * 10
    return (to_b(F.q.apply(pts=dm, W=np.repeat(W, n, 0))) + F.shift).reshape(S.shape)


def lenses(F):
    """Thin curved lenses for his frames: (verts, tris) in the resting place."""
    V, T = [], []
    for sx in (-1, 1):
        e = F.eye["L" if sx > 0 else "R"]
        c = L([sx * .0325, F.nose[1] + .0135, e[2] - .001])
        a = np.linspace(0, 2 * np.pi, 41)[:-1]
        x = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .72 * .0232
        z = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .72 * .0165
        b = len(V)
        for r in np.linspace(0, 1, 7):
            for i in range(40):
                X, Z = x[i] * r, z[i] * r
                V.append([c[0] + X, c[1] + ((X * sx + .02) / .045) ** 2 * .006 - .0022 * (1 - r * r), c[2] + Z])
        for k in range(6):
            for i in range(40):
                j = (i + 1) % 40
                T += [[b + k * 40 + i, b + (k + 1) * 40 + i, b + (k + 1) * 40 + j], [b + k * 40 + i, b + (k + 1) * 40 + j, b + k * 40 + j]]
    return np.array(V), np.array(T)


def skin_material(name, base_, sss=.0014):
    m = material(name, picture=base_ + "_col.png", rough=None)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    for suffix, sock in (("_rgh", "Roughness"),):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = img(base_ + suffix + ".png", True)
        nt.links.new(n.outputs[0], b.inputs[sock])
    b.inputs["Subsurface Weight"].default_value = 1
    b.inputs["Subsurface Radius"].default_value = (1, .35, .18)
    b.inputs["Subsurface Scale"].default_value = sss
    return m


def curves(name, S, width, colour, grey=0, rough=.35):
    n, k = S.shape[:2]
    c = bpy.data.hair_curves.new(name)
    c.add_curves([k] * n)
    c.attributes["position"].data.foreach_set("vector", S.astype(np.float32).reshape(-1))
    a = c.attributes.new("radius", "FLOAT", "POINT")
    t = np.linspace(0, 1, k)
    a.data.foreach_set("value", np.tile(width / 2 * (1 - .6 * t ** 2), n).astype(np.float32))
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = rough
    c.materials.append(m)
    return o


def glasses(F):
    """Thin metal frames that sit on his nose and ears; resting place."""
    gun = material("gunmetal", col=(.10, .095, .09), rough=.28, metal=1)
    o = []
    for sx in (-1, 1):
        e = F.eye["L" if sx > 0 else "R"]
        c = L([sx * .0325, F.nose[1] + .0135, e[2] - .001])
        a = np.linspace(0, 2 * np.pi, 41)[:-1]
        rx, rz = .0235, .0168
        x = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .72 * rx
        z = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .72 * rz
        y = c[1] + ((x * sx + .02) / .045) ** 2 * .006
        o.append(tube(np.stack([c[0] + x, y, c[2] + z], 1), .00085, gun, 8, closed=True))
        h = c + [sx * (rx + .001), .0055, .006]
        ear = L([sx * .0735, e[1] + .082, e[2] + .004])
        t = np.linspace(0, 1, 14)[:, None]
        arm = h + (ear - h) * t + L([sx * .0065, 0, 0]) * np.sin(np.pi * t)
        o.append(tube(np.concatenate([arm, [ear + [0, .014, -.008], ear + [-sx * .002, .024, -.026]]]), .0008, gun, 7))
        o.append(tube([c + [-sx * (rx - .002), .001, .002], c + [-sx * (rx + .002), .006, -.004], c + [-sx * (rx + .000), .009, -.010]], .0006, gun, 6))
    y = F.nose[1] + .011
    ez = F.eye["L"][2]
    o.append(tube([[-.0085, y + .001, ez + .002], [0, y - .003, ez + .005], [.0085, y + .001, ez + .002]], .0009, gun, 8))
    return o
