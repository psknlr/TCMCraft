"""Clothes cut from the body's own surface, then let fall on it as cloth."""
from folk import *
from posing import *
import kit as K


def soften(v, f, n, keep=None, k=.5):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    c = np.bincount(e[:, 0], minlength=len(v))[:, None]
    v = v.copy()
    for _ in range(n):
        a = np.zeros_like(v)
        for i in range(3):
            a[:, i] = np.bincount(e[:, 0], v[e[:, 1], i], len(v))
        w = v + k * (a / np.maximum(c, 1) - v)
        if keep is not None:
            w[keep] = v[keep]
        v = w
    return v


def edges(f):
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True)
    return u[c == 1]


def loops(f):
    """Boundary loops as ordered vertex lists."""
    e = edges(f)
    nx = {}
    for a, b in e:
        nx.setdefault(a, []).append(b)
        nx.setdefault(b, []).append(a)
    seen, out = set(), []
    for s in nx:
        if s in seen:
            continue
        l, c, p = [s], s, None
        seen.add(s)
        while True:
            q = [x for x in nx[c] if x != p and x not in seen]
            if not q:
                break
            p, c = c, q[0]
            seen.add(c)
            l.append(c)
        out.append(l)
    return sorted(out, key=len, reverse=True)


class Outfit:
    """The posed body, finely divided, with each vertex's resting place kept beside it."""
    def __init__(self, person, posed_dm, level=1):
        self.p = person
        P = to_b(posed_dm)
        m = person.refined([1, 2, 3], level, P, np.concatenate([person.rest, person.ex], 1))
        self.v, self.f, self.uv = m["v"], m["f"], m["uv"]
        self.rest = m["extra"][:, :3]
        self.arm = m["extra"][:, 3 + person.names.index("arm")]
        self.part = m["part"]
        self.n = normals(self.v, tris(self.f, self.uv)[0])
        self.J = {k: (to_b(a), to_b(b)) for k, (a, b) in person.jo.items()}

    def piece(self, faces, gap, soft=8, grow=0.0):
        f = self.f[faces]
        used, inv = np.unique(f, return_inverse=True)
        f = inv.reshape(-1, 4)
        v = self.v[used] + self.n[used] * gap
        v = soften(v, f, soft)
        v = v + self.n[used] * grow
        for l in loops(f):              # a cut edge, not the body's own mesh, ends each sleeve and hem
            l = np.array(l)
            for _ in range(60):
                v[l] = v[l] * .5 + (v[np.roll(l, 1)] + v[np.roll(l, -1)]) * .25
        return v, f, self.uv[faces], used


def fall(name, v, f, body_v, body_f, frames=30, pin=None, shrink=-.04, mass=.25, bend=.6, stiff=12, air=2, gravity=1.0, thick=.004, extra=()):
    """Blender's cloth: the garment, a little too big for him, settles under its weight against the body."""
    import bpy
    sc = bpy.context.scene
    b = K.raw("collider", body_v, body_f, np.zeros((len(body_f), 4, 2)), K.material("none", col=(.5, .5, .5)))
    cm = b.modifiers.new("c", "COLLISION")
    b.collision.thickness_outer = thick
    b.collision.cloth_friction = 12
    cols = [b]
    o = K.raw(name, v, f, np.zeros((len(f), f.shape[1], 2)), K.material("none", col=(.5, .5, .5)))
    if pin is not None:
        g = o.vertex_groups.new(name="pin")
        for i, w in enumerate(pin):
            if w > 0:
                g.add([i], float(w), "REPLACE")
    c = o.modifiers.new("cloth", "CLOTH")
    s = c.settings
    s.quality = 6
    s.mass, s.air_damping = mass, air
    s.tension_stiffness = s.compression_stiffness = stiff
    s.shear_stiffness = stiff * .5
    s.bending_stiffness = bend
    s.shrink_min = shrink
    s.effector_weights.gravity = gravity
    if pin is not None:
        s.vertex_group_mass = "pin"
    c.collision_settings.distance_min = thick
    c.collision_settings.collision_quality = 3
    c.point_cache.frame_start, c.point_cache.frame_end = 1, frames + 1
    sc.frame_start, sc.frame_end = 1, frames + 1
    for fr in range(1, frames + 1):
        sc.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg).to_mesh()
    r = np.zeros(len(e.vertices) * 3, np.float32)
    e.vertices.foreach_get("co", r)
    r = r.reshape(-1, 3).astype(float)
    sc.frame_set(1)
    for x in (o, b):
        bpy.data.objects.remove(x)
    return r


