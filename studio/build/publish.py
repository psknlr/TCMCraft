"""PNG working pictures -> the WebP files the page loads.  publish.py <assets dir> [tiles|prints|skin name...]"""
import os, sys, glob
import numpy as np
from PIL import Image
out = sys.argv[1]
T, P, C = os.environ.get("TILES", "/tmp/tiles"), os.environ.get("PRINTS", "/tmp/prints"), os.environ.get("CACHE", "/tmp/cache")
def put(src, dst, size=None, q=88):
    im = Image.open(src).convert("RGB")
    if size and max(im.size) > size:
        im = im.resize((size * im.size[0] // max(im.size), size * im.size[1] // max(im.size)), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, quality=q, method=5)
if "tiles" in sys.argv:
    for f in glob.glob(T + "/*.png"):
        put(f, f"{out}/tiles/{os.path.basename(f)[:-4]}.webp", 1024 if "_col" in f else 512, 84 if "_col" in f else 90)
if "prints" in sys.argv:
    for f in glob.glob(P + "/*.png"):
        put(f, f"{out}/prints/{os.path.basename(f)[:-4]}.webp", 2048, 88)
for a in sys.argv[2:]:
    if ":" in a:       # scene:skin
        sc, sk = a.split(":")
        put(f"{C}/{sk}_col.png", f"{out}/{sc}/{sk}_col.webp", None, 88)
        n, r = np.array(Image.open(f"{C}/{sk}_nrm.png").convert("RGB")), np.array(Image.open(f"{C}/{sk}_rgh.png").convert("L"))
        n[..., 2] = r
        Image.fromarray(n).save(f"{out}/{sc}/{sk}_rel.webp", quality=90, method=5)
