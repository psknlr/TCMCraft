"""The clinic's three working rooms, built to size: consulting room, acupuncture and tuina room, dispensary.
Metres, z up. Each returns {group: [objects]} so that the light is baked in sensible sheets, and leaves its lamps lit."""
from kit import *
import prints

PR = os.environ.get("PRINTS", "/tmp/prints")
pic = lambda n, **k: material("print_" + n, picture=f"{PR}/{n}.png", **{"rough": .8, **k})


def lamps(panels, w=.6, d=.6, power=46, colour=(1, .955, .89), z=2.7):
    out = []
    g = material("lamp", col=(1, 1, 1), emit=(5.2, 4.95, 4.55))
    for x, y in panels:
        out.append(box((x, y, z - .006), (w + .04, d + .04, .012), material("trim", col=(.86, .86, .85), rough=.4), .003))
        out.append(box((x, y, z - .0135), (w, d, .003), g, 0))
        l = sun_area((x, y, z - .03), (x, y, 0), w, power, colour, d)
        l.visible_camera = False
    return out


def shell(x0, x1, y0, y1, h=2.7, wall="plaster", floor="floor", window=None, dado=1.0, skip=(), dado_mat="walnut", floor_grain=1, view=(3.6, 2.7)):
    """Floor, ceiling and walls; a slatted dado as the clinic has; a window in the wall at x0 if asked.
    skip: walls left out where the viewer stands ('n','s','e','w')."""
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    o = [box((cx, cy, -.01), (w, d, .02), floor, 0, grain=floor_grain), box((cx, cy, h + .01), (w, d, .02), "ceiling", 0)]
    t = .02
    def wallbox(side, a, b, z0, z1):
        if side in "ns":
            y = y1 + t / 2 if side == "n" else y0 - t / 2
            return box(((a + b) / 2, y, (z0 + z1) / 2), (b - a, t, z1 - z0), wall, 0)
        x = x1 + t / 2 if side == "e" else x0 - t / 2
        return box((x, (a + b) / 2, (z0 + z1) / 2), (t, b - a, z1 - z0), wall, 0)
    for s, a, b in (("n", x0, x1), ("s", x0, x1), ("e", y0, y1), ("w", y0, y1)):
        if s in skip:
            continue
        if s == "w" and window:
            wa, wb, za, zb = window
            o += [wallbox(s, a, wa, 0, h), wallbox(s, wb, b, 0, h), wallbox(s, wa, wb, 0, za), wallbox(s, wa, wb, zb, h)]
        else:
            o.append(wallbox(s, a, b, 0, h))
        if dado:
            n = int((b - a) / .058)
            for i in range(n):
                p = a + (i + .5) * (b - a) / n
                if s in "ns":
                    y = y1 - .009 if s == "n" else y0 + .009
                    o.append(box((p, y, dado / 2 + .04), (.044, .018, dado - .08), dado_mat, .0025, 1, grain=2))
                else:
                    x = x1 - .009 if s == "e" else x0 + .009
                    if s == "w" and window and window[0] - .05 < p < window[1] + .05 and dado > window[2]:
                        continue
                    o.append(box((x, p, dado / 2 + .04), (.018, .044, dado - .08), dado_mat, .0025, 1, grain=2))
            rail = lambda z, hh, dd: box((cx if s in "ns" else (x1 - dd / 2 if s == "e" else x0 + dd / 2), (y1 - dd / 2 if s == "n" else y0 + dd / 2) if s in "ns" else cy, z), (w, dd, hh) if s in "ns" else (dd, d, hh), dado_mat, .003)
            o += [rail(dado + .012, .03, .032), rail(.04, .08, .022)]
            back = material("dadoback", col=(.03, .10, .085), rough=.7)
            o.append(box((cx if s in "ns" else (x1 - .0015 if s == "e" else x0 + .0015), (y1 - .0015 if s == "n" else y0 + .0015) if s in "ns" else cy, dado / 2), (w, .003, dado) if s in "ns" else (.003, d, dado), back, 0))
    if window:
        wa, wb, za, zb = window
        fr = "oak"
        cz, cy2 = (za + zb) / 2, (wa + wb) / 2
        o += [box((x0 - .03, cy2, za - .012), (.17, wb - wa + .12, .024), fr, .004, grain=1), box((x0 - .03, cy2, zb + .012), (.12, wb - wa + .06, .024), fr, .004, grain=1)]
        for yy in (wa - .012, wb + .012):
            o.append(box((x0 - .03, yy, cz), (.12, .024, zb - za), fr, .004, grain=2))
        fm = material("alu", col=(.55, .56, .56), rough=.35, metal=.9)
        for yy in (wa + .02, cy2, wb - .02):
            o.append(box((x0 - .06, yy, cz), (.035, .04, zb - za), fm, .003))
        for zz in (za + .02, zb - .02):
            o.append(box((x0 - .06, cy2, zz), (.035, wb - wa, .04), fm, .003))
        o.append(sheet((x0 - .9, cy2, cz + .1), *view, material("print_view", picture=f"{PR}/view.png", emit=None, rough=1), rot=(90, 0, 90), name="view"))
        # venetian blind, half open
        bl = material("slat", col=(.86, .83, .77), rough=.45)
        n = int((zb - za - .08) / .040)
        for i in range(n):
            o.append(box((x0 - .012, cy2, zb - .06 - i * .040), (.036, wb - wa - .03, .0012), bl, 0, rot=(0, 24, 0)))
        o.append(box((x0 - .012, cy2, zb - .022), (.045, wb - wa - .02, .040), bl, .003))
        for yy in (wa + .22, wb - .22):
            o.append(tube([(x0 - .012, yy, za + .03), (x0 - .012, yy, zb - .04)], .0012, bl, 5))
    return o


