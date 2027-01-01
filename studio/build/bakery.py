"""From Blender to the page: baked light cleaned and packed, meshes packed into one binary beside a small index."""
import json, os, struct, gzip
import bpy, numpy as np
from PIL import Image
from kit import *

SCRATCH = os.environ.get("SCRATCH", "/tmp")


def denoise(a, mask=None):
    """Intel's denoiser as Blender ships it, on a float image (row 0 top)."""
    h, w = a.shape[:2]
    act = bpy.context.scene
    s = bpy.data.scenes.new("dn")
    im = bpy.data.images.new("dn", w, h, alpha=True, float_buffer=True)
    b = np.ones((h, w, 4), np.float32)
    b[..., :3] = a[::-1, :, :3]
    im.pixels.foreach_set(b.ravel())
    g = bpy.data.node_groups.new("dn", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    i, d, o = g.nodes.new("CompositorNodeImage"), g.nodes.new("CompositorNodeDenoise"), g.nodes.new("NodeGroupOutput")
    i.image = im
    g.links.new(i.outputs[0], d.inputs[0])
    g.links.new(d.outputs[0], o.inputs[0])
    s.compositing_node_group = g
    r = s.render
    r.compositor_device, r.use_compositing, r.engine = "CPU", True, "CYCLES"
    s.cycles.samples = 1
    r.resolution_x, r.resolution_y = w, h
    r.image_settings.file_format, r.image_settings.color_depth = "OPEN_EXR", "32"
    p = f"{SCRATCH}/dn_{os.getpid()}.exr"
    r.filepath = p
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    s.collection.objects.link(c)
    s.camera = c
    bpy.context.window.scene = s
    bpy.ops.render.render(write_still=True, scene=s.name)
    bpy.context.window.scene = act
    q = bpy.data.images.load(p)
    out = np.zeros(w * h * 4, np.float32)
    q.pixels.foreach_get(out)
    bpy.data.images.remove(q)
    bpy.data.images.remove(im)
    bpy.data.scenes.remove(s)
    os.remove(p)
    return out.reshape(h, w, 4)[::-1, :, :3].copy()


def light(o, size, samples, uv="lm", margin=6):
    a = bake(o, size, samples, uv, margin=margin)
    from fields import bleed
    m = a[..., 3] > .5
    c = np.nan_to_num(a[..., :3]).clip(0, 60)
    # nothing dark beside an island for the cleaner or the filter to pull in
    c = bleed(np.where(m[..., None], c, 0), m, 20)
    m2 = c.max(-1) > 0
    c[~m2] = c[m2].mean(0)
    return denoise(c)


def knit(a, b):
    """Two pieces of one skin, lit apart: light that travels under the skin stops at each one's cut edge and leaves a
    line there. Near the join, both take the light found a little way off on either side. a, b: (sheet, arrays)."""
    from fields import raster, smooth
    from scipy.spatial import cKDTree
    va, vb = a[1]["v"], b[1]["v"]
    d, _ = cKDTree(vb).query(va)
    join_ = va[d < 2e-5]
    if len(join_) < 4:
        return a[0], b[0]
    t = cKDTree(join_)
    pool, todo = [], []
    for img_, ar in (a, b):
        tr = ar["idx"].reshape(-1, 3)
        T, B = raster(ar["uv"][tr], img_.shape[0])
        m = T >= 0
        P = np.einsum("nk,nkc->nc", B[m], ar["v"][tr[T[m]]])
        e = t.query(P, distance_upper_bound=.03)[0]
        k = (e > .006) & (e < .013)
        pool.append((P[k], img_[m][k]))
        todo.append((m, P, e))
    Q, C = np.concatenate([p for p, _ in pool]), np.concatenate([c for _, c in pool])
    kt = cKDTree(Q)
    out = []
    for (img_, ar), (m, P, e) in zip((a, b), todo):
        k = e < .0075
        dd, i = kt.query(P[k], k=40)
        w = np.exp(-(dd / np.maximum(dd[:, :1] + .003, .004)) ** 2)
        c = (C[i] * w[..., None]).sum(1) / w.sum(1, keepdims=True)
        x = smooth(.0075, .0035, e[k])[:, None]
        r = img_[m]
        r[k] = r[k] * (1 - x) + c * x
        o = img_.copy()
        o[m] = r
        from fields import bleed
        out.append(bleed(np.where(m[..., None], o, 0).astype(np.float32), m, 8))
    return out


def at_corners(o, a, uv="lm", calm=3):
    """The baked light carried by the vertices instead of a sheet: read a little inside each corner of each face, shared
    where faces meet, then evened along the cloth. Folded cloth has no clean flat mapping, so this is what stays seamless."""
    me = o.data
    nl, np_ = len(me.loops), len(me.polygons)
    vi, uv_, ls, lt = np.zeros(nl, np.int32), np.zeros(nl * 2, np.float32), np.zeros(np_, np.int32), np.zeros(np_, np.int32)
    me.loops.foreach_get("vertex_index", vi)
    me.uv_layers[uv].data.foreach_get("uv", uv_)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    uv_ = uv_.reshape(-1, 2)
    p = np.repeat(np.arange(np_), lt)
    c = np.stack([np.bincount(p, uv_[:, k]) / lt for k in (0, 1)], 1)[p]
    h, w = a.shape[:2]
    s = np.zeros((nl, 3))
    for f in (.2, .45, .7):
        q = uv_ * (1 - f) + c * f
        s += a[((1 - q[:, 1]) * h).astype(int).clip(0, h - 1), (q[:, 0] * w).astype(int).clip(0, w - 1)] / 3
    nv = len(me.vertices)
    n = np.maximum(np.bincount(vi, minlength=nv), 1)[:, None]
    L_ = np.stack([np.bincount(vi, s[:, k], nv) for k in range(3)], 1) / n
    e = np.zeros(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    d = np.maximum(np.bincount(e.ravel(), minlength=nv), 1)[:, None]
    for _ in range(calm):
        m = np.stack([np.bincount(e[:, 0], L_[e[:, 1], k], nv) + np.bincount(e[:, 1], L_[e[:, 0], k], nv) for k in range(3)], 1) / d
        L_ = L_ * .4 + m * .6
    return L_


def save_light(a, path, q=90, top=None):
    """sqrt-coded light, with the value that white stands for."""
    top = float(top or max(np.percentile(a.max(-1), 99.9) * 1.05, .2))
    Image.fromarray((np.sqrt(np.clip(a / top, 0, 1)) * 255 + .5).astype(np.uint8)).save(path, quality=q, method=5)
    return top


def panorama(at, w=512, samples=96, hide=()):
    """What the room looks like from a point, all round, in linear light. Row 0 is up; column 0 looks to -x."""
    s = bpy.context.scene
    for o in hide:
        o.hide_render = True
    c = bpy.data.cameras.new("pano")
    c.type, c.panorama_type = "PANO", "EQUIRECTANGULAR"
    c.clip_start = .02
    o = bpy.data.objects.new("pano", c)
    s.collection.objects.link(o)
    o.location, o.rotation_euler = at, (math.radians(90), 0, 0)
    old = s.camera
    s.camera = o
    cycles(samples)
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = w, w // 2
    s.render.image_settings.file_format, s.render.image_settings.color_depth = "OPEN_EXR", "32"
    p = f"{SCRATCH}/pano_{os.getpid()}.exr"
    s.render.filepath = p
    bpy.ops.render.render(write_still=True)
    q = bpy.data.images.load(p)
    a = np.zeros(w * (w // 2) * 4, np.float32)
    q.pixels.foreach_get(a)
    bpy.data.images.remove(q)
    os.remove(p)
    s.camera = old
    for o2 in hide:
        o2.hide_render = False
    bpy.data.objects.remove(o)
    return a.reshape(w // 2, w, 4)[::-1, :, :3].copy()


def dirs(w, h):
    """Unit vector of each texel of a panorama (Blender axes): u=0.5 looks along +y."""
    v, u = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing="ij")
    ph, th = (u - .5) * 2 * np.pi, (.5 - v) * np.pi
    return np.stack([np.sin(ph) * np.cos(th), np.cos(ph) * np.cos(th), np.sin(th)], -1)


def prefilter(pano, levels=6):
    """The panorama blurred for six roughnesses (GGX lobes), stacked in one sheet; and its nine diffuse terms."""
    h, w = pano.shape[:2]
    pano = np.minimum(pano, 40)
    D = dirs(w, h)
    dA = np.cos((.5 - (np.arange(h) + .5) / h) * np.pi)[:, None] * (np.pi / h) * (2 * np.pi / w)
    sheet_ = np.zeros((h * 2, w, 3), np.float32)
    sheet_[:h] = pano
    # a smaller source for the wide lobes
    s2 = pano[:h // 4 * 4, :].reshape(h // 4, 4, w // 4, 4, 3).mean((1, 3))
    d2, a2 = dirs(w // 4, h // 4), (np.cos((.5 - (np.arange(h // 4) + .5) / (h // 4)) * np.pi)[:, None] * (np.pi / (h // 4)) * (2 * np.pi / (w // 4))) * np.ones((1, w // 4))
    y = h
    for l in range(1, levels):
        r = l / (levels - 1)
        ww, hh = w >> l, h >> l
        dl = dirs(ww, hh).reshape(-1, 3)
        if l <= 2:
            src, sd, sa = pano[::2, ::2], D[::2, ::2], (dA * np.ones((1, w)))[::2, ::2] * 4
        else:
            src, sd, sa = s2, d2, a2
        src, sd, sa, dl = src.reshape(-1, 3).astype(np.float32), sd.reshape(-1, 3).astype(np.float32), sa.reshape(-1).astype(np.float32), dl.astype(np.float32)
        a4 = max(r * r, .02) ** 2
        out = np.zeros((len(dl), 3), np.float32)
        for k in range(0, len(dl), 512):
            c = np.clip(dl[k:k + 512] @ sd.T, 0, 1, dtype=np.float32)
            nh2 = (1 + c) / 2                      # n = v = r
            q = a4 / (np.pi * (nh2 * (a4 - 1) + 1) ** 2) * c * sa
            out[k:k + 512] = (q @ src) / np.maximum(q.sum(1, keepdims=True), 1e-9)
        sheet_[y:y + hh, :ww] = out.reshape(hh, ww, 3)
        y += hh
    Y = lambda d: np.stack([np.full(d.shape[:-1], .282095), .488603 * d[..., 1], .488603 * d[..., 2], .488603 * d[..., 0], 1.092548 * d[..., 0] * d[..., 1], 1.092548 * d[..., 1] * d[..., 2],
                            .315392 * (3 * d[..., 2] ** 2 - 1), 1.092548 * d[..., 0] * d[..., 2], .546274 * (d[..., 0] ** 2 - d[..., 1] ** 2)], -1)
    sh = np.einsum("hwk,hwc,hw->kc", Y(D), pano, dA * np.ones((1, w))) * np.array([1, 2 / 3, 2 / 3, 2 / 3, .25, .25, .25, .25, .25])[:, None]
    return sheet_, sh


class Pack:
    """scene.json + scene.bin.gz: arrays laid end to end."""
    def __init__(self, out):
        self.out, self.buf, self.at, self.meshes, self.meta = out, [], 0, [], {}
        self.mats = {}
        os.makedirs(out, exist_ok=True)

    def put(self, a):
        b = np.ascontiguousarray(a).tobytes()
        off = self.at
        pad = -len(b) % 4
        self.buf.append(b + b"\0" * pad)
        self.at += len(b) + pad
        return off

    def mesh(self, name, v, n, idx, uv=None, lm=None, groups=None, morphs=None, vl=None, **more):
        lo, hi = v.min(0), v.max(0)
        ext = np.maximum(hi - lo, 1e-6)
        m = dict(name=name, nv=len(v), ni=int(idx.size), lo=lo.tolist(), ext=ext.tolist(), **more)
        q = np.zeros((len(v), 4), np.uint16)
        q[:, :3] = np.round((v - lo) / ext * 65535)
        nn = np.zeros((len(v), 4), np.int8)
        nn[:, :3] = np.round(np.clip(n, -1, 1) * 127)
        m["pos"], m["nor"] = self.put(q), self.put(nn)
        if uv is not None:
            m["uv"] = self.put(uv.astype(np.float32))
        if lm is not None:
            m["lmuv"] = self.put(np.round(np.clip(lm, 0, 1) * 65535).astype(np.uint16))
        if vl is not None:
            m["top"] = float(np.percentile(vl.max(-1), 99.9) * 1.03)
            c = np.full((len(v), 4), 255, np.uint8)
            c[:, :3] = np.round(np.sqrt(np.clip(vl / m["top"], 0, 1)) * 255)
            m["vl"] = self.put(c)
        for k, d in (morphs or {}).items():
            s = float(np.abs(d).max())
            if s < 2e-5:
                continue
            z = np.zeros((len(v), 4), np.int16)
            z[:, :3] = np.round(d / s * 32767)
            m.setdefault("morph", {})[k] = dict(at=self.put(z), scale=s)
        wide = len(v) > 65535
        m["wide"] = wide
        m["idx"] = self.put(idx.astype(np.uint32 if wide else np.uint16))
        m["groups"] = groups or [dict(mat=name, start=0, count=int(idx.size))]
        self.meshes.append(m)
        return m

    def add(self, o, lm=None, vl=None, **more):
        """A Blender object with its two mappings, one draw for each material."""
        me = o.data
        me.calc_loop_triangles()
        nl, nt = len(me.loops), len(me.loop_triangles)
        vi = np.zeros(nl, np.int32)
        me.loops.foreach_get("vertex_index", vi)
        co = np.zeros(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        no = np.zeros(nl * 3, np.float32)
        me.corner_normals.foreach_get("vector", no)
        no = no.reshape(-1, 3)
        def uvs(k):
            a = np.zeros(nl * 2, np.float32)
            me.uv_layers[k].data.foreach_get("uv", a)
            return a.reshape(-1, 2)
        uv = uvs("uv")
        l2 = uvs("lm") if lm else None
        key = [vi[:, None], np.round(no * 100).astype(np.int32), np.round(uv * 8192).astype(np.int32)]
        if lm:
            key.append(np.round(l2 * 65535).astype(np.int32))
        key = np.concatenate(key, 1)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        lt = np.zeros(nt * 3, np.int32)
        me.loop_triangles.foreach_get("loops", lt)
        mi = np.zeros(nt, np.int32)
        me.loop_triangles.foreach_get("material_index", mi)
        order = np.argsort(mi, kind="stable")
        idx = inv.reshape(-1)[lt.reshape(-1, 3)[order]]
        mi = mi[order]
        groups = []
        for k in np.unique(mi):
            w = np.nonzero(mi == k)[0]
            nm = me.materials[k].name
            self.mats[nm] = MATS[nm][1]
            groups.append(dict(mat=nm, start=int(w[0] * 3), count=int(len(w) * 3)))
        return self.mesh(o.name, co[vi[first]].astype(float), no[first], idx.reshape(-1), uv[first], l2[first] if lm else None, groups, sheet=lm, vl=None if vl is None else vl[vi[first]], **more)

    def save(self, **meta):
        raw_ = b"".join(self.buf)
        with open(f"{self.out}/scene.bin.gz", "wb") as f:
            f.write(gzip.compress(raw_, 9, mtime=0))
        mats = {}
        for k, m in self.mats.items():
            m = dict(m)
            if m.get("picture"):
                m["picture"] = os.path.basename(m["picture"]).replace(".png", "")
            if m.get("rel"):
                m["rel"] = os.path.basename(m["rel"]).replace(".png", "")
            mats[k] = {a: b for a, b in m.items() if b not in (None, 0, 0.0, False)}
        js = dict(bytes=len(raw_), meshes=self.meshes, mats=mats, tiles=SIZE, **meta)
        json.dump(js, open(f"{self.out}/scene.json", "w"), separators=(",", ":"), default=float)
        return len(raw_)
