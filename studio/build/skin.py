"""A living person's skin on MakeHuman's body: finer mesh, charts, and painted colour, relief and gloss.

Colour is a two-pigment model: melanin and haemoglobin over a pale dermis, each varying over the body as it does in
life (cheeks, nose, ears and lips redder; eyelids, neck and forearms browner), then moles, freckles, veins, pores,
wrinkles and shaved beard. Everything here is computed. The heads' skin comes from photographs instead: photo.py."""
import numpy as np, bpy
from person import *
from fields import *

L = np.array


def to_b(p):
    """MakeHuman dm, y up -> Blender metres, z up (facing -y)."""
    p = np.asarray(p) / 10
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def pieces(uf, n):
    """MakeHuman's separate charts, told apart by how they hang together and how many faces they have."""
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    r, c = np.concatenate([uf[:, i] for i in range(4)]), np.concatenate([uf[:, (i + 1) % 4] for i in range(4)])
    _, l = connected_components(sp.coo_matrix((np.ones(len(r)), (r, c)), (n, n)), directed=False)
    l = l[uf[:, 0]]
    kind = {3116: 0, 3938: 1, 1598: 2, 1072: 3, 398: 4, 293: 5}
    return np.array([kind[k] for k in np.bincount(l)[l]])


def squeeze(w, at=.80, to=.22):
    """Give the neck most of a trunk that a shirt covers."""
    return np.where(w < at, w / at * to, to + (w - at) / (1 - at) * (1 - to))


# Where each piece lies on the body's sheet: the room goes to the skin that shows. `turned` boxes run the limb across.
LAYOUT = {
    "whole": dict(trunk=(0.0, 0.40, 1.0, 1.0), arms=((0.0, 0.2, 0.25, 0.4), (0.25, 0.2, 0.5, 0.4)), legs=((0.5, 0.0, 0.75, 0.4), (0.75, 0.0, 1.0, 0.4)), hands=((0.03, 0.005, .19), (0.28, 0.005, .19))),
    "seated": dict(trunk=(0.0, 0.79, 0.86, 1.0), neck=True, turned=True, arms=((0.0, 0.51, 0.5, 0.78), (0.5, 0.51, 1.0, 0.78)), legs=((0.87, 0.80, 0.93, 1.0), (0.94, 0.80, 1.0, 1.0)), hands=((0.01, 0.01, .485), (0.505, 0.01, .485))),
    "hand": dict(trunk=(0.78, 0.40, 0.99, 0.55), turned=True, arms=((0.78, 0.60, 0.99, 0.70), (0.0, 0.76, 1.0, 1.0)), legs=((0.78, 0.22, 0.88, 0.38), (0.89, 0.22, 0.99, 0.38)), hands=((0.78, 0.01, .18), (0.005, 0.005, .74))),
}


