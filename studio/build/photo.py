"""The skin of a scanned head: colour, relief and gloss, read from photographs of several people and put together.

From each photograph only part is taken: the tone of one, the fine grain of another, the lines of a third. The light
the pictures were taken in is removed as far as it can be, eye sockets and nostrils are filled with skin, and the whole
is brought to the colour measured on Chinese cheeks (paint.SKIN), as the body's painted skin is."""
from scipy.ndimage import gaussian_filter, map_coordinates, binary_dilation, zoom
from paint import *
import scan

LUM = L([.2126, .7152, .0722])


def tga(path):
    from PIL import Image
    return np.asarray(Image.open(path).convert("RGB"), np.float32) / 255


def soft(a, mask, s):
    """A blur that looks only at what is skin."""
    w = gaussian_filter(mask.astype(np.float32), s)
    f = lambda x: gaussian_filter(x * mask, s) / np.maximum(w, 1e-4)
    return f(a) if a.ndim == 2 else np.stack([f(a[..., k]) for k in range(a.shape[2])], -1)


def fill(c, hole, steps=(2, 5, 12, 26)):
    """Close holes with what lies round them, near first."""
    c, m = c.copy(), ~hole
    for s in steps:
        w = gaussian_filter(m.astype(np.float32), s)
        ok = ~m & (w > .02)
        b = np.stack([gaussian_filter(c[..., k] * m, s) for k in range(3)], -1)
        c[ok] = b[ok] / w[ok][:, None]
        m = m | ok
    return c


_photo = {}


def photo(k):
    """A head photograph in linear light, its sockets and nostrils closed, and how dark it is where hair grows."""
    if k in _photo:
        return _photo[k]
    c = linear(tga(f"{scan.PHOTO}/{k}_head_color.tga"))
    px = {**scan.POINTS, **scan.OWN[k]}
    yy, xx = np.mgrid[0:2048, 0:2048]
    hole = np.zeros((2048, 2048), bool)
    for flip in (0, 1):
        X = 2047 - xx if flip else xx
        a, b = px[36], px[39]
        u = np.clip((X - a[0]) / (b[0] - a[0]), 0, 1)
        up = np.interp(u, [0, .3, .65, 1], [a[1], px[37][1], px[38][1], b[1]])
        lo = np.interp(u, [0, .3, .68, 1], [a[1], px[41][1], px[40][1], b[1]])
        box = (X > a[0] - 6) & (X < b[0] + 10) & (yy > up - 10) & (yy < lo + 9)
        r, g, bl = c[..., 0], c[..., 1], c[..., 2]
        red = (r < .30) & (g < .075) & (r > g * 2.2)
        hole |= box & red | (X > a[0] + 8) & (X < b[0] - 6) & (yy > up + 3) & (yy < lo - 2)
        n = (np.abs(X - 992) < 34) & (np.abs(yy - 725) < 26) & (c @ LUM < .055)
        hole |= binary_dilation(n, iterations=3)
    hole = binary_dilation(hole, iterations=3)
    c = fill(c, hole)
    _photo[k] = c, hole
    return _photo[k]


def sample(img, u, v):
    """Cubic reading of a picture at u, v in 0..1 (from the top left)."""
    q = L([v * img.shape[0] - .5, u * img.shape[1] - .5])
    f = lambda a: map_coordinates(a, q, order=3, mode="nearest", prefilter=True)
    return f(img) if img.ndim == 2 else np.stack([f(img[..., k]) for k in range(img.shape[2])], -1)


