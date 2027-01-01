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
        # a stray hole of a few faces inside the garment would pull itself to a point: close it
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        out = np.flatnonzero(~faces)
        fo = self.f[out]
        V = len(self.v)
        g = coo_matrix((np.ones(fo.size), (np.repeat(np.arange(len(fo)), 4), fo.ravel())), (len(fo), V)).tocsr()
        _, lab = connected_components(g @ g.T, directed=False)
        faces = faces.copy()
        faces[out[np.bincount(lab)[lab] < 40]] = True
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


def fall(name, v, f, body_v, body_f, frames=30, pin=None, shrink=-.04, mass=.25, bend=.6, stiff=12, air=2, gravity=1.0, thick=.004, extra=(), quality=6):
    """Blender's cloth: the garment, a little too big for him, settles under its weight against the body."""
    import bpy
    sc = bpy.context.scene
    b = K.raw("collider", body_v, body_f, np.zeros((len(body_f), 4, 2)), K.material("none", col=(.5, .5, .5)))
    b.modifiers.new("c", "COLLISION")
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
    s.quality = quality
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
    r = np.zeros(len(v) * 3, np.float32)
    for fr in range(1, frames + 1):
        sc.frame_set(fr)
        if fr % 3 and fr < frames:
            continue
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        e.vertices.foreach_get("co", r)
        wild = np.abs(r.reshape(-1, 3) - v).max() > .30
        if wild:
            break
    r = r.reshape(-1, 3).astype(float)
    sc.frame_set(1)
    for x in (o, b):
        bpy.data.objects.remove(x)
    if wild and quality < 40:       # the solver came apart on this body: finer steps
        print("cloth", name, "again with steps", quality * 2, "at frame", fr, flush=True)
        return fall(name, v, f, body_v, body_f, frames, pin, shrink, mass, bend, stiff, air, gravity, thick, extra, quality * 2)
    if wild:
        raise RuntimeError("the cloth will not settle")
    return r


def hems(v, f, reach=.028, wide=.018, th=.0013, skip=()):
    """Turned, stitched hems: each cut edge made a smooth closed line with the cloth near it eased to match, then a band
    of double cloth folded over it. Returns the eased garment and the bands (verts, faces)."""
    v = v.copy()
    n = normals(v, np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]))
    bands = []
    for q, l in enumerate(loops(f)):
        if q in skip or len(l) < 20:
            continue
        l = np.array(l)
        c = np.fft.rfft(v[l], axis=0)
        c[4:] = 0
        new = np.fft.irfft(c, len(l), axis=0)
        d = new - v[l]
        e, i = cKDTree(v[l]).query(v)
        w = smooth(reach, 0, e)
        v += d[i] * w[:, None]
        # inwards along the cloth from the edge
        e2, j = cKDTree(v).query(new)
        cen = v[e < reach * 1.6].mean(0) - new.mean(0)
        ax = cen - 0
        ax /= np.linalg.norm(ax) + 1e-9
        rows = []
        t = cKDTree(v)
        for s_, o_ in ((0, .2), (-.0006, 1.0), (.004, 1.25), (wide * .5, 1.2), (wide - .001, 1.15), (wide, .15)):
            p = new + ax * s_
            _, k = t.query(p, k=5)
            nn = n[k].mean(1)
            nn /= np.linalg.norm(nn, axis=1, keepdims=True)
            b = v[k].mean(1)
            p = p - nn * ((p - b) * nn).sum(1, keepdims=True) + nn * th * o_
            c = np.fft.rfft(p, axis=0)
            c[6:] = 0
            rows.append(np.fft.irfft(c, len(p), axis=0))
        m = len(l)
        V = np.concatenate(rows)
        F = np.array([[r * m + a, r * m + (a + 1) % m, (r + 1) * m + (a + 1) % m, (r + 1) * m + a] for r in range(len(rows) - 1) for a in range(m)])
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]])
        if (fn * (V[F].mean(1) - V.mean(0))).sum() < 0:
            F = F[:, ::-1]
        bands.append((V, F))
    return v, bands