def slat_door(x, y1, sign_=None):
    """A sliding door of slatted walnut in an oak frame in a wall that faces -y at y1, its sign above."""
    w, h, y = .98, 2.12, y1
    o = [box((x + s * (w / 2 + .035), y - .03, h / 2), (.07, .10, h), "oak", .004, grain=2) for s in (-1, 1)]
    o.append(box((x, y - .03, h + .035), (w + .14, .10, .07), "oak", .004, grain=0))
    o.append(box((x, y - .02, h / 2), (w, .03, h), material("doorback", col=(.035, .075, .065), rough=.6), 0))
    n = 15
    for i in range(n):
        o.append(box((x - w / 2 + (i + .5) * w / n, y - .045, h / 2), (.046, .022, h - .03), "walnut", .003, grain=2))
    for z in (.10, h - .08, 1.02):
        o.append(box((x, y - .052, z), (w, .024, .10), "walnut", .003, grain=0))
    o.append(tube([(x + w / 2 - .12, y - .072, .92), (x + w / 2 - .12, y - .100, .94), (x + w / 2 - .12, y - .100, 1.20), (x + w / 2 - .12, y - .072, 1.22)], .008, "brass", 12))
    if sign_:
        o += [box((x, y - .020, h + .22), (.82, .018, .190), material("signback", col=(.86, .85, .82), rough=.5), .002), sheet((x, y - .0295, h + .22), .80, .178, pic(sign_, rough=.45), rot=(90, 0, 0))]
    return o


def glass_door(x, y1):
    """The street entrance: two glazed leaves in oak, the estate beyond out of focus."""
    o, w, h, y = [], 1.9, 2.25, y1
    for s in (-1, 1):
        o.append(box((x + s * (w / 2 + .04), y - .03, h / 2), (.08, .10, h), "oak", .004, grain=2))
        for a in (.03, .92):
            o.append(box((x + s * a, y - .035, h / 2), (.055, .045, h), "oak", .004, grain=2))
        for z in (.08, h - .04):
            o.append(box((x + s * .475, y - .035, z), (.86, .045, .15 if z < 1 else .08), "oak", .004, grain=0))
        o.append(tube([(x + s * .075, y - .060, .90), (x + s * .075, y - .100, .90), (x + s * .075, y - .100, 1.35), (x + s * .075, y - .060, 1.35)], .010, "steel", 12))
    o.append(box((x, y - .03, h + .04), (w + .16, .10, .08), "oak", .004, grain=0))
    o.append(sheet((x, y - .012, h / 2), w, h, material("print_view_door", picture=f"{PR}/view.png", emit=(.42, .48, .50), rough=.08, coat=1), rot=(90, 0, 0)))
    return o


def behind(x0, x1, y, h, entry, glazed=False, dado=.93):
    """The wall at the visitor's back (at y, facing +y). It is lit last, by a room that was lit without it, and is drawn
    only for an eye that stands inside."""
    b0, b1 = -x1, -x0                                                # drawn as a wall that faces -y, then turned round
    e, half = -entry, (1.03 if glazed else .56)
    o = [sheet(((b0 + b1) / 2, 0, h / 2), b1 - b0, h, "plaster", rot=(90, 0, 0)), box(((b0 + b1) / 2, -.0015, dado / 2), (b1 - b0, .003, dado), material("dadoback", col=(.03, .10, .085), rough=.7), 0)]
    n = int((b1 - b0) / .058)
    for i in range(n):
        p = b0 + (i + .5) * (b1 - b0) / n
        if abs(p - e) > half:
            o.append(box((p, -.009, dado / 2 + .04), (.044, .018, dado - .08), "walnut", .0025, 1, grain=2))
    for a, c in ((b0, e - half), (e + half, b1)):
        o += [box(((a + c) / 2, -.016, dado + .012), (c - a, .032, .03), "walnut", .003), box(((a + c) / 2, -.011, .04), (c - a, .022, .08), "walnut", .003)]
    o += glass_door(e, 0) if glazed else slat_door(e, 0)
    M = place((0, y, 0), (0, 0, 180))
    bpy.context.view_layer.update()
    for q in o:
        q.matrix_world = M @ q.matrix_world
    return o


def daylight(x0, window, sun=2.6, sky=95):
    wa, wb, za, zb = window
    l = sun_area((x0 - .35, (wa + wb) / 2, (za + zb) / 2 + .12), (x0 + 2, (wa + wb) / 2 + .1, .8), wb - wa, sky, (.80, .90, 1), zb - za)
    l.visible_camera = False
    if sun:
        s = bpy.data.lights.new("sun", "SUN")
        s.energy, s.angle, s.color = sun, math.radians(1.6), (1, .90, .74)
        o = bpy.data.objects.new("sun", s)
        bpy.context.scene.collection.objects.link(o)
        o.rotation_euler = Vector((.86, .34, -.52)).to_track_quat("-Z", "Y").to_euler()


