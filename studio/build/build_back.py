"""The wall behind the visitor in the rooms that were lit without one.   build_back.py <consult|dispensary> <out> [q=1]
Each is a small scene of its own, shown with its room when the eye stands inside."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from bakery import *
room, out, q = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1
reset()
if room == "consult":
    consult(dict(wrist=(-.12, -.44, .806), belly=-.16, seat=.45))
    w = behind(-2.0, 1.9, -2.2, 2.7, .95)
else:
    dispensary()
    w = behind(-2.4, 2.4, -1.9, 2.7, -1.35)
o = join(w, "behind")
light_map(o)
P = Pack(out)
P.add(o, "behind", kind="wall", top=save_light(light(o, max(256, int(1024 * min(1, q)) // 64 * 64), int(28 * min(q, 1) + 4), margin=4), f"{out}/behind.webp"))
P.save()
print("packed")