def head_skin(p, part, size, o, jo):
    """One sheet of a scanned head (0: the face, 5: ears, skull and neck). -> Surface, colour, height, roughness."""
    S, r = p.scan, p.scan.o
    m = p.refined([0, 1, 5, 6] if part == 5 else [0, 5], 1)
    s = Surface(m, [part], size, p.names)
    P = s.P
    mask = s.mask
    mm = np.sqrt(np.median(np.linalg.norm(np.gradient(s.P2[..., 0], axis=1)[mask][:, None] ** 2 + np.gradient(s.P2[..., 2], axis=1)[mask][:, None] ** 2 + np.gradient(s.P2[..., 1], axis=1)[mask][:, None] ** 2, axis=1)))
    mm = 1 / max(mm * 1000, 1e-3)                # texels to a millimetre
    say_ = {}
    read = {}
    bk = r.get("brow", r["tone"])
    for k in {r["tone"], r["fine"], bk, *r["lines"]}:
        img_, hole = photo(k)
        read[k] = np.maximum(s.sheet(sample(img_, s.m[k + "_u"], s.m[k + "_v"])), .002)
    F = p.F
    x, y, z = P.T
    ez = F.eye["L"][2]
    dist = lambda q: np.linalg.norm(P - q, axis=1)
    sheet = lambda a: s.sheet(a.astype(np.float32))
    # ---- where things are, on this head
    cheek = np.maximum(np.exp(-(dist(S.lm[41] + [-.004, .0, -.026]) / .016) ** 2), np.exp(-(dist(S.lm[46] + [.004, .0, -.026]) / .016) ** 2))
    lid = np.maximum(np.exp(-(cKDTree(S.v[S.rim("L")]).query(P)[0] / .0035) ** 2), np.exp(-(cKDTree(S.v[S.rim("R")]).query(P)[0] / .0035) ** 2))
    lips = cKDTree(S.v[S.rim(what="lips")]).query(P)[0]
    hairy = s.sheet(p.hairy(P))
    lumi = lambda a: np.log(np.maximum(a @ LUM, 1e-3))
    bare = mask & (hairy < .35)
    # ---- tone: the picture's own light taken out of its broad shading
    base_ = read[r["tone"]]
    if bk != r["tone"]:                          # the brows, and the skin they sit in, from another sitter
        zb = np.interp(np.abs(x), *zip(*sorted((abs(S.lm[i][0]), S.lm[i][2]) for i in range(22, 27))))
        w = s.sheet(smooth(.017, .010, np.abs(z - zb)) * smooth(.074, .060, np.abs(x)) * smooth(.004, .010, np.abs(x)) * (y < F.nose[1] + .06))[..., None]
        a_, b_ = (np.exp(soft(np.log(read[k]), bare, 14 * mm)) for k in (r["tone"], bk))
        base_ = np.exp(np.log(base_) * (1 - w) + np.log(read[bk] * a_ / b_) * w)
    l = lumi(base_)
    lc = np.log(np.maximum(base_, .002))         # its shaded parts are also browner: each colour is evened by itself
    wide = soft(lc, bare, 9 * mm)
    known = getattr(S, "_known", None)           # measured on the face, used for the rest of the head too
    mid = known[0] if known else np.median(wide[bare], axis=0)
    wl = (wide - mid) @ LUM
    col = base_ * np.exp(-.60 * wl[..., None] - .82 * (wide - mid - wl[..., None]))
    # grain: another picture's finest detail in place of this one's; lines: the next coarser band of an older face
    fineb = lambda a, lo, hi: soft(a, mask, lo) - soft(a, mask, hi) if lo else a - soft(a, mask, hi)
    add = 0
    if r["fine"] != r["tone"]:
        add = add - fineb(l, 0, .7 * mm) + fineb(lumi(read[r["fine"]]), 0, .7 * mm)
    lines = np.zeros_like(l)
    keep = 1 - s.sheet(np.clip(smooth(.008, .004, lips) + lid * .8, 0, 1)) - hairy
    for k, a in r["lines"].items():
        q = fineb(lumi(read[k]), 0, 3.2 * mm)
        q = np.clip(q, -.55, .25) * np.clip(keep, 0, 1)
        lines += a * q
    col = col * np.exp(add + lines)[..., None]
    # ---- to the measured colour of a cheek, as the body is
    c0 = known[1] if known else (col * s.sheet(cheek)[..., None])[mask].sum(0) / cheek.sum()
    S._known = mid, c0
    want = lab_rgb(L(SKIN["cheek"]) + [o.get("lighter", 0), 0, 0])
    col = col * (want / c0) ** r.get("match", 1.0)
    # the brows grow as hairs of their own: the picture's stay only as the shade between them
    w = s.sheet(smooth(.05, .5, p.browy(P)))[..., None] * .55
    lg = np.log(np.maximum(col, .002))
    far = soft(lg, bare & (w[..., 0] < .02), 7 * mm)
    col = np.exp(lg + w * np.clip(far - lg, 0, None))
    # lips: the shape and the lines are the photograph's; the gloss and make-up of the sitting give way to plain lip colour
    ring = S.lm[48:60][:, [0, 2]]
    a_ = np.arctan2(ring[:, 1] - F.mouth[2], ring[:, 0])
    o_ = np.argsort(a_)
    th, rr = a_[o_], np.hypot(ring[:, 0], ring[:, 1] - F.mouth[2])[o_]
    th, rr = np.concatenate([th - 2 * np.pi, th, th + 2 * np.pi]), np.tile(rr, 3)
    rad = np.hypot(x, z - F.mouth[2])
    lip_ = smooth(.0009, -.0009, rad - np.interp(np.arctan2(z - F.mouth[2], x), th, rr)) * (y < F.nose[1] + .05)
    lip2 = gaussian_filter(s.sheet(lip_), .35 * mm)
    l3 = lumi(col)
    q = l3 - soft(l3, mask, 4.5 * mm)
    plain = lab_rgb(L(r.get("lips", (46, 20, 12)))) * np.exp(np.where(q > 0, .15, .9) * q)[..., None]
    col = np.exp(np.log(col) * (1 - .78 * lip2[..., None]) + np.log(np.maximum(plain, .002)) * .78 * lip2[..., None])
    # ---- the neck runs into the body's own painted skin
    w = s.m["joined"] * smooth(p.low + .055, p.low + .012, P[:, 2] - .10 * np.clip(P[:, 1], 0, .05))
    if (w > .01).any():
        b, hb_, rb = body(s, {**o, "moles": .35}, jo)
        c = col[mask]
        k = w[:, None]
        c = np.exp(np.log(np.maximum(c, .002)) * (1 - k) + np.log(np.maximum(b, .002)) * k)
        col = s.sheet(c)
    # ---- relief: what is darker than its surroundings lies deeper (pores, creases)
    l2 = lumi(col)
    pore, fold = fineb(l2, .12 * mm, .8 * mm), fineb(l2, .5 * mm, 3.0 * mm)
    hair_ = np.clip(np.maximum(hairy, 2.2 * gaussian_filter(hairy, 2.5 * mm)) + s.sheet(p.browy(P)), 0, 1)
    h = (.00032 * np.clip(pore, -.35, .25) * (1 - .8 * hair_) + .00042 * np.clip(fold, -.5, .3) * (1 - .9 * hair_) * np.clip(keep + .35, 0, 1))[mask] * (.25 + .75 * smooth(.002, .008, lips))
    # the finest net, below what the photographs resolve
    roots, _, _, _ = scatter(s.v, s.tri, 1.6e6, o.get("seed", 1) + 9)
    d, _ = cells(P, roots, 2)
    oil = np.exp(-(dist(F.nose + [0, .008, .008]) / .020) ** 2) + .75 * np.exp(-((z - ez - .050) / .022) ** 2) * np.exp(-(x / .045) ** 2) + .5 * np.exp(-(dist([0, F.mouth[1] + .004, F.chin + .012]) / .014) ** 2) + .30 * cheek
    h -= .000030 * smooth(.00032, .00006, d[:, 0])
    h -= .000012 * (1 - smooth(0, .00030, d[:, 1] - d[:, 0]))
    lip = smooth(.0075, .0045, lips) * (np.abs(x) < F.corner * .98)
    rough = .51 - .15 * np.clip(oil, 0, 1) + .05 * fbm(P, 140, 3, 5) - .16 * lip - .06 * lid
    rough = rough - .25 * np.clip(pore[mask], -.3, .15)
    rough = rough + .12 * hair_[mask]
    return s, col[mask], h, np.clip(rough, .24, .85)