def cloth_uv(v, f, size):
    """Lay the weave over a garment: angle round it and height, in metres."""
    c = v.mean(0)
    q = v[f]
    a = np.arctan2(q[..., 0] - c[0], -(q[..., 1] - c[1]))
    a = a[:, :1] + (a - a[:, :1] + np.pi) % (2 * np.pi) - np.pi
    return np.stack([a * .16 / size, q[..., 2] / size], -1)


def collar(O, loop_pts, up=.027, down=.036, out=.004, opening=15):
    """A turned-down collar round the neck: stands `up`, folds over, falls `down`; open at the throat."""
    c = loop_pts.mean(0)
    a = np.degrees(np.arctan2(loop_pts[:, 0] - c[0], -(loop_pts[:, 1] - c[1])))
    o = np.argsort(a)
    a, P = a[o], loop_pts[o]
    A = np.linspace(opening * .5, 360 - opening * .5, 73)
    aa = np.concatenate([a, a + 360, a + 720]) - 0
    PP = np.concatenate([P, P, P])
    ring = np.stack([np.interp(A + 360 if a.min() < 0 else A, aa + (0 if a.min() >= 0 else 0), PP[:, k]) for k in range(3)], 1)
    for _ in range(14):
        ring[1:-1] = (ring[:-2] + 2 * ring[1:-1] + ring[2:]) / 4
    rad = ring - c
    rad[:, 2] = 0
    rad /= np.linalg.norm(rad, axis=1, keepdims=True)
    ring = ring - rad * .005
    t = np.linspace(0, 1, 73)
    tip = 1 + .55 * np.exp(-(np.minimum(t, 1 - t) / .06) ** 2)
    prof = [(0.000, 0.0), (-.001, .4), (-.002, .8), (0.000, 1.0), (.004, .98), (.0075, .75)]
    rows = [ring + rad * (dx) + np.array([0, 0, 1]) * up * h for dx, h in prof]
    for k in (.3, .65, 1.0):
        rows.append(ring + rad * (.009 + .012 * k)[None] if False else ring + rad * (.009 + .013 * k) + np.array([0, 0, 1])[None] * (up * .75 - (down * tip)[:, None] * k))
    V = np.concatenate(rows)
    n = 73
    F = [[r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i] for r in range(len(rows) - 1) for i in range(n - 1)]
    return V, np.array(F)


def placket(s, z1, long=.15, w=.030):
    """The button strip down the front of the shirt, lying on the cloth, with its buttons: (verts, faces, button places)."""
    k = s[(np.abs(s[:, 0]) < .035)]
    k = k[k[:, 1] < np.median(k[:, 1])]
    t = cKDTree(k[:, [0, 2]])
    zs = np.linspace(z1, z1 - long, 26)
    def y(x, z):
        d, i = t.query([x, z], k=6)
        q = 1 / (d + 1e-4)
        return (k[i, 1] * q).sum() / q.sum()
    rows = []
    for z in zs:
        c = [y(x, z) for x in (-w / 2, 0, w / 2)]
        rows += [[-w / 2, c[0] + .001, z], [-w / 2 + .001, c[0] - .0022, z], [0, c[1] - .0026, z], [w / 2 - .001, c[2] - .0022, z], [w / 2, c[2] + .001, z]]
    V = np.array(rows)
    F = [[a * 5 + i, a * 5 + i + 1, (a + 1) * 5 + i + 1, (a + 1) * 5 + i] for a in range(25) for i in range(4)]
    return V, np.array(F)[:, ::-1], [(0, y(0, z) - .0042, z) for z in (z1 - .020, z1 - .075, z1 - .130)]


