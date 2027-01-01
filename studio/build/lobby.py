"""The waiting hall: registration, seats, the intake kiosk, and the doors to the rooms.   lobby.py <out> [q=1] [look]
Its parts and the words on its signs are those of the clinic in tools/content-gen/clinic.py, drawn closer together."""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from bakery import *
from scipy.ndimage import median_filter

X0, X1, Y0, Y1, H = -5.0, 5.0, -3.4, 3.4, 3.0
DOORS = [("look", -3.45, "sign_room1"), ("pulse", -1.35, "sign_room2"), ("needle", .75, "sign_treat")]


def bench(x, y, n=3, w=.56):
    """Waiting seats: oak shells with pads of sage linen on a steel beam."""
    o = []
    st, pad = material("leg", "steel", rough=.28, metal=1), material("sage", "linen", (.32, .44, .36), sheen=.3)
    L_ = n * w
    o.append(box((x, y + .02, .36), (L_ - .10, .05, .035), st, .006))
    for sx in (-1, 1):
        cx = x + sx * (L_ / 2 - .30)
        o += [box((cx, y + .02, .18), (.045, .045, .36), st, .006), box((cx, y, .018), (.05, .56, .030), st, .008)]
    for i in range(n):
        cx = x - L_ / 2 + (i + .5) * w
        def seat(u, v, cx=cx):           # the shell: seat, curve, back
            a = (v - .45) / .55
            if v < .45:
                yy, zz = y - .25 + v / .45 * .42, .415 - .018 * math.sin(v / .45 * math.pi)
            else:
                yy, zz = y + .17 + .10 * a + .035 * (1 - (1 - a) ** 2), .415 + .46 * a ** 1.15
            b = (u - .5) * 2
            return (cx + b * (w / 2 - .025), yy - .02 * b * b * (v > .45), zz + .012 * b * b * (v < .45))
        o.append(grid(seat, 18, 40, "oak", "seat", scale=.6, solid=.012))
        def cush(u, v, cx=cx):
            b, c = (u - .5) * 2, (v - .5) * 2
            e = (max(0, 1 - abs(b) ** 6) * max(0, 1 - abs(c) ** 6)) ** .5
            return (cx + b * (w / 2 - .05), y - .045 + c * .185, .417 + .036 * e ** .6 - .006 * math.exp(-(b * b + c * c) * 3) + .001 * math.sin(b * 9) * math.sin(c * 7))
        o.append(grid(cush, 26, 20, pad, "pad", scale=.07))
        def rest(u, v, cx=cx):
            b, c = (u - .5) * 2, (v - .5) * 2
            e = (max(0, 1 - abs(b) ** 6) * max(0, 1 - abs(c) ** 6)) ** .5
            z = .655 + c * .15
            a = ((z - .415) / .46) ** (1 / 1.15)
            yy = y + .17 + .10 * a + .035 * (1 - (1 - a) ** 2)
            return (cx + b * (w / 2 - .05), yy - .006 - .030 * e ** .6 - .02 * b * b, z)
        o.append(grid(rest, 26, 18, pad, "pad", scale=.07))
    for i in range(n + 1):
        cx = x - L_ / 2 + i * w
        cx += .012 if i == 0 else -.012 if i == n else 0
        o += [box((cx, y - .02, .615), (.042, .34, .022), "walnut", .008, grain=1), box((cx, y + .01, .49), (.018, .04, .25), st, .003)]
    return o