def charts(v, layout="whole"):
    """uv per face corner and part per face: 0 head (its own map), 1 body, 2 hands, 3 feet, 4 mouth inside."""
    lay = LAYOUT[layout]
    b = base()
    g = group_faces("body")
    f, uf, vt = b["f"][g], b["fuv"][g], b["vt"]
    uv = vt[uf]
    c = uv.mean(1)
    part = pieces(uf, len(vt))
    out = np.zeros((len(f), 4, 2))
    h = part == 0
    # the head's map: the MakeHuman chart fills 0..0.8 of the width; ears beside it
    out[h] = (uv[h] - [0.641, 0.149]) / [0.669, 0.669] * 0.98 + 0.01
    e = part == 5
    left = c[:, 0] < 0.08
    for s, ox in ((left, 0.56), (~left, 0.78)):
        m = e & s
        lo = uv[m].reshape(-1, 2).min(0)
        out[m] = (uv[m] - lo) / 0.0862 * 0.21 + [ox, 0.01 if False else 0.0]
    # body: cylinders round the trunk, the arms and the legs in the resting pose
    r, jo = rig(), joints(v)
    W = r["W"]
    def grp(pat):
        return W[:, [i for i, n in enumerate(r["order"]) if re.match(pat, n)]].sum(1)
    aL, aR = grp(r"(upperarm|lowerarm|wrist|metacarpal|finger).*L$"), grp(r"(upperarm|lowerarm|wrist|metacarpal|finger).*R$")
    lL, lR = grp(r"(upperleg|lowerleg|foot|toe).*L$"), grp(r"(upperleg|lowerleg|foot|toe).*R$")
    lim = np.stack([np.full(len(v), 0.5), aL, aR, lL, lR], 1)
    fl = lim[f].mean(1).argmax(1)
    bd = part == 1
    def tube(m, pts, box, turned=False, neck=False):
        P = v[f[m]]
        pts = L(pts)
        best = np.full(P.shape[:2], 1e9)
        s, ang = np.zeros(P.shape[:2]), np.zeros(P.shape[:2])
        acc = 0
        for a, c2 in zip(pts[:-1], pts[1:]):
            d = c2 - a
            ln = np.linalg.norm(d)
            d = d / ln
            t = (P - a) @ d
            q = P - a - np.clip(t, 0, ln)[..., None] * d
            dist = np.linalg.norm(q, axis=-1)
            z = L([0, 0, 1.0]) - d * d[2]
            z /= np.linalg.norm(z)
            x = np.cross(d, z)
            k = dist < best
            best[k] = dist[k]
            s[k] = (acc + np.clip(t, -2 if acc == 0 else 0, ln + 2))[k]
            ang[k] = np.arctan2(q @ x, q @ z)[k]
            acc += ln
        # one turn per face: bring the corners to the same side of the seam
        ref = ang[:, :1]
        ang = ref + (ang - ref + np.pi) % (2 * np.pi) - np.pi
        over = ang.mean(1) > np.pi
        ang[over] -= 2 * np.pi
        lo, hi = s.min(), s.max()
        u = (ang + np.pi) / (2 * np.pi)
        w = (s - lo) / (hi - lo)
        x0, y0, x1, y1 = box
        if neck:
            w = squeeze(w)
        if turned:
            u, w = w, 1 - u
        return np.stack([x0 + (0.03 + u * 0.94) * (x1 - x0), y0 + (0.01 + w * 0.98) * (y1 - y0)], -1)
    sp = [jo["spine05"][0] - [0, 1.2, 0], jo["neck01"][1]]
    sp = [[0, sp[0][1], 0.2], [0, sp[1][1] + 0.6, 0.1]]
    out[bd & (fl == 0)] = tube(bd & (fl == 0), sp, lay["trunk"], neck=lay.get("neck", False))
    for k, s, box in ((1, "L", lay["arms"][0]), (2, "R", lay["arms"][1]), (3, "L", lay["legs"][0]), (4, "R", lay["legs"][1])):
        m = bd & (fl == k)
        pts = [jo[f"upperarm01.{s}"][0], jo[f"lowerarm01.{s}"][0], jo[f"wrist.{s}"][0]] if k < 3 else [jo[f"upperleg01.{s}"][0], jo[f"lowerleg01.{s}"][0], jo[f"foot.{s}"][0]]
        out[m] = tube(m, pts, box, k < 3 and lay.get("turned", False))
    hand = part == 2
    left = c[:, 0] > 0.5621
    for s, (ox, oy, k) in ((left, lay["hands"][0]), (~left, lay["hands"][1])):
        m = hand & s
        lo = uv[m].reshape(-1, 2).min(0)
        out[m] = (uv[m] - lo) / 0.194 * k + [ox, oy]
    return f, out, part


def masks(v):
    """Where things are on this face and body, read off the targets that move them."""
    def m(*names, p=1.0):
        a = np.zeros(len(v))
        for n in names:
            i, d = target(n)
            k = np.linalg.norm(d, axis=1)
            a[i] = np.maximum(a[i], k / k.max())
        return a ** p
    both = lambda n: [n.replace("@", s) for s in ("l-", "r-")]
    return dict(
        lips=m("mouth/mouth-upperlip-volume-incr", "mouth/mouth-lowerlip-volume-incr"),
        ear=m(*both("ears/@ear-scale-incr")),
        bag=m(*both("eyes/@eye-bag-incr")),
        lid=m("expression/units/asian/eye-left-closure", "expression/units/asian/eye-right-closure"),
        cheek=m(*both("cheek/@cheek-volume-incr")),
        nose=m("nose/nose-volume-incr", "nose/nose-flaring-incr", "nose/nose-point-width-incr"),
    )