def regions(O):
    """Which faces are arm and how far down it, where the hips and the neck are, in the resting body."""
    J, r = O.J, O.rest[O.f].mean(1)
    sh, el = J["upperarm01.L"][0], J["lowerarm01.L"][0]
    def along(s):
        a, b = sh * [s, 1, 1], el * [s, 1, 1]
        return ((r - a) @ (b - a)) / ((b - a) @ (b - a))
    sl = np.where(r[:, 0] > 0, along(1), along(-1))
    hip, neck = J["upperleg01.L"][0][2], J["neck01"][0]
    arm = (np.abs(r[:, 0]) > abs(sh[0]) * .95) & (sl > 0) & ((r[:, 2] > hip + .16) | (O.arm[O.f].mean(1) > .3))
    return J, r, sl, arm, hip, neck


def shirt(O, sleeve=.64, gap=.013, hem=.02, frames=34, neck_out=.012, shrink=-.05):
    J, r, sl, arm, hip, neck = regions(O)
    nz = neck[2] + neck_out + (r[:, 1] - neck[1]) * .55
    k = ((~arm & (r[:, 2] > hip + hem) & (r[:, 2] < np.where(np.abs(r[:, 0]) < .09, nz, 9))) | (arm & (sl < sleeve))) & (O.part == 1)
    v, f, _, _ = O.piece(k, gap, 60, .008)
    lp = loops(f)
    top = max(lp, key=lambda l: v[l][:, 2].mean())
    pin = np.clip(1 - cKDTree(v[top]).query(v)[0] / .03, 0, 1)
    s = fall("shirt", v, f, O.v, O.f, frames, pin, shrink)
    return s, f, s[top]


def trousers(O, waist=.075, gap=.009, frames=26, ankle=.02):
    J, r, sl, arm, hip, neck = regions(O)
    k = ~arm & (r[:, 2] < hip + waist) & (r[:, 2] > J["foot.L"][0][2] + ankle) & (O.part == 1) & (O.arm[O.f].mean(1) < .1)
    v, f, _, used = O.piece(k, gap, 8, .003)
    pin = smooth(hip + waist - .045, hip + waist - .015, O.rest[used, 2])
    return fall("trousers", v, f, O.v, O.f, frames, pin, -.05, mass=.35, bend=2), f


def shorts(O, leg=.11, gap=.010, frames=22):
    """Loose exam shorts, face down: high on his left hip, folded down on the right to uncover the buttock point."""
    J, r, sl, arm, hip, neck = regions(O)
    wl = lambda x: hip + .030 - .085 * smooth(.03, -.12, x)
    kz = J["lowerleg01.L"][0][2]
    k = ~arm & (r[:, 2] < wl(r[:, 0])) & (r[:, 2] > kz + leg) & (O.part == 1) & (O.arm[O.f].mean(1) < .1)
    v, f, _, used = O.piece(k, gap, 10, .004)
    q = O.rest[used]
    pin = smooth(.050, .012, wl(q[:, 0]) - q[:, 2])
    s = fall("shorts", v, f, O.v, O.f, frames, pin, -.07, mass=.3, bend=1.2)
    a = np.arctan2(q[:, 0] - np.sign(q[:, 0]) * .1, -q[:, 1])
    uv = np.stack([np.unwrap(a[f], axis=1) * .11, q[f][..., 2]], -1) / K.SIZE["linen"]
    return s, f, uv


def hang(name, v, f, m, th=.0012, sub=1):
    o = K.raw(name, v, f, cloth_uv(v, f, K.SIZE[m.split("|")[0]] if isinstance(m, str) else .05), m)
    if th:
        a = o.modifiers.new("s", "SOLIDIFY")
        a.thickness, a.offset = th, 1
    if sub:
        b = o.modifiers.new("u", "SUBSURF")
        b.levels = b.render_levels = sub
    return o