def jar(c, h=.20, r=.062, body=(.86, .87, .84), ring=(.10, .20, .42), lid=True):
    m = material("porcelain%d" % int(body[0] * 100), col=body, rough=.10, coat=.5)
    b = material("cobalt", col=ring, rough=.12)
    k = h / .20
    P = [(0, 0), (r * .70, 0), (r * .74, .004), (r * .86, .04 * k), (r, .105 * k), (r * .97, .145 * k), (r * .74, .172 * k), (r * .62, .178 * k), (r * .62, .186 * k), (0, .186 * k)]
    o = [lathe(P, m, c, 36, scale=1)]
    for z, rr in ((.052, .905), (.128, 1.004)):
        o.append(lathe([(r * rr + .0002, z * k), (r * rr + .0008, (z + .003) * k), (r * rr + .0002, (z + .006) * k)], b, c, 36, scale=1))
    if lid:
        L = [(r * .72, .184 * k), (r * .74, .190 * k), (r * .60, .202 * k), (r * .22, .211 * k), (r * .12, .214 * k), (r * .16, .222 * k), (r * .10, .229 * k), (0, .230 * k)]
        o.append(lathe(L, m, c, 36, scale=1))
    return o


def plant(c, h=1.35, n=26, seed=3):
    r = np.random.default_rng(seed)
    pot = material("pot", col=(.30, .33, .33), rough=.55)
    o = [lathe([(0, 0), (.115, 0), (.125, .01), (.155, .27), (.160, .28), (.150, .285), (.143, .25), (0, .25)], pot, c, 36, scale=1), cyl((c[0], c[1], .245), .143, .01, material("soil", col=(.05, .035, .025), rough=1))]
    stem, leaf = material("stem", col=(.10, .07, .035), rough=.8), material("leaf", col=(.028, .085, .022), rough=.22, coat=.3)
    for s in range(3):
        a = s * 2.1 + .4
        top = np.array([math.cos(a) * .10, math.sin(a) * .10, h * (.80 + .1 * s)])
        pts = [np.array(c) + [0.03 * math.cos(a), .03 * math.sin(a), .24] + (top - [0, 0, .24]) * t + np.array([.02 * math.sin(5 * t + s), .02 * math.cos(4 * t), 0]) for t in np.linspace(0, 1, 9)]
        o.append(tube(pts, np.linspace(.010, .005, 9), stem, 7))
        for i in range(n // 3 + 1):
            t = .28 + .72 * i / (n // 3)
            p = pts[0] + (pts[-1] - pts[0]) * t
            az = i * 2.4 + s + r.random() * .5
            el = .25 + .6 * t + r.random() * .2
            L, W = .20 + .05 * r.random(), .062
            d = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
            side = np.cross(d, [0, 0, 1])
            side /= np.linalg.norm(side)
            nn = np.cross(side, d)
            def f(u, v, p=p, d=d, side=side, nn=nn, L=L, W=W):
                w = W * math.sin(math.pi * min(1, v * 1.02) ** .8) * (1 - .15 * v) + .0015
                x = (u - .5) * 2
                return p + d * (.03 + v * L) + side * x * w + nn * (abs(x) * w * .35) - np.array([0, 0, 1]) * (.38 * L * v * v)
            o.append(grid(f, 6, 10, leaf, "leaf", scale=.2))
    return o


def books(c, w, h, d=.17, u=(0, .5)):
    m = pic("books", rough=.55)
    o = [sheet((c[0], c[1] - d / 2 - .0005, c[2] + h / 2), w, h, m, rot=(90, 0, 0), uv=((u[0], 0), (u[1], 1)))]
    o.append(box((c[0], c[1], c[2] + h / 2), (w, d, h), material("pages", col=(.62, .56, .44), rough=.9), .001))
    return o


def shelf_wall(x0, x1, y, h=2.15, d=.34, cols=3):
    """An open cabinet of rosewood with cupboards below, against the wall behind the patient."""
    o, w = [], x1 - x0
    W = "rosewood"
    for i in range(cols + 1):
        o.append(box((x0 + w * i / cols, y - d / 2, h / 2), (.026, d, h), W, .003, grain=2))
    for z in (.06, .82, 1.20, 1.55, 1.88, h):
        o.append(box(((x0 + x1) / 2, y - d / 2, z), (w + .026, d + (.02 if z in (.82, h) else 0), .026), W, .003, grain=0))
    o.append(box(((x0 + x1) / 2, y - .008, h / 2), (w, .012, h), W, 0, grain=0))
    o.append(box(((x0 + x1) / 2, y - d / 2, h + .03), (w + .07, d + .05, .035), W, .008, grain=0))
    for i in range(cols * 2):
        cw = w / cols / 2
        cx = x0 + cw * (i + .5)
        o.append(box((cx, y - d - .006, .44), (cw - .020, .020, .70), W, .004, grain=2))
        o.append(box((cx, y - d - .019, .44), (cw - .110, .010, .58), W, .006, grain=2))
        o.append(lathe([(0, 0), (.010, 0), (.011, .004), (.006, .012), (.012, .022), (.0, .027)], "brass", (cx + (.07 if i % 2 == 0 else -.07), y - d - .016, .52), 20, rot=(90, 0, 0)))
    cw = w / cols
    r = np.random.default_rng(8)
    for i in range(cols):
        a = x0 + cw * i + .03
        b = a + cw - .06
        for j, z in enumerate((.833, 1.213, 1.563, 1.893)):
            k = (i * 3 + j * 2) % 5
            yy = y - d * .55
            if k in (0, 3):
                for t in range(3):
                    o += jar((a + .085 + t * (b - a - .17) / 2, yy, z), .20 + .02 * (t % 2), .060 + .004 * ((t + i) % 2), body=(.86, .87, .84) if (i + j) % 2 else (.40, .52, .47))
            elif k == 1:
                bw = min(.34, b - a - .1)
                o += books((a + bw / 2, yy + .02, z), bw, .225, .17, (.1 * i, .1 * i + .42))
                o += jar((b - .075, yy, z), .16, .055, (.40, .52, .47))
            elif k == 2:
                o += books((a + .13, yy + .02, z), .24, .21, .17, (.5, .8))
                o.append(box((a + .36, yy, z + .012), (.16, .20, .024), material("book2", col=(.17, .05, .04), rough=.6), .002))
                o.append(box((a + .36, yy + .005, z + .036), (.15, .19, .022), material("book3", col=(.05, .10, .13), rough=.6), .002, rot=(0, 0, 6)))
            else:
                o += jar(((a + b) / 2 - .10, yy, z), .25, .080)
                o += jar(((a + b) / 2 + .12, yy, z), .18, .060, (.40, .52, .47))
    return o


def pillow(c, L=.20, W=.10, H=.045, rot=0):
    """The pulse pillow: a brocade bolster, dented where wrists have lain."""
    def f(u, v):
        x, y = (u - .5) * 2, (v - .5) * 2
        e = (max(0, 1 - abs(x) ** 5) ** .5) * (max(0, 1 - abs(y) ** 3.2) ** .5)
        return x, y, e
    def top(u, v):
        x, y, e = f(u, v)
        z = H * (.42 + .58 * e) * (1 - .12 * math.exp(-(x / .35) ** 2)) + .0006 * math.sin(x * 46) * math.sin(y * 21) * e
        return (x * L / 2 * (1 - .02 * y * y), y * W / 2, max(z, H * .40) if e > 0 else H * .40)
    def bot(u, v):
        x, y, e = f(1 - u, v)
        return (x * L / 2 * (1 - .02 * y * y), y * W / 2, H * .42 * (1 - e * .98))
    a, b = grid(top, 56, 28, "brocade"), grid(bot, 28, 14, "brocade")
    piping = tube([Vector(top(t, 0)) if s == 0 else Vector(top(1, t)) if s == 1 else Vector(top(1 - t, 1)) if s == 2 else Vector(top(0, 1 - t)) for s in range(4) for t in np.linspace(0, 1, 14)[:-1]], .0022, material("gold", col=(.45, .30, .09), rough=.5), 6, closed=True)
    for o in (a, b, piping):
        o.matrix_world = place(c, (0, 0, rot))
    return [a, b, piping]


def tongue_station(c, rot=0):
    """The standard-light imaging stand: a ring light with a camera in its middle and a colour card arm."""
    M = Matrix.Translation(Vector(c)) @ Euler((0, 0, math.radians(rot))).to_matrix().to_4x4()
    wh, dk = material("abs", col=(.80, .81, .80), rough=.32), material("dark", col=(.02, .022, .024), rough=.3)
    ring = material("ringlight", col=(1, 1, 1), emit=(2.2, 2.25, 2.3))
    t = [(.118 + .022 * math.cos(a), .013 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)]
    o = [box((0, 0, .012), (.20, .16, .024), wh, .006), tube([(0, .05, .02), (0, .055, .12), (0, .045, .20)], .010, wh, 12),
         lathe(t, wh, (0, .02, .33), 48, rot=(90, 0, 0), scale=1), lathe([(.103, .0135), (.133, .0135)], ring, (0, .02, .33), 48, rot=(90, 0, 0), scale=1),
         box((0, .02, .33), (.066, .05, .066), dk, .008), cyl((0, -.012, .33), .020, .022, dk, rot=(90, 0, 0)), cyl((0, -.0245, .33), .013, .004, material("lens", col=(.01, .012, .03), rough=.05, coat=1), rot=(90, 0, 0)),
         tube([(-.033, .02, .33), (-.10, .02, .33)], .004, wh, 8), tube([(.033, .02, .33), (.10, .02, .33)], .004, wh, 8), tube([(0, .045, .20), (0, .02, .215)], .009, wh, 10)]
    for x in o:
        x.matrix_world = M @ x.matrix_world
    return o


def armchair(y=.0, seat=.45, w=.56):
    o, W = [], "walnut"
    for sx in (-1, 1):
        x = sx * w / 2
        o += [box((x, y - .22, seat / 2 + .10), (.036, .036, seat + .20), W, .006, grain=2), box((x, y + .24, .46), (.036, .040, .92), W, .006, rot=(-5, 0, 0), grain=2)]
        o.append(box((x, y - .01, seat + .215), (.055, .54, .024), W, .009, grain=1))
        o.append(box((x, y, seat - .05), (.022, .46, .05), W, .004, grain=1))
    for z in (.62, .72, .83, .90):
        o.append(box((0, y + .235 + (z - .46) * .09, z), (w, .020, .055), W, .006, rot=(-5, 0, 0), grain=0))
    o += [box((0, y - .22, seat - .05), (w, .022, .05), W, .004), box((0, y + .22, seat - .05), (w, .022, .05), W, .004)]
    def f(u, v):
        x, yy = (u - .5) * 2, (v - .5) * 2
        e = (max(0, 1 - abs(x) ** 8) * max(0, 1 - abs(yy) ** 8)) ** .5
        return (x * (w / 2 - .02), y + yy * .235, seat - .025 + .040 * e ** .5 - .012 * math.exp(-((x / .6) ** 2 + (yy / .6) ** 2)))
    o.append(grid(f, 24, 24, "leather"))
    return o


def desk(x0, x1, y0, y1, z):
    """z: the top's height."""
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    o = [box((cx, cy, z - .016), (w, d, .032), "oak", .004, 3, grain=0), box((cx, cy, z - .06), (w - .12, d - .12, .05), "oak", .003, grain=0)]
    for x in (x0 + .05, x1 - .05):
        for y in (y0 + .05, y1 - .05):
            o.append(box((x, y, (z - .032) / 2), (.055, .055, z - .032), "oak", .006, grain=2, taper=1.0))
    return o


def desk_things(x0, x1, y0, y1, z, side=1):
    o = []
    alu, dk = material("alu2", col=(.60, .61, .62), rough=.30, metal=.9), material("dark", col=(.02, .022, .024), rough=.3)
    # a monitor turned to the practitioner, seen from behind and the side
    X, Y = x1 - .22, y0 + .30
    M = place((X, Y, z), (0, 0, 180 + 52))
    s = [box((0, 0, .008), (.22, .17, .012), alu, .004), box((0, .03, .13), (.05, .014, .26), alu, .003), box((0, .010, .285), (.50, .018, .31), dk, .005), sheet((0, .000, .285), .485, .295, material("print_screen", picture=f"{PR}/screen.png", rough=.25, emit=None), rot=(90, 0, 0))]
    for q in s:
        q.matrix_world = M @ q.matrix_world
    o += s
    # record form, pen, tea, reflex hammer
    o.append(sheet((x0 + .52, y0 + .17, z + .0012), .21, .297, pic("form", rough=.75), rot=(0, 0, -7)))
    o.append(box((x0 + .52, y0 + .17, z + .0004), (.212, .299, .0008), material("sheetedge", col=(.85, .85, .82), rough=.9), 0, rot=(0, 0, -7)))
    o.append(tube([(x0 + .64, y0 + .10, z + .005), (x0 + .70, y0 + .22, z + .005)], [.004, .0045], material("pen", col=(.03, .10, .09), rough=.25, coat=.4), 12))
    cup = material("celadon", col=(.34, .48, .41), rough=.10, coat=.6)
    cx, cy = x0 + .20, y0 + .20
    o.append(lathe([(0, .004), (.026, .003), (.028, 0), (.030, .004), (.041, .040), (.043, .072), (.0415, .074), (.0395, .070), (.037, .040), (.024, .010), (0, .009)], cup, (cx, cy, z), 40, scale=1))
    o.append(cyl((cx, cy, z + .060), .0385, .001, material("tea", col=(.18, .075, .02), rough=.03, coat=1), bevel=0))
    o.append(lathe([(0, 0), (.055, .001), (.066, .008), (.064, .010), (.052, .004), (0, .004)], cup, (cx, cy, z - .0005), 40, scale=1))
    return o


def chart_scroll(c, w=.40, h=1.25):
    o = [sheet((c[0], c[1] - .006, c[2]), w, h, pic("scroll", rough=.85), rot=(90, 0, 0)), box((c[0], c[1] - .003, c[2]), (w + .07, .004, h + .16), material("silk", "brocade", (.16, .55, .75), sheen=.3), 0)]
    for z in (h / 2 + .085, -h / 2 - .085):
        o.append(cyl((c[0], c[1] - .012, c[2] + z), .011, w + .12, "walnut", rot=(0, 90, 0)))
    o.append(tube([(c[0] - .12, c[1] - .012, c[2] + h / 2 + .09), (c[0], c[1] - .006, c[2] + h / 2 + .19), (c[0] + .12, c[1] - .012, c[2] + h / 2 + .09)], .0015, material("cord", col=(.35, .06, .05), rough=.8), 6))
    return o


def consult(key):
    """key: where the seated patient's right wrist, seat and feet are."""
    wx, wy, wz = key["wrist"]
    z = wz - .066
    dy1 = min(wy + .16, key["belly"] - .05)
    win = (.55, 1.95, .95, 2.25)
    G = {}
    G["room"] = shell(-2.0, 1.9, -2.2, 2.35, window=win, skip=("s",), dado=.93) + lamps([(-.7, .1), (.75, .1)], power=5.5)
    G["furniture"] = shelf_wall(-.55, 1.60, 2.33) + plant((-1.55, 2.0 - .02, 0)) + chart_scroll((-1.02, 2.335, 1.72)) + armchair(.03, key["seat"])
    D = desk(-.80, .80, dy1 - .72, dy1, z)
    G["desk"] = D + pillow((wx, wy + .005, z), rot=key.get("turn", 0)) + desk_things(-.80, .80, dy1 - .72, dy1, z) + tongue_station((-.55, dy1 - .24, z), 150)
    daylight(-2.0, win, 3.0, 210)
    panel((-1.50, -1.30, 1.80), (0, -.12, 1.15), .70, .55, 58)      # the key: from his right and a little above, so that a face has a lit side and a shaded one
    world((.62, .72, .85), .11)
    return G, dict(desk=z, dy=dy1)


def panel(c, look, w, h, power, tint=(1, .93, .84)):
    """A flat soft light that reflections show too."""
    m = material("panel%d" % int(power * 10), col=(.9, .9, .9), rough=.6, emit=[power * t for t in tint])
    o = sheet((0, 0, 0), w, h, m)
    o.location = c
    aim(o, look)
    o.rotation_euler = (Vector(look) - Vector(c)).to_track_quat("Z", "Y").to_euler()
    o.name = "panel"
    back = sheet((0, 0, 0), w * 1.02, h * 1.02, material("panel_back", col=(.03, .03, .03), rough=1))       # it shines one way only
    d = (Vector(look) - Vector(c)).normalized()
    back.location = Vector(c) - d * .01
    back.rotation_euler = o.rotation_euler
    return o


def rail_sheet(x, y0, y1, z, h, mat, waves=9, amp=.028, seed=1):
    """A curtain hanging from a rail along y."""
    r = np.random.default_rng(seed)
    ph = r.random(4) * 6
    def f(u, v):
        t = 1 - v
        a = amp * (.45 + .75 * t) * (math.sin(u * waves * 2 * math.pi + ph[0]) + .35 * math.sin(u * waves * 4.6 * math.pi + ph[1] + t))
        return (x + a, y0 + (y1 - y0) * u + .008 * math.sin(u * waves * 4 * math.pi) * t, z - h * (1 - v))
    return grid(f, waves * 18, 14, mat, "curtain")


def couch(cx, y0, y1, top, w=.70, face=None):
    """A treatment couch, padded, its face hole at the head end (y0)."""
    o, W = [], "oak"
    L = y1 - y0
    pad, hole = .075, face or (cx, y0 + .16)
    n, m = 90, 40
    def f(u, v):
        x, y = (u - .5) * 2, (v - .5) * 2
        e = (max(0, 1 - abs(x) ** 26) * max(0, 1 - abs(y) ** 60)) ** .5
        X, Y = cx + x * w / 2, y0 + v * L
        z = top - pad * (1 - e ** .7)
        d = math.hypot((X - hole[0]) / .062, (Y - hole[1]) / .085)
        z -= .085 / (1 + math.exp((d - 1.0) * 14)) + .010 * math.exp(-max(0, d - 1.1) ** 2 * 6)
        return (X, Y, z)
    o.append(grid(f, m, n, "leather", "pad", scale=.25))
    o.append(box((cx, y0 + L / 2, top - pad - .012), (w - .01, L - .01, .028), W, .004, grain=1))
    for sx in (-1, 1):
        for y in (y0 + .14, y1 - .14):
            o.append(box((cx + sx * (w / 2 - .05), y, (top - pad - .025) / 2), (.065, .065, top - pad - .025), W, .008, grain=2))
        o.append(box((cx + sx * (w / 2 - .05), y0 + L / 2, top - pad - .075), (.030, L - .3, .095), W, .004, grain=1))
        o.append(box((cx + sx * (w / 2 - .05), y0 + L / 2, .18), (.030, L - .3, .06), W, .004, grain=1))
    for y in (y0 + .14, y1 - .14):
        o.append(box((cx, y, top - pad - .075), (w - .12, .030, .095), W, .004, grain=0))
    o.append(box((cx, y0 + L / 2, .215), (w - .13, L - .34, .018), W, .003, grain=1))
    for i in range(3):
        o.append(box((cx + .02 * i, y1 - .45, .245 + i * .042), (.40, .30, .040), "towel", .016, 4))
    return o


def belly_pillow(c, low, L=.50, W=.32, H=.13):
    """The pillow under his abdomen: a cotton slip, pressed down where he lies. low(x, y): the underside of the body."""
    def top(u, v):
        x, y = (u - .5) * 2, (v - .5) * 2
        e = (max(0, 1 - abs(x) ** 4) ** .5) * (max(0, 1 - abs(y) ** 3) ** .5)
        X, Y = c[0] + x * L / 2, c[1] + y * W / 2
        z = c[2] + H * (.40 + .60 * e) + .0025 * math.sin(x * 19 + 3 * y) * math.sin(y * 13) * e
        return (X, Y, max(c[2] + .02, min(z, low(X, Y) + .003)))
    def bot(u, v):
        x, y = (.5 - u) * 2, (v - .5) * 2
        e = (max(0, 1 - abs(x) ** 4) ** .5) * (max(0, 1 - abs(y) ** 3) ** .5)
        return (c[0] + x * L / 2, c[1] + y * W / 2, c[2] + H * .40 * (1 - e))
    return [grid(top, 60, 44, "cotton"), grid(bot, 30, 20, "cotton")]


def paper_cover(cx, y0, y1, top, w=.56):
    m = material("crepe", "paper", (1, 1, 1), rough=.9)
    def f(u, v):
        x, y = cx + (u - .5) * w, y0 + v * (y1 - y0)
        return (x, y, top + .0022 + .0014 * math.sin(y * 71 + 3 * math.sin(x * 23)) * math.sin(x * 37 + y * 9))
    return [grid(f, 26, 60, m, "paper")]


def stool(c, h=.50):
    st = material("chrome", col=(.62, .63, .64), rough=.18, metal=1)
    o = [lathe([(0, h - .07), (.165, h - .07), (.175, h - .05), (.176, h - .02), (.165, h - .002), (.10, h + .004), (0, h + .002)], "leather", (c[0], c[1], 0), 40), cyl((c[0], c[1], h * .5), .020, h * .8, st)]
    for k in range(5):
        a = k * 2 * math.pi / 5 + .3
        o.append(tube([(c[0] + .02 * math.cos(a), c[1] + .02 * math.sin(a), .10), (c[0] + .25 * math.cos(a), c[1] + .25 * math.sin(a), .065)], .013, st, 10))
        o.append(cyl((c[0] + .25 * math.cos(a), c[1] + .25 * math.sin(a), .028), .026, .022, material("dark", col=(.02, .022, .024), rough=.3), rot=(90, 0, math.degrees(a))))
    return o


def trolley(c, rot=0):
    """The acupuncture trolley: two steel trays, needles, swabs, a kidney dish and a yellow sharps bin."""
    st = "steel"
    M = place(c, (0, 0, rot))
    o = []
    for x in (-.29, .29):
        for y in (-.20, .20):
            o.append(cyl((x, y, .46), .011, .80, st, seg=16))
            o.append(cyl((x, y, .036), .036, .024, material("dark", col=(.02, .022, .024), rough=.3), rot=(90, 0, 0)))
    for z in (.30, .84):
        o.append(box((0, 0, z), (.60, .42, .006), st, .002, grain=0))
        for y in (-.21, .21):
            o.append(box((0, y, z + .018), (.60, .004, .036), st, .0015, grain=0))
        for x in (-.30, .30):
            o.append(box((x, 0, z + .018), (.004, .42, .036), st, .0015, grain=1))
    Z = .845
    yel, wh = material("sharps", col=(.80, .50, .02), rough=.35), material("abs", col=(.80, .81, .80), rough=.32)
    red = material("redlid", col=(.55, .03, .02), rough=.35)
    o += [box((.19, .10, Z + .085), (.13, .12, .17), yel, .012, 3), box((.19, .10, Z + .180), (.135, .125, .022), red, .006), cyl((.19, .10, Z + .194), .034, .008, material("dark", col=(.02, .022, .024), rough=.3))]
    o.append(box((.19, .0398, Z + .085), (.09, .0006, .07), material("label", col=(.75, .75, .72), rough=.7), 0))
    # swab jar
    o.append(lathe([(0, 0), (.036, 0), (.040, .004), (.040, .078), (.036, .080), (.034, .076), (.034, .006), (0, .006)], "steel", (-.20, .11, Z), 40))
    o.append(lathe([(.041, .080), (.042, .084), (.030, .092), (.008, .095), (.008, .103), (0, .105)], "steel", (-.20, .11, Z), 40))
    o.append(lathe([(0, 0), (.036, 0), (.040, .004), (.040, .078), (.036, .080), (.034, .076), (.034, .070), (0, .070)], "steel", (-.10, .13, Z), 40))
    r = np.random.default_rng(2)
    for i in range(9):
        a = r.random() * 6.28
        o.append(lathe([(0, -.011), (.008, -.008), (.011, 0), (.008, .008), (0, .011)], material("cottonball", col=(.86, .86, .84), rough=1, sheen=.4), (-.10 + .020 * math.cos(a) * r.random() ** .5, .13 + .020 * math.sin(a) * r.random() ** .5, Z + .076), 14))
    # tray of needles in paper blisters
    o.append(box((-.12, -.08, Z + .004), (.24, .15, .006), wh, .004))
    foil = material("foil", col=(.70, .71, .72), rough=.22, metal=.8)
    for i in range(10):
        x = -.215 + i * .0205
        o.append(box((x, -.08, Z + .009), (.017, .120, .0022), material("blister", col=(.82, .84, .84), rough=.25, coat=.4), .001))
        o.append(cyl((x, -.075, Z + .0110), .0011, .078, foil, rot=(90, 0, 0), seg=8))
        o.append(cyl((x, -.118, Z + .0112), .0016, .012, material("grip", col=(.35, .20, .05), rough=.3, metal=1), rot=(90, 0, 0), seg=8))
    o.append(box((-.02, .02, .345), (.30, .24, .075), material("boxgreen", col=(.05, .22, .17), rough=.55), .004))
    for q in o:
        q.matrix_world = M @ q.matrix_world
    return o


def heat_lamp(c, head, rot=0):
    """The TDP lamp: a mineral plate in a drum on a jointed arm."""
    wh, dk = material("abs", col=(.80, .81, .80), rough=.32), material("dark", col=(.02, .022, .024), rough=.3)
    c, h = Vector(c), Vector(head)
    o = [cyl((c.x, c.y, .05), .19, .03, wh, seg=40), cyl((c.x, c.y, .50), .015, .92, material("chrome", col=(.62, .63, .64), rough=.18, metal=1)), box((c.x, c.y, .92), (.16, .12, .20), wh, .012)]
    e = Vector(((c.x + h.x) / 2, (c.y + h.y) / 2, max(1.38, h.z + .28)))
    o.append(tube([(c.x, c.y, 1.0), (c.x, c.y, 1.15), e, (h.x, h.y, h.z + .12), (h.x, h.y, h.z + .06)], .009, wh, 10))
    o.append(lathe([(.05, .075), (.078, .070), (.092, .050), (.095, 0), (.090, -.002), (.086, .012), (0, .012)], wh, tuple(h), 44, scale=1))
    o.append(cyl((h.x, h.y, h.z + .010), .083, .004, material("plate", col=(.035, .03, .028), rough=.85), seg=44))
    return o


def poster(c, w, h, m, rot):
    fr = "walnut"
    M = place(c, rot)
    o = [sheet((0, 0, .008), w, h, m)]
    for sx in (-1, 1):
        o.append(box((sx * (w / 2 + .010), 0, .006), (.022, h + .042, .020), fr, .003, grain=1))
        o.append(box((0, sx * (h / 2 + .010), .006), (w + .042, .022, .020), fr, .003, grain=0))
    for q in o:
        q.matrix_world = M @ q.matrix_world
    return o


COUCH = dict(top=.70, y0=-1.02, y1=1.02, w=.72)


def treatment(face, low=None, belly=-.2):
    """The acupuncture and tuina room, couch in the middle, head end towards -y."""
    win = (-.75, .85, .95, 2.25)
    G = {}
    G["room"] = shell(-2.1, 2.3, -2.3, 2.3, window=win, dado=.93, floor_grain=0) + lamps([(-.75, -.1), (.95, -.1)], power=14)
    c = COUCH
    curt = material("curtain", "linen", (.62, .92, .86), sheen=.25)
    cr = [rail_sheet(1.42, -.1, 2.2, 2.25, 2.08, curt), tube([(1.42, -.3, 2.27), (1.42, 2.28, 2.27)], .012, "steel", 12)]
    G["furniture"] = cr + stool((-1.42, .42, 0)) + heat_lamp((1.02, .75, 0), (.62, .72, 1.52)) + plant((-1.72, 1.86, 0), 1.25, seed=5) + chart_scroll((-.62, 2.285, 1.62), .36, 1.1) + poster((.55, 2.285, 1.55), .62, .90, pic("points", rough=.35), (90, 0, 0)) + trolley((-1.30, -1.00, 0), 78)          # clear of the couch: one stands between
    G["couch"] = couch(0, c["y0"], c["y1"], c["top"], c["w"], face) + paper_cover(0, c["y0"] + .36, c["y1"] - .04, c["top"], .60)
    if low:
        G["couch"] += belly_pillow((0, belly, c["top"] + .003), low)
    daylight(-2.1, win, 2.2, 230)
    world((.62, .72, .85), .25)
    return G


HERB_COLS, HERB_ROWS = 9, 8


def drawer_front(c, w, h, label, rot=0):
    o = [box((c[0], c[1], c[2]), (w - .006, .018, h - .006), "rosewood", .004, grain=0), box((c[0], c[1] - .0095, c[2]), (w - .034, .004, h - .034), "rosewood", .003, grain=0)]
    i, j = label % 8, label // 8
    m = material("print_labels", picture=f"{PR}/labels.png", rough=.8)
    o.append(sheet((c[0], c[1] - .0125, c[2] + h * .16), .088, .0385, m, rot=(90, 0, 0), uv=((i / 8 + .002, 1 - (j + 1) / 9 + .002), ((i + 1) / 8 - .002, 1 - j / 9 - .002))))
    o.append(lathe([(0, 0), (.011, 0), (.012, .002), (.008, .005), (.004, .007), (.004, .010), (0, .011)], "brass", (c[0], c[1] - .0115, c[2] - h * .14), 20, rot=(90, 0, 0)))
    a = np.linspace(-.35, math.pi + .35, 15)
    o.append(tube([(c[0] + .013 * math.cos(t), c[1] - .0215, c[2] - h * .14 - .006 - .013 * math.sin(t)) for t in a], .0016, "brass", 7))
    return o


def dispensary():
    """The herbal dispensary seen from the bench: the wall of drawers, jars above, the bench with its scale."""
    G = {}
    x0, x1, y1 = -1.75, 1.75, 1.55
    G["room"] = shell(-2.4, 2.4, -1.9, y1, dado=.93, skip=("s",)) + lamps([(-1.0, -.15), (1.0, -.15)], power=40)
    cab, W = [], "rosewood"
    w, d, z0, dh = (x1 - x0) / HERB_COLS, .42, .10, .205
    yf = y1 - d
    H = z0 + HERB_ROWS * dh
    cab.append(box((0, y1 - d / 2, z0 / 2), (x1 - x0 + .04, d - .04, z0), W, .004, grain=0))
    cab.append(box((0, y1 - .01, H / 2), (x1 - x0, .02, H), W, 0, grain=0))
    for i in range(HERB_COLS + 1):
        cab.append(box((x0 + i * w, y1 - d / 2 + .004, z0 + (H - z0) / 2), (.016, d, H - z0), W, .002, grain=2))
    for j in range(HERB_ROWS + 1):
        cab.append(box((0, y1 - d / 2 + .004, z0 + j * dh), (x1 - x0 + .016, d, .014), W, .002, grain=0))
    cab.append(box((0, y1 - d / 2 - .01, H + .022), (x1 - x0 + .07, d + .05, .034), W, .008, grain=0))
    k = 0
    slots = []
    for j in reversed(range(HERB_ROWS)):
        for i in range(HERB_COLS):
            c = (x0 + (i + .5) * w, yf + .012, z0 + (j + .5) * dh)
            cab += drawer_front(c, w - .012, dh - .010, k % len(prints.HERBS))
            slots.append((prints.HERBS[k % len(prints.HERBS)], [float(t) for t in c]))
            k += 1
    r = np.random.default_rng(5)
    for i in range(13):
        x = x0 + .13 + i * (x1 - x0 - .26) / 12
        h = [.24, .30, .20][i % 3]
        cab += jar((x, y1 - .20 - .03 * (i % 2), H + .039), h, [.075, .085, .065][i % 3], (.86, .87, .84) if i % 2 else (.40, .52, .47))
    G["cabinet"] = cab
    z = .92
    b = [box((0, -.62, z - .018), (2.9, .66, .036), "oak", .005, 3, grain=0), box((0, -.60, z / 2 - .02), (2.8, .56, z - .04), "walnut", .004, grain=2)]
    st, dk = "steel", material("dark", col=(.02, .022, .024), rough=.3)
    wh = material("abs", col=(.80, .81, .80), rough=.32)
    # the balance: an electronic scale with a steel pan
    b += [box((0, -.60, z + .028), (.21, .26, .050), wh, .010, 3), box((0, -.722, z + .034), (.12, .012, .030), dk, .003, rot=(-18, 0, 0)), cyl((0, -.575, z + .060), .030, .014, dk), cyl((0, -.575, z + .0685), .092, .003, st, seg=56)]
    # a brass mortar, a stack of paper, a rack for the packed sachets
    b.append(lathe([(0, 0), (.040, 0), (.042, .004), (.034, .014), (.040, .035), (.052, .085), (.054, .092), (.050, .092), (.046, .082), (.030, .030), (0, .024)], "brass", (1.12, -.48, z), 44))
    b.append(tube([(1.10, -.485, z + .045), (1.17, -.44, z + .17)], [.012, .008], "brass", 14))
    for i in range(3):
        b.append(box((-1.12 + .004 * i, -.50, z + .003 + i * .005), (.26, .26, .0045), "paper", .001, rot=(0, 0, 3 * i)))
    b.append(box((1.02, -.76, z + .012), (.36, .20, .022), "walnut", .006, grain=0))
    G["bench"] = b
    world((.72, .78, .85), .30)
    return G, slots