def reception():
    """The registration desk, and a wall of herb drawers behind it."""
    o = []
    x0, x1, y0, y1 = 2.35, 4.80, .55, 1.20
    o.append(box(((x0 + x1) / 2, y0 + .17, 1.085), (x1 - x0 + .06, .36, .038), "oak", .005, 3, grain=0))
    o.append(box(((x0 + x1) / 2, (y0 + y1) / 2 + .12, .74), (x1 - x0, .62, .030), "oak", .004, grain=0))
    o.append(box(((x0 + x1) / 2, y0 + .06, .54), (x1 - x0, .08, 1.05), material("deskback", col=(.03, .10, .085), rough=.7), 0))
    n = int((x1 - x0) / .050)
    for i in range(n):
        o.append(box((x0 + (i + .5) * (x1 - x0) / n, y0 + .012, .57), (.036, .024, .99), "walnut", .0025, 1, grain=2))
    o += [box(((x0 + x1) / 2, y0 + .02, .045), (x1 - x0 + .01, .05, .09), "walnut", .003, grain=0)]
    for sx in (x0, x1):
        o.append(box((sx, (y0 + y1) / 2 + .04, .53), (.036, .70, 1.06), "walnut", .004, grain=2))
    top = 1.104
    # on the counter: forms, a pen on its stand, a brass bell, a small pine
    o.append(sheet((x0 + .62, y0 + .16, top + .0012), .21, .297, pic("form", rough=.75), rot=(0, 0, -11)))
    o.append(box((x0 + .62, y0 + .16, top + .0004), (.212, .299, .0008), material("sheetedge", col=(.85, .85, .82), rough=.9), 0, rot=(0, 0, -11)))
    o.append(tube([(x0 + .80, y0 + .08, top + .005), (x0 + .84, y0 + .20, top + .005)], [.004, .0045], material("pen", col=(.03, .10, .09), rough=.25, coat=.4), 12))
    o.append(lathe([(0, 0), (.042, 0), (.043, .006), (.040, .008), (.038, .020), (.026, .036), (.008, .042), (.005, .050), (.007, .054), (0, .058)], "brass", (x0 + 1.05, y0 + .15, top), 40))
    alu, dk = material("alu2", col=(.60, .61, .62), rough=.30, metal=.9), material("dark", col=(.02, .022, .024), rough=.3)
    M = place((x1 - .75, y1 - .16, .755), (0, 0, 8))
    s = [box((0, 0, .008), (.22, .17, .012), alu, .004), box((0, -.03, .13), (.05, .014, .26), alu, .003), box((0, -.010, .345), (.50, .020, .31), dk, .006)]
    for q in s:
        q.matrix_world = M @ q.matrix_world
    o += s
    o += plant((x1 - .28, y0 + .20, top), .46, 14, seed=9) if False else jar((x1 - .30, y0 + .18, top), .17, .055, (.40, .52, .47))
    # ---- herb drawers on the wall behind
    cols, rows, dh, d = 9, 7, .195, .36
    a0, a1 = 2.30, 4.95
    w, z0 = (a1 - a0) / cols, .10
    yf = Y1 - d
    hh = z0 + rows * dh
    o.append(box(((a0 + a1) / 2, Y1 - d / 2, hh / 2), (a1 - a0, d - .03, hh), "rosewood", 0, grain=0))
    for i in range(cols + 1):
        o.append(box((a0 + i * w, Y1 - d / 2 - .006, hh / 2 + z0 / 2), (.016, d, hh - z0), "rosewood", .002, grain=2))
    for j in range(rows + 1):
        o.append(box(((a0 + a1) / 2, Y1 - d / 2 - .006, z0 + j * dh), (a1 - a0 + .016, d, .014), "rosewood", .002, grain=0))
    o.append(box(((a0 + a1) / 2, Y1 - d / 2 - .01, hh + .020), (a1 - a0 + .05, d + .05, .032), "rosewood", .008, grain=0))
    k = 0
    for j in reversed(range(rows)):
        for i in range(cols):
            o += drawer_front((a0 + (i + .5) * w, yf + .002, z0 + (j + .5) * dh), w - .012, dh - .010, k % len(prints.HERBS))
            k += 1
    for i in range(9):
        o += jar((a0 + .17 + i * (a1 - a0 - .34) / 8, Y1 - .19, hh + .036), [.24, .30, .20][i % 3], [.075, .085, .065][i % 3], (.86, .87, .84) if i % 2 else (.40, .52, .47))
    o += [box((3.62, Y1 - .020, 2.20), (.82, .018, .190), material("signback", col=(.86, .85, .82), rough=.5), .002), sheet((3.62, Y1 - .0295, 2.20), .80, .178, pic("sign_herbs", rough=.45), rot=(90, 0, 0))]
    return o