def refine(v, faces, uv, part, levels, extra=None):
    """Catmull-Clark in Blender. extra: per-vertex columns carried along (weights, masks, morphs). -> dict of arrays."""
    fine = np.isin(part, [0, 4, 5, 6, 7, 8]) & (faces.max(1) >= len(base()["v"]))        # a scanned head is fine enough at one
    if fine.any() and not fine.all():
        a = refine(v, faces[~fine], uv[~fine], part[~fine], levels, extra)
        b = refine(v, faces[fine], uv[fine], part[fine], 1, extra)
        b["f"] = b["f"] + len(a["v"])
        return {k: np.concatenate([a[k], b[k]]) for k in a}
    if fine.any():
        levels = 1
    used, inv = np.unique(faces, return_inverse=True)
    f = inv.reshape(faces.shape)
    three = f[:, 3] == f[:, 2]
    polys = [q[:3] if t else q for q, t in zip(f.tolist(), three)]
    corner = np.ones(f.shape, bool)
    corner[three, 3] = False
    def run(P):
        me = bpy.data.meshes.new("r")
        me.from_pydata(P.tolist(), [], polys)
        lay = me.uv_layers.new(name="uv")
        lay.data.foreach_set("uv", uv[corner].reshape(-1).astype(np.float32))
        at = me.attributes.new("part", "INT", "FACE")
        at.data.foreach_set("value", part.astype(np.int32))
        o = bpy.data.objects.new("r", me)
        bpy.context.scene.collection.objects.link(o)
        md = o.modifiers.new("s", "SUBSURF")
        md.levels = md.render_levels = levels
        md.uv_smooth = "PRESERVE_BOUNDARIES"
        md.boundary_smooth = "ALL"
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m2 = e.to_mesh()
        n, k = len(m2.vertices), len(m2.polygons)
        co = np.zeros(n * 3, np.float32)
        m2.vertices.foreach_get("co", co)
        vi = np.zeros(k * 4, np.int32)
        m2.loops.foreach_get("vertex_index", vi)
        u2 = np.zeros(k * 8, np.float32)
        m2.uv_layers[0].data.foreach_get("uv", u2)
        pt = np.zeros(k, np.int32)
        m2.attributes["part"].data.foreach_get("value", pt)
        e.to_mesh_clear()
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
        return co.reshape(-1, 3), vi.reshape(-1, 4), u2.reshape(-1, 4, 2), pt
    P, F, U, T = run(v[used])
    out = dict(v=P.astype(np.float64), f=F, uv=U, part=T)
    if extra is not None:
        E = extra[used]
        cols = []
        for k in range(0, E.shape[1], 3):
            c = E[:, k:k + 3]
            c = np.pad(c, ((0, 0), (0, 3 - c.shape[1])))
            cols.append(run(c)[0])
        out["extra"] = np.concatenate(cols, 1)[:, :E.shape[1]]
    return out


def normals(v, tri):
    n = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]])
    o = np.zeros_like(v)
    for k in range(3):
        np.add.at(o, tri[:, k], n)
    return o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-12)


def tris(f, uv):
    return np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]), np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])


def relief(height, P, mask):
    """Tangent-space normal map from a height field (metres) over a chart whose texels sit at P (metres). The frame is
    the chart's own (u right, v up), as the renderer rebuilds it from derivatives."""
    gy = lambda a: np.gradient(a, axis=0)
    gx = lambda a: np.gradient(a, axis=1)
    du = np.linalg.norm(np.stack([gx(P[..., k]) for k in range(3)], -1), axis=-1)
    dv = np.linalg.norm(np.stack([gy(P[..., k]) for k in range(3)], -1), axis=-1)
    du = np.clip(du, 2e-5, 4e-3)
    dv = np.clip(dv, 2e-5, 4e-3)
    nx, ny = -gx(height) / du, gy(height) / dv
    lim = 1.2
    nx, ny = np.clip(nx, -lim, lim), np.clip(ny, -lim, lim)
    n = np.stack([nx, ny, np.ones_like(nx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    n[~mask] = [0, 0, 1]
    return n