def contour(v, f, d, ok=None):
    """Where a field over the garment's corners is nought: its lines, longest first, each an ordered run of points."""
    t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    if ok is not None:
        t = t[ok[t].all(1)]
    t = t[(d[t].min(1) < 0) & (d[t].max(1) >= 0)]
    P, link = {}, {}
    for a, b, c in t:
        ends = []
        for i, j in ((a, b), (b, c), (c, a)):
            if (d[i] < 0) != (d[j] < 0):
                k = (min(i, j), max(i, j))
                w = d[k[0]] / (d[k[0]] - d[k[1]])
                P[k] = v[k[0]] * (1 - w) + v[k[1]] * w
                ends.append(k)
        if len(ends) == 2:
            link.setdefault(ends[0], []).append(ends[1])
            link.setdefault(ends[1], []).append(ends[0])
    seen, out = set(), []
    for s0 in sorted(link, key=lambda k: len(link[k])):     # open ends first
        if s0 in seen:
            continue
        run, c = [s0], s0
        seen.add(s0)
        while True:
            q = [x for x in link[c] if x not in seen]
            if not q:
                break
            c = q[0]
            seen.add(c)
            run.append(c)
        out.append(np.array([P[k] for k in run]))
    return sorted(out, key=lambda c: -np.linalg.norm(np.diff(c, axis=0), axis=1).sum())


def even(c, step=.004, soft=10, closed=False):
    """A run of points at an even step, eased."""
    if closed:
        c = np.concatenate([c, c[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    t = np.linspace(0, s[-1], max(4, int(s[-1] / step)))
    c = np.stack([np.interp(t, s, c[:, k]) for k in range(3)], 1)
    for _ in range(soft):
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    return c


def seam(c, v, f, wide=.0062, high=.0010, base=.0009, flip=False):
    """Two panels joined: the allowance pressed to one side under the cloth lifts it in a low step. Returns the strip and
    the line its top-stitching follows, with the cloth's normal there."""
    n = normals(v, np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]))
    c = even(c)
    d, i = cKDTree(v).query(c, k=6)
    w = 1 / (d + 1e-4)
    nn = (n[i] * w[..., None]).sum(1)
    for _ in range(6):
        nn[1:-1] = (nn[:-2] + 2 * nn[1:-1] + nn[2:]) / 4
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    tg = np.gradient(c, axis=0)
    tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    b = np.cross(nn, tg) * (-1 if flip else 1)
    prof = [(0.0006, -.0009), (0.0, high * .8), (-.0006, high), (-wide * .5, high * .75), (-wide, high * .15), (-wide - .0012, -.0006)]
    V = np.concatenate([c + b * x + nn * (base + y) for x, y in prof])
    m = len(c)
    F = np.array([[r * m + a, r * m + a + 1, (r + 1) * m + a + 1, (r + 1) * m + a] for r in range(len(prof) - 1) for a in range(m - 1)])
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]])
    if (fn * nn[F[:, 0] % m]).sum() < 0:
        F = F[:, ::-1]
    return (V, F), (c - b * wide * .55 + nn * (base + high * .72), nn)