def kiosk(x, y, rot=0):
    """The intake kiosk: a screen on a post with a camera and its own warm lamp over it."""
    M = place((x, y, 0), (0, 0, rot))
    wh, dk = material("abs", col=(.80, .81, .80), rough=.32), material("dark", col=(.02, .022, .024), rough=.3)
    o = [box((0, 0, .012), (.42, .38, .024), dk, .008), box((0, .03, .56), (.13, .07, 1.08), wh, .012, 3), box((0, .0, 1.27), (.40, .050, .62), wh, .018, 3, rot=(-10, 0, 0)),
         sheet((0, -.0272, 1.2748), .34, .567, material("print_kiosk", picture=f"{PR}/kiosk.png", rough=.18), rot=(80, 0, 0))]
    o += [cyl((0, .030, 1.625), .030, .05, dk, rot=(90, 0, 0)), cyl((0, .003, 1.625), .016, .006, material("lens", col=(.01, .012, .03), rough=.05, coat=1), rot=(90, 0, 0))]
    o.append(box((0, .034, 1.625), (.30, .06, .09), wh, .012, 3))
    o += [box((s * .095, .002, 1.625), (.055, .006, .045), material("warm", col=(1, .8, .5), emit=(3.0, 2.0, 1.0)), .002) for s in (-1, 1)]
    for q in o:
        q.matrix_world = M @ q.matrix_world
    return o


def dispenser(x, y, rot=0):
    M = place((x, y, 0), (0, 0, rot))
    wh, dk, bl = material("abs", col=(.80, .81, .80), rough=.32), material("dark", col=(.02, .022, .024), rough=.3), material("bottle", col=(.30, .48, .58), rough=.06, coat=1)
    o = [box((0, 0, .50), (.31, .31, 1.0), wh, .018, 3), box((0, -.145, .80), (.24, .03, .22), dk, .006), lathe([(0, 0), (.05, 0), (.055, .03), (.125, .07), (.130, .09), (.126, .12), (.131, .15), (.126, .20), (.131, .24), (.128, .33), (.10, .36), (0, .365)], bl, (0, 0, 1.0), 40)]
    o += [box((s * .05, -.170, .86), (.026, .03, .035), material("tap%d" % s, col=(.45, .05, .04) if s < 0 else (.05, .12, .40), rough=.3), .004) for s in (-1, 1)]
    o.append(box((0, -.155, .69), (.20, .05, .012), material("grate", "steel", rough=.3, metal=1), .003))
    for q in o:
        q.matrix_world = M @ q.matrix_world
    return o


def sanitizer(x, y):
    st, wh = material("leg", "steel", rough=.28, metal=1), material("abs", col=(.80, .81, .80), rough=.32)
    return [cyl((x, y, .012), .14, .022, st), cyl((x, y, .50), .016, 1.0, st), box((x, y - .01, 1.08), (.12, .10, .24), wh, .018, 3), box((x, y - .055, .955), (.05, .06, .018), material("dark", col=(.02, .022, .024), rough=.3), .004), box((x, y - .03, .90), (.13, .12, .010), st, .004)]


def lantern(x, y, z, r=.21):
    """A paper globe over ribs, lit from within."""
    paper_ = material("lantern", col=(.95, .86, .70), rough=.9, emit=(2.5, 1.95, 1.25))
    pr = [(r * math.sin(t) * (1 + .012 * math.cos(t * 34)), -r * .92 * math.cos(t)) for t in np.linspace(.22, math.pi - .22, 90)]
    wd = "walnut"
    return [lathe(pr, paper_, (x, y, z), 40), cyl((x, y, z - r * .90), r * .24, .022, wd), cyl((x, y, z + r * .90), r * .24, .022, wd), tube([(x, y, z + r * .9), (x, y, H)], .0025, material("dark", col=(.02, .022, .024), rough=.3), 6)]


