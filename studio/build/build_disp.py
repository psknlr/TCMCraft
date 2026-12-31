"""The herbal dispensary.   build_disp.py <out> [q=1]"""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from bakery import *
out, q = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1
t0 = time.time()
sz = lambda n: max(256, int(n * min(1, q)) // 64 * 64)
reset()
G, slots = dispensary()
objs = {g: join(o, g) for g, o in G.items()}
P = Pack(out)
for g, size, sp in (("room", 1024, 36), ("cabinet", 2048, 40), ("bench", 1024, 48)):
    o = objs[g]
    light_map(o)
    a = light(o, sz(size), int(sp * min(q, 1) + 4), margin=4)
    P.add(o, g, kind="static", top=save_light(a, f"{out}/{g}.webp"))
    print(f"[{time.time() - t0:5.0f}s] lit", g, flush=True)
eye = (0, -.62, 1.25)
a = panorama(eye, 512, int(96 * min(q, 1) + 16))
sh_, sh9 = prefilter(a)
P.save(slots=slots, env=dict(top=save_light(sh_, f"{out}/env.webp", 92, 14), at=list(eye), box=[[-2.4, -1.9, 0], [2.4, 1.55, 2.7]], sh=sh9.tolist()), pan=[0, -.575, .92 + .0705], tray=[1.02, -.76, .943], bench=.92)
print(f"[{time.time() - t0:5.0f}s] packed")