def stitches(c, n, pitch=.0028, long=.0020, th=.00032):
    """A row of machine stitches lying along a line: (verts, normals, tris)."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    t = np.arange(pitch * .5, s[-1] - pitch * .5, pitch)
    at = lambda q, a: np.stack([np.interp(q, s, a[:, k]) for k in range(3)], 1)
    A, B, N = at(t - long / 2, c), at(t + long / 2, c), at(t, n)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    M = (A + B) / 2 + N * th * .9
    X = np.cross(N, B - A)
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    V, NN, T = [], [], []
    for P, k in ((A - N * th * .4, 0.7), (M, 1.0), (B - N * th * .4, 0.7)):
        for a in (-1.0, 0.0, 1.0):
            V.append(P + X * a * th * k + N * th * k * (1 - abs(a)))
            NN.append(X * a * .8 + N * (1 - .4 * abs(a)))
    m = len(t)
    for r in range(2):
        for a in range(2):
            i, j, k, l = (q * m for q in (r * 3 + a, r * 3 + a + 1, (r + 1) * 3 + a + 1, (r + 1) * 3 + a))
            T += [np.stack([np.full(m, i), np.full(m, j), np.full(m, k)], 1) + np.arange(m)[:, None], np.stack([np.full(m, i), np.full(m, k), np.full(m, l)], 1) + np.arange(m)[:, None]]
    V, NN, T = np.concatenate(V), np.concatenate(NN), np.concatenate(T)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (fn * NN[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    return V, NN / np.linalg.norm(NN, axis=1, keepdims=True), T


def sewn(O, s, f, rest):
    """The shirt's own seams, from where its panels meet on the resting body: round each armhole, over each shoulder and
    down each side. Returns the strips and the stitched lines."""
    J = O.J
    sh = J["upperarm01.L"][0]
    el = J["lowerarm01.L"][0]
    bands, rows = [], []
    ax = np.abs(rest[:, 0])
    down = np.clip((sh[2] - rest[:, 2]) / .12, -.6, 1.2)
    hole = ax - (sh[0] * 1.02 - .016 * down)             # from the point of the shoulder in to the armpit
    near = (rest[:, 2] > sh[2] - .17)
    for sg in (1, -1):
        side = rest[:, 0] * sg > .02
        q = contour(s, f, hole, near & side)
        if q:
            c = q[0]
            b, r = seam(np.concatenate([c, c[:1]]) if np.linalg.norm(c[0] - c[-1]) < .03 else c, s, f, flip=False)
            bands.append(b), rows.append(r)
        mid = rest[:, 1] - (sh[1] + .004)
        for q in contour(s, f, mid, side & (hole < .004))[:2]:
            if len(q) > 12:
                b, r = seam(q, s, f, wide=.0050, high=.0007)
                bands.append(b)
                if q[:, 2].mean() > s[:, 2].max() - .16:
                    rows.append(r)
    return bands, rows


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


def bridge(v, k=.9):
    """Hung cloth does not follow the hollow under the chest: down the front it runs straight from what holds it out to
    the next thing that does."""
    from scipy.ndimage import gaussian_filter
    from scipy.spatial import ConvexHull
    z0, z1 = v[:, 2].min(), v[:, 2].max()
    mid = np.median(v[np.abs(v[:, 0]) < .10][:, 1])
    fr = (v[:, 1] < mid) & (np.abs(v[:, 0]) < .20) & (v[:, 2] < z1 - .05)
    xs, zs = np.linspace(-.20, .20, 41), np.arange(z0, z1 - .04, .008)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    d, i = cKDTree(v[fr][:, [0, 2]]).query(np.stack([X.ravel(), Z.ravel()], 1), k=4)
    w = 1 / (d + 1e-3)
    y = ((v[fr][:, 1][i] * w).sum(1) / w.sum(1)).reshape(X.shape)
    H = y.copy()
    for a in range(len(xs)):
        p = np.stack([zs, y[a]], 1)
        h = ConvexHull(p).vertices
        h = h[np.argsort(zs[h])]
        lo = [j for j in h if y[a, j] <= np.interp(zs[j], [zs[0], zs[-1]], [y[a, 0], y[a, -1]]) + 1e-9]
        H[a] = np.minimum(y[a], np.interp(zs, zs[lo], y[a][lo]))
    D = gaussian_filter(H - y, (2, 2))
    out = v.copy()
    fx = np.clip((v[:, 0] + .20) / .01, 0, 39.999)
    fz = np.clip((v[:, 2] - z0) / .008, 0, len(zs) - 1.001)
    ax, az = fx.astype(int), fz.astype(int)
    tx, tz = fx - ax, fz - az
    q = D[ax, az] * (1 - tx) * (1 - tz) + D[ax + 1, az] * tx * (1 - tz) + D[ax, az + 1] * (1 - tx) * tz + D[ax + 1, az + 1] * tx * tz
    out[fr, 1] += (q * k * smooth(.20, .15, np.abs(v[:, 0])))[fr]
    return out


def fill_out(v, f, w, wide=.018, ok=None):
    """The body as a lined garment meets it: each place moved to the middle of the skin round it, every bit of skin
    counting by its size. w: how far, 0..1."""
    a = np.linalg.norm(np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]), axis=1) / 8
    A = sum(np.bincount(f[:, k], a, len(v)) for k in range(4))
    if ok is not None:
        A = A * ok
    k = np.flatnonzero(w > 0)
    out = v.copy()
    t = cKDTree(v)
    for i, nb in zip(k, t.query_ball_point(v[k], wide * 2.2, workers=4)):
        nb = np.array(nb)
        q = A[nb] * np.exp(-((v[nb] - v[i]) ** 2).sum(1) / (2 * wide ** 2))
        if q.sum() > 0:
            out[i] = v[i] * (1 - w[i]) + (v[nb] * q[:, None]).sum(0) / q.sum() * w[i]
    return out


def unfold(s, f, rest, w, wide=.012):
    """Where the garment's corners crowd, the cloth solver can fold them over one another. Each is put where its flat
    neighbourhood says it belongs: a plane fitted from the resting place to the hung one, by size of cloth."""
    a = np.linalg.norm(np.cross(rest[f[:, 2]] - rest[f[:, 0]], rest[f[:, 3]] - rest[f[:, 1]]), axis=1) / 8
    A = sum(np.bincount(f[:, k], a, len(s)) for k in range(4))
    out, k = s.copy(), np.flatnonzero(w > .01)
    for i, nb in zip(k, cKDTree(rest).query_ball_point(rest[k], wide * 2.4, workers=4)):
        nb = np.array(nb)
        d = rest[nb] - rest[i]
        q = A[nb] * np.exp(-(d ** 2).sum(1) / (2 * wide ** 2))
        X = np.concatenate([np.ones((len(nb), 1)), d / wide], 1)
        M = (X * q[:, None]).T @ X
        c = np.linalg.solve(M + np.eye(4) * np.trace(M) * 1e-3 * [0, 1, 1, 1], (X * q[:, None]).T @ s[nb])
        out[i] = s[i] * (1 - w[i]) + c[0] * w[i]
    return out


def ease(v, w, wide=.024):
    """Cloth over a chest shows its volume, not its detail: the front's depth evened over `wide`, where w says. Done on
    an even grid, as the garment's own corners crowd together just where it matters."""
    from scipy.ndimage import gaussian_filter
    mid = np.median(v[np.abs(v[:, 0]) < .10][:, 1])
    fr = v[:, 1] < mid
    x0, z0, st = -.22, v[:, 2].min(), .005
    X, Z = np.meshgrid(np.arange(x0, .221, st), np.arange(z0, v[:, 2].max() + st, st), indexing="ij")
    d, i = cKDTree(v[fr][:, [0, 2]]).query(np.stack([X.ravel(), Z.ravel()], 1), k=4)
    q = 1 / (d + 1e-3)
    y = ((v[fr][:, 1][i] * q).sum(1) / q.sum(1)).reshape(X.shape)
    m = (d[:, 0] < .014).reshape(X.shape).astype(float)
    s = wide / st
    D = gaussian_filter(y * m, s) / np.maximum(gaussian_filter(m, s), 1e-3) - y
    D = gaussian_filter(D * m, 1.0)
    a, b = np.clip((v[:, 0] - x0) / st, 0, X.shape[0] - 1.001), np.clip((v[:, 2] - z0) / st, 0, X.shape[1] - 1.001)
    i, j = a.astype(int), b.astype(int)
    a, b = a - i, b - j
    out = v.copy()
    out[:, 1] += (D[i, j] * (1 - a) * (1 - b) + D[i + 1, j] * a * (1 - b) + D[i, j + 1] * (1 - a) * b + D[i + 1, j + 1] * a * b) * w * fr
    return out


def shirt(O, sleeve=.58, gap=.010, hem=.02, frames=40, neck_out=.012, shrink=-.025):
    J, r, sl, arm, hip, neck = regions(O)
    nz = neck[2] + neck_out + (r[:, 1] - neck[1]) * .55
    k = ((~arm & (r[:, 2] > hip + hem) & (r[:, 2] < np.where(np.abs(r[:, 0]) < .09, nz, 9))) | (arm & (sl < sleeve))) & (O.part == 1)
    v, f, _, used = O.piece(k, gap, 50, .005)
    v = bridge(v)
    lp = loops(f)
    top = max(lp, key=lambda l: v[l][:, 2].mean())
    pin = np.clip(1 - cKDTree(v[top]).query(v)[0] / .03, 0, 1)
    for l in lp:                    # the stitched end of a sleeve holds its round
        if l is not top and np.abs(v[l][:, 0]).min() > .05:
            pin = np.maximum(pin, np.clip(1.4 - cKDTree(v[l]).query(v)[0] / .02, 0, 1))
    s = bridge(fall("shirt", v, f, O.v, O.f, frames, pin, shrink, bend=.35), .85)
    return s, f, s[top], O.rest[used]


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