def tea_table(x, y):
    o = [cyl((x, y, .43), .24, .026, "oak", seg=48)] + [tube([(x + .16 * math.cos(a), y + .16 * math.sin(a), 0), (x + .11 * math.cos(a), y + .11 * math.sin(a), .42)], .013, "walnut", 10) for a in (0.5, 2.6, 4.7)]
    cup = material("celadon", col=(.34, .48, .41), rough=.10, coat=.6)
    o.append(lathe([(0, 0), (.040, 0), (.060, .03), (.064, .06), (.050, .088), (.022, .098), (.020, .104), (.008, .110), (.011, .120), (0, .125)], cup, (x - .06, y + .03, .443), 40, scale=1))
    o.append(tube([(x - .002, y + .03, .48), (x + .035, y + .03, .505), (x + .050, y + .03, .530)], [.011, .008, .006], cup, 12))
    for dx, dy in ((.09, -.08), (.12, .04)):
        o.append(lathe([(0, .004), (.018, .003), (.019, 0), (.021, .004), (.030, .028), (.031, .042), (.029, .042), (.027, .028), (0, .008)], cup, (x + dx, y + dy, .443), 30, scale=1))
    return o


def split(o):
    """Floor, ceiling and walls, each only the face one sees, apart from all that is fixed to them: broad light needs room on its sheet."""
    import bmesh
    big, small = [], []
    for q in o:
        d, m = sorted(q.dimensions), q.data.materials[0].name if q.data.materials else ""
        if d[0] < .025 and d[1] > .3 and any(k in m for k in ("plaster", "ceiling", "terrazzo")):
            b = bmesh.new()
            b.from_mesh(q.data)
            M = q.matrix_world
            c = Vector(((X0 + X1) / 2, (Y0 + Y1) / 2, H / 2))
            bmesh.ops.delete(b, geom=[f for f in b.faces if (M.to_3x3() @ f.normal).dot(c - M @ f.calc_center_median()) < .3 or f.calc_area() < .05], context="FACES")
            b.to_mesh(q.data)
            b.free()
            big.append(q)
        else:
            small.append(q)
    print("big", len(big), "small", len(small))
    return big, small


def hall():
    G = {}
    win = (-2.35, 2.15, .99, 2.50)
    G["room"], G["trim"] = split(shell(X0, X1, Y0, Y1, h=H, window=win, skip=("s",), dado=.95, floor="terrazzo", view=(9.0, 5.2)) + lamps([(-2.4, -1.2), (.6, -1.2), (-2.4, 1.6), (.6, 1.6), (3.5, -.6)], .9, .3, 13, z=H))
    dr = []
    for _, x, s in DOORS:
        dr += slat_door(x, Y1, s)
    dr += chart_scroll((-2.40, Y1 - .004, 1.72), .34, 1.05)
    dr += [box((3.55, .62, 2.56), (1.50, .030, .36), material("signback", col=(.86, .85, .82), rough=.5), .004), sheet((3.55, .6035, 2.56), 1.49, .335, pic("sign_hall", rough=.45), rot=(90, 0, 0))]
    dr += [tube([(x, .62, 2.74), (x, .62, H)], .004, material("leg", "steel", rough=.28, metal=1), 6) for x in (2.95, 4.15)]
    dr += poster((-.30, Y1 - .012, 1.62), .46, .67, pic("points", rough=.35), (90, 0, 0))
    clock = material("clockface", col=(.90, .89, .85), rough=.5)
    dr += [lathe([(0, 0), (.150, 0), (.160, .012), (.158, .030), (.146, .032), (.144, .018), (0, .018)], "walnut", (1.72, Y1 - .002, 2.30), 48, rot=(90, 0, 0)), cyl((1.72, Y1 - .022, 2.30), .143, .003, clock, rot=(90, 0, 0), seg=48)]
    bk = material("dark", col=(.02, .022, .024), rough=.3)
    dr += [box((1.72 - .028, Y1 - .026, 2.30 + .030), (.008, .002, .085), bk, .001, rot=(0, -43, 0)), box((1.72 + .047, Y1 - .028, 2.30 + .024), (.006, .002, .112), bk, .001, rot=(0, 63, 0))]
    for i in range(12):
        a = i * math.pi / 6
        dr.append(box((1.72 + .122 * math.sin(a), Y1 - .0245, 2.30 + .122 * math.cos(a)), (.005, .001, .018), bk, 0, rot=(0, math.degrees(a), 0)))
    G["doors"] = dr
    st = []
    for x, y in ((-3.05, -.35), (-.70, -.35), (-3.05, -1.95), (-.70, -1.95)):
        st += bench(x, y)
    st += tea_table(-1.875, -1.90) + tea_table(.62, -.38)
    G["seats"] = st
    G["desk"] = reception()
    th = kiosk(1.86, 2.55, 0) + dispenser(4.76, -.95, -90) + sanitizer(4.62, -1.75) + plant((-4.50, 2.90, 0), 1.75, 34, seed=5) + plant((-4.52, -2.85, 0), 1.45, seed=11) + plant((4.55, .18, 0), 1.10, seed=7)
    for x, y, z in ((-3.05, -1.1, 2.30), (-1.35, .35, 2.42), (.35, -1.1, 2.30)):
        th += lantern(x, y, z)
    G["things"] = th
    daylight(X0, win, 3.4, 420)
    panel((3.0, Y0 - .6, 2.2), (-.5, .8, .9), 2.4, 1.6, 7, (.93, .97, 1))       # the glazed entrance behind the visitor
    world((.62, .72, .85), .16)
    return G


