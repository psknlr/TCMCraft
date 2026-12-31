"""Furniture and room parts in Blender: bevelled boxes, turned and bent shapes, all in metres with the grain laid along
them, and the light baked over the whole."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix, Euler

TILES = os.environ.get("TILES", "/tmp/tiles")
SIZE = {'oak': 0.7, 'floor': 1.2, 'walnut': 0.7, 'rosewood': 0.55, 'plaster': 1.2, 'ceiling': 1.2, 'linen': 0.05, 'towel': 0.05, 'polo': 0.055, 'cotton': 0.03, 'drill': 0.04, 'brocade': 0.04, 'leather': 0.25, 'terrazzo': 0.8, 'paper': 0.3, 'steel': 0.2, 'brass': 0.2}
_rng = np.random.default_rng(12)
MATS = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


def img(path, data=False):
    i = bpy.data.images.load(path, check_existing=True)
    if data:
        i.colorspace_settings.name = "Non-Color"
    return i


def material(name, tile=None, tint=(1, 1, 1), rough=None, metal=0.0, emit=None, sheen=0.0, col=None, picture=None, glass=False, coat=0.0, rel=None, sss=0.0):
    """A material the renderer knows too: a tile or a picture, a tint, a gloss."""
    if name in MATS:
        return MATS[name][0]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "uv"
    b.inputs["Metallic"].default_value = metal
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if tile or picture:
        c = nt.nodes.new("ShaderNodeTexImage")
        c.image = img(picture or f"{TILES}/{tile}_col.png")
        nt.links.new(uv.outputs[0], c.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = 1
        nt.links.new(c.outputs[0], mx.inputs[6])
        mx.inputs[7].default_value = (*tint, 1)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*(col or tint), 1)
    r = rel or (f"{TILES}/{tile}_rel.png" if tile else None)
    if r:
        g = nt.nodes.new("ShaderNodeTexImage")
        g.image = img(r, True)
        nt.links.new(uv.outputs[0], g.inputs[0])
        s = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(g.outputs[0], s.inputs[0])
        k = nt.nodes.new("ShaderNodeCombineColor")
        nt.links.new(s.outputs[0], k.inputs[0])
        nt.links.new(s.outputs[1], k.inputs[1])
        k.inputs[2].default_value = 1
        n = nt.nodes.new("ShaderNodeNormalMap")
        n.uv_map = "uv"
        nt.links.new(k.outputs[0], n.inputs["Color"])
        nt.links.new(n.outputs[0], b.inputs["Normal"])
        if rough is None:
            nt.links.new(s.outputs[2], b.inputs["Roughness"])
    if rough is not None:
        b.inputs["Roughness"].default_value = rough
    if not r and rough is None:
        b.inputs["Roughness"].default_value = 0.5
    if emit:
        b.inputs["Emission Color"].default_value = (*[e / max(emit) for e in emit], 1)
        b.inputs["Emission Strength"].default_value = max(emit)
    if glass:
        b.inputs["Transmission Weight"].default_value = 1
        b.inputs["Roughness"].default_value = rough or 0.0
    if sss:
        b.inputs["Subsurface Weight"].default_value = 1
        b.inputs["Subsurface Radius"].default_value = (1, .35, .18)
        b.inputs["Subsurface Scale"].default_value = sss
    MATS[name] = (m, dict(tile=tile, picture=picture, tint=list(tint) if not col else list(col), rough=rough, metal=metal, emit=list(emit) if emit else None, sheen=sheen, coat=coat, glass=glass, rel=rel))
    return m


def tile(name, tint=None):
    metal = 1.0 if name in ("steel", "brass") else 0.0
    sheen = {"polo": .3, "linen": .25, "towel": .5, "cotton": .2, "drill": .2, "brocade": .4}.get(name, 0)
    if tint is None:
        return material(name, name, metal=metal, sheen=sheen)
    return material(f"{name}|{'_'.join('%.2f' % t for t in tint)}", name, tint, metal=metal, sheen=sheen)


def finish(bm, mat, name="part", smooth=True, mapping="box", grain=0, scale=None, at=None, angle=35):
    """bmesh -> object with its material and a metre-true mapping."""
    m = mat if not isinstance(mat, str) else tile(mat)
    me = bpy.data.meshes.new(name)
    lay = bm.loops.layers.uv.get("uv") or bm.loops.layers.uv.new("uv")
    if mapping == "box":
        t = MATS[m.name][1]["tile"] if m.name in MATS else None
        s = scale or SIZE.get(t, 0.5)
        off = _rng.random(2)
        bm.normal_update()
        for f in bm.faces:
            n = np.abs(np.array(f.normal))
            ax = int(n.argmax())
            others = [i for i in range(3) if i != ax]
            if grain in others:
                u = grain
                v = [i for i in others if i != grain][0]
            else:
                u, v = others
            for l in f.loops:
                c = l.vert.co
                l[lay].uv = (c[u] / s + off[0], c[v] / s + off[1])
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(angle))
    if at is not None:
        o.matrix_world = at
    return o


def place(loc=(0, 0, 0), rot=(0, 0, 0)):
    return Matrix.Translation(Vector(loc)) @ Euler([math.radians(r) for r in rot]).to_matrix().to_4x4()


def box(c, size, mat, bevel=.003, seg=2, rot=(0, 0, 0), grain=None, name="box", taper=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector([v.co[i] * size[i] for i in range(3)])
        if taper:
            k = 1 + (taper - 1) * (v.co.z / size[2] + .5)
            v.co.x *= k
            v.co.y *= k
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * .45), segments=seg, profile=.6, affect="EDGES", clamp_overlap=True)
    g = int(np.argmax(size)) if grain is None else grain
    return finish(bm, mat, name, grain=g, at=place(c, rot), angle=50)


def lathe(profile, mat, c=(0, 0, 0), seg=40, rot=(0, 0, 0), name="lathe", mapping="wrap", angle=40, scale=None):
    """profile: (radius, z) from bottom to top."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("uv")
    rings = []
    for r, z in profile:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)] if r > 1e-6 else [bm.verts.new((0, 0, z))])
    m = mat if not isinstance(mat, str) else tile(mat)
    s = scale or SIZE.get(MATS[m.name][1]["tile"], .3)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(profile, float), axis=0).T))])
    R = max(p[0] for p in profile)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(seg):
            q = (k + 1) % seg
            if len(a) == 1:
                vs, uv = [a[0], b[q], b[k]], [(k, i), (k + 1, i + 1), (k, i + 1)]
                vs, uv = [a[0], b[k], b[q]][::-1], [(k, i), (k, i + 1), (k + 1, i + 1)][::-1]
            elif len(b) == 1:
                vs, uv = [a[k], a[q], b[0]], [(k, i), (k + 1, i), (k, i + 1)]
            else:
                vs, uv = [a[k], a[q], b[q], b[k]], [(k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1)]
            f = bm.faces.new(vs)
            for l, (x, y) in zip(f.loops, uv):
                l[lay].uv = (x / seg * max(1, round(2 * math.pi * R / s)), d[y] / s) if mapping == "wrap" else (x / seg, d[y] / d[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, m, name, mapping=None, at=place(c, rot), angle=angle)


def cyl(c, r, h, mat, rot=(0, 0, 0), bevel=.0015, seg=32, name="cyl"):
    b = min(bevel, r * .4, h * .4)
    return lathe([(0, -h / 2), (r - b, -h / 2), (r - b * .3, -h / 2 + b * .3), (r, -h / 2 + b), (r, h / 2 - b), (r - b * .3, h / 2 - b * .3), (r - b, h / 2), (0, h / 2)], mat, c, seg, rot, name)


def tube(pts, r, mat, seg=10, name="tube", closed=False):
    pts = [Vector(p) for p in pts]
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("uv")
    rings, up = [], None
    n = len(pts)
    acc = 0
    ds = []
    for i, p in enumerate(pts):
        d = (pts[(i + 1) % n if closed else min(i + 1, n - 1)] - pts[(i - 1) % n if closed else max(i - 1, 0)]).normalized()
        if up is None:
            up = d.orthogonal().normalized()
        up = (up - d * up.dot(d)).normalized()
        s = d.cross(up)
        rr = r[i] if hasattr(r, "__len__") else r
        rings.append([bm.verts.new(p + (up * math.cos(2 * math.pi * k / seg) + s * math.sin(2 * math.pi * k / seg)) * rr) for k in range(seg)])
        acc += (p - pts[i - 1]).length if i else 0
        ds.append(acc)
    for i in range(n if closed else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(seg):
            q = (k + 1) % seg
            f = bm.faces.new([a[k], a[q], b[q], b[k]])
            for l, (x, y) in zip(f.loops, [(k, ds[i]), (k + 1, ds[i]), (k + 1, ds[(i + 1) % n]), (k, ds[(i + 1) % n])]):
                l[lay].uv = (y * 5, x / seg)
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, mat, name, mapping=None, angle=60)


def sheet(c, w, h, mat, rot=(0, 0, 0), name="sheet", uv=((0, 0), (1, 1))):
    """A flat picture w by h facing +z before turning, its image upright along +y."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("uv")
    v = [bm.verts.new((x * w / 2, y * h / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(v)
    (a, b), (p, q) = uv
    for l, t in zip(f.loops, ((a, b), (p, b), (p, q), (a, q))):
        l[lay].uv = t
    return finish(bm, mat, name, mapping=None, at=place(c, rot), smooth=False)


def grid(fn, nu, nv, mat, name="grid", scale=None, closed_u=False, solid=0):
    """A surface fn(u, v) -> point, u and v in 0..1."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("uv")
    m = mat if not isinstance(mat, str) else tile(mat)
    s = scale or SIZE.get(MATS[m.name][1]["tile"], .3)
    P = [[Vector(fn(i / nu, j / nv)) for i in range(nu + (0 if closed_u else 1))] for j in range(nv + 1)]
    V = [[bm.verts.new(p) for p in r] for r in P]
    lu = sum((P[nv // 2][(i + 1) % len(P[0])] - P[nv // 2][i]).length for i in range(nu if closed_u else nu)) if nu else 1
    lv = sum((P[j + 1][0] - P[j][0]).length for j in range(nv))
    for j in range(nv):
        for i in range(nu):
            q = (i + 1) % len(V[0])
            f = bm.faces.new([V[j][i], V[j][q], V[j + 1][q], V[j + 1][i]])
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[lay].uv = (a / nu * lu / s, b / nv * lv / s)
    o = finish(bm, m, name, mapping=None, angle=60)
    if solid:
        md = o.modifiers.new("s", "SOLIDIFY")
        md.thickness = solid
        md.offset = 0
    return o


def raw(name, v, f, uv, mat):
    """Arrays -> object. f (F,3|4), uv (F,3|4,2)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist())
    l = me.uv_layers.new(name="uv")
    l.data.foreach_set("uv", np.asarray(uv, np.float32).reshape(-1))
    me.shade_smooth()
    me.materials.append(mat if not isinstance(mat, str) else tile(mat))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def join(objs, name):
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.modifiers:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            o.modifiers.clear()
            o.data = me
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def light_map(o, margin=.004, angle=66, weight=None):
    """A second mapping in which nothing overlaps, for the baked light."""
    me = o.data
    lay = me.uv_layers.get("lm") or me.uv_layers.new(name="lm")
    me.uv_layers.active = lay
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def cycles(samples, bounces=6):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = .02
    s.cycles.max_bounces = bounces
    s.cycles.diffuse_bounces = 4
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.cycles.sample_clamp_indirect = 4
    s.view_settings.view_transform = "AgX"


def bake(o, size, samples, uvname="lm", kind="DIFFUSE", margin=6):
    """Light falling on o (colour divided out, light carried under the skin included) -> float image array, row 0 top."""
    im = bpy.data.images.new("bake_" + o.name, size, size, alpha=True, float_buffer=True)
    im.generated_color = (0, 0, 0, 0)
    for m in o.data.materials:
        nt = m.node_tree
        n = nt.nodes.new("ShaderNodeTexImage")
        n.name = "bake"
        n.image = im
        for x in nt.nodes:
            x.select = False
        n.select = True
        nt.nodes.active = n
    cycles(samples)
    s = bpy.context.scene
    s.cycles.use_adaptive_sampling = False
    b = s.render.bake
    b.use_pass_direct = b.use_pass_indirect = True
    b.use_pass_color = False
    b.margin = margin
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type=kind, uv_layer=uvname, use_clear=True, margin=margin)
    a = np.zeros(size * size * 4, np.float32)
    im.pixels.foreach_get(a)
    for m in o.data.materials:
        nt = m.node_tree
        nt.nodes.remove(nt.nodes["bake"])
    bpy.data.images.remove(im)
    return a.reshape(size, size, 4)[::-1]


def sun_area(loc, look, size, power, color=(1, 1, 1), size_y=None, spread=180):
    l = bpy.data.lights.new("a", "AREA")
    l.size, l.energy, l.color = size, power, color
    l.spread = math.radians(spread)
    if size_y:
        l.shape, l.size_y = "RECTANGLE", size_y
    o = bpy.data.objects.new("a", l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    aim(o, look)
    return o


def aim(o, look):
    o.rotation_euler = (Vector(look) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()


def camera(loc, look, lens=35):
    c = bpy.data.cameras.new("c")
    c.lens = lens
    c.clip_start = .01
    o = bpy.data.objects.new("c", c)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    aim(o, look)
    bpy.context.scene.camera = o
    return o


def world(color, strength):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*color, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = strength


def render(path, w, h, samples):
    cycles(samples)
    s = bpy.context.scene
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.filepath = path
    s.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