if __name__ == "__main__":
    out, q = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1
    t0 = time.time()
    sz = lambda n: max(256, int(n * min(1, q)) // 64 * 64)
    reset()
    objs = {g: join(o, g) for g, o in hall().items()}
    print({g: len(o.data.vertices) for g, o in objs.items()}, flush=True)
    if "look" in sys.argv:
        os.makedirs(out, exist_ok=True)
        camera((4.15, -3.15, 1.62), (-.9, 1.5, 1.10), 24)
        render(out + "/look.png", 1100, 690, 24)
        sys.exit()
    def back():
        """The wall behind the visitor, lit with the rest in place but for the panel that stands in for the glazing there."""
        for x in bpy.data.objects:
            if x.name.startswith(("panel", "sheet")) and x.type == "MESH" and x.location.y < Y0 - .2:
                x.hide_render = True
        o = join(behind(X0, X1, Y0, H, 1.2, glazed=True, dado=.95), "behind")
        light_map(o)
        return o, save_light(light(o, sz(1280), int(28 * min(q, 1) + 4), margin=4), f"{out}/behind.webp")
    if "behind" in sys.argv:            # that wall alone, into a hall already built
        import json
        js = json.load(open(f"{out}/scene.json"))
        next(m for m in js["meshes"] if m["name"] == "behind")["top"] = back()[1]
        json.dump(js, open(f"{out}/scene.json", "w"), separators=(",", ":"))
        sys.exit(print("behind"))
    P = Pack(out)
    for g, size, sp in (("room", 2048, 72), ("trim", 2048, 28), ("doors", 1024, 40), ("seats", 2048, 40), ("desk", 2048, 40), ("things", 1024, 40)):
        o = objs[g]
        light_map(o)
        a = light(o, sz(size), int(sp * min(q, 1) + 4), margin=4)
        if g == "room":                  # things that stand on a floor darken it where they meet it, more than so much soft light can show
            bpy.context.scene.world.light_settings.distance = .55
            k = denoise(bake(o, sz(size), 24, kind="AO", margin=4))[..., :1].clip(0, 1)
            a = a.copy()
            a[..., :3] = median_filter(a[..., :3], (3, 3, 1)) * (.25 + .75 * k ** .8)
        P.add(o, g, kind="static", top=save_light(a, f"{out}/{g}.webp"))
        print(f"[{time.time() - t0:5.0f}s] lit", g, flush=True)
    o, top = back()
    P.add(o, "behind", kind="wall", top=top)
    print(f"[{time.time() - t0:5.0f}s] lit behind", flush=True)
    o.hide_render = True
    eye = (.4, -.6, 1.45)
    a = panorama(eye, 512, int(96 * min(q, 1) + 16))
    sh_, sh9 = prefilter(a)
    P.save(doors=[dict(go=g, at=[x, Y1 - .06, 1.06], w=.98, h=2.12) for g, x, _ in DOORS] + [dict(go="dispense", at=[3.62, Y1 - .38, .80], w=2.6, h=1.45)], kiosk=dict(at=[1.86, 2.50, 1.27], w=.44, h=.75), env=dict(top=save_light(sh_, f"{out}/env.webp", 92, 14), at=list(eye), box=[[X0, Y0, 0], [X1, Y1, H]], sh=sh9.tolist()))
    print(f"[{time.time() - t0:5.0f}s] packed")
