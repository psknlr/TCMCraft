"""Poses by aim: each limb is pointed where it has to go, with the twist shared along the forearm as it is in life."""
from person import *


def between(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    c = np.cross(a, b)
    s, d = np.linalg.norm(c), a @ b
    if s < 1e-8:
        return np.eye(3) if d > 0 else rot([1, 0, 0] if abs(a[0]) < .9 else [0, 1, 0], 180)
    return rot(c / s, np.degrees(np.arctan2(s, d)))


class Pose:
    def __init__(self, v):
        self.v, self.r, self.jo = v, rig(), joints(v)
        self.R = {}          # local rotations, in the resting frame's axes

    def world(self, n):
        R = np.eye(3)
        p = n
        chain = []
        while p:
            chain.append(p)
            p = self.r["parent"][self.r["order"].index(p)]
        for q in reversed(chain):
            R = R @ self.R.get(q, np.eye(3))
        return R

    def turn(self, n, axis, deg):
        self.R[n] = rot(axis, deg) @ self.R.get(n, np.eye(3))
        return self

    def aim(self, n, to, tip, twist=0.0):
        """Point the line from bone n's head to joint `tip` along `to` (resting axes, after its parents have moved)."""
        i = self.r["order"].index(n)
        p = self.r["parent"][i]
        par = self.world(p) if p else np.eye(3)
        d = self.jo[tip][0] - self.jo[n][0]
        want = np.asarray(to, float)
        want = want / np.linalg.norm(want)
        A = between(par @ d, want)
        self.R[n] = par.T @ rot(want, twist) @ A @ par
        return self

    def twist(self, n, tip, deg):
        d = self.jo[tip][0] - self.jo[n][0]
        self.R[n] = self.R.get(n, np.eye(3)) @ rot(d, deg)
        return self

    def curl(self, side, deg, thumb=8, spread=0):
        """Bend the fingers about each joint's own hinge (across the palm)."""
        s = side
        k = self.jo[f"finger2-1.{s}"][0], self.jo[f"finger5-1.{s}"][0], self.jo[f"wrist.{s}"][0]
        across = k[1] - k[0]
        n = np.cross(k[0] - k[2], across)
        for fi, amount in zip((2, 3, 4, 5), np.broadcast_to(deg, 4)):
            for seg, w in ((1, .8), (2, 1.1), (3, .7)):
                b = f"finger{fi}-{seg}.{s}"
                d = self.jo[b][1] - self.jo[b][0]
                hinge = np.cross(d, n)
                self.R[b] = rot(hinge, (amount * w) * (1 if s == "L" else 1)) @ self.R.get(b, np.eye(3))
        d = self.jo[f"finger1-2.{s}"][1] - self.jo[f"finger1-2.{s}"][0]
        for seg in (2, 3):
            self.R[f"finger1-{seg}.{s}"] = rot(np.cross(d, n), thumb)
        return self

    def mats(self, root=None):
        M = {}
        for n, p in zip(self.r["order"], self.r["parent"]):
            L = np.eye(4)
            R = self.R.get(n, np.eye(3))
            h = self.jo[n][0]
            L[:3, :3], L[:3, 3] = R, h - R @ h
            M[n] = (M[p] if p else np.eye(4) if root is None else root) @ L
        return np.stack([M[n] for n in self.r["order"]])

    def apply(self, root=None, pts=None, W=None):
        return dqs(self.v if pts is None else pts, self.r["W"] if W is None else W, self.mats(root))


def reach(p, s, T, hint, over=None):
    """Bend the arm so that the wrist comes to T (posed dm), the elbow towards `hint`."""
    up, lo, wr = f"upperarm01.{s}", f"lowerarm01.{s}", f"wrist.{s}"
    M = p.mats()
    o = p.r["order"]
    par = p.r["parent"][o.index(up)]
    A = (M[o.index(par)] @ np.append(p.jo[up][0], 1))[:3]
    a, b = np.linalg.norm(p.jo[lo][0] - p.jo[up][0]), np.linalg.norm(p.jo[wr][0] - p.jo[lo][0])
    d = T - A
    L = min(np.linalg.norm(d), (a + b) * .995)
    d = d / np.linalg.norm(d)
    c = (a * a + L * L - b * b) / (2 * a * L)
    h = np.asarray(hint, float)
    h = h - d * (h @ d)
    h /= np.linalg.norm(h)
    E = A + d * a * c + h * a * np.sqrt(max(0, 1 - c * c))
    p.aim(up, E - A, lo)
    p.aim(lo, A + d * L - E, wr)
    return p


def seated(v, wrist_right=True):
    """Upright on a chair, forearms forward: the right one palm up for the pulse, the left hand on the thigh."""
    p = Pose(v)
    p.turn("spine05", [1, 0, 0], 6).turn("spine03", [1, 0, 0], 4).turn("spine01", [1, 0, 0], -4)
    p.turn("neck02", [1, 0, 0], -4).turn("head", [1, 0, 0], 2)
    for s, k in (("L", 1), ("R", -1)):
        p.aim(f"upperleg01.{s}", [0.22 * k, -0.06, 1], f"lowerleg01.{s}")
        p.aim(f"lowerleg01.{s}", [0.03 * k, -1, -0.05], f"foot.{s}")
        p.aim(f"foot.{s}", [0.12 * k, -0.42, 1], f"toe2-1.{s}")
        p.turn(f"clavicle.{s}", [0, 0, 1], -4 * k)
    p.aim("upperarm01.L", [0.20, -1, 0.10], "lowerarm01.L")
    p.aim("lowerarm01.L", [-0.10, -0.42, 1], "wrist.L", 35)
    p.aim("wrist.L", [-0.12, -0.30, 1], "finger3-1.L", 0)
    p.curl("L", 14)
    p.aim("upperarm01.R", [-0.16, -0.86, 0.56], "lowerarm01.R")
    p.aim("lowerarm01.R", [0.10, -0.02, 1], "wrist.R", -60)
    p.twist("lowerarm02.R", "wrist.R", -55)
    p.aim("wrist.R", [0.06, -0.02, 1], "finger3-1.R")
    p.curl("R", 16)
    return p


def palm_up(p, s, amount):
    """Turn the forearm over: a little at the elbow, most of it at the wrist end."""
    p.twist(f"lowerarm01.{s}", f"wrist.{s}", amount * .35)
    p.twist(f"lowerarm02.{s}", f"wrist.{s}", amount * .65)
    return p


def prone(v):
    """Face down on a treatment couch, arms by the sides, palms up, feet pointed."""
    p = Pose(v)
    p.turn("root", [1, 0, 0], 90)
    p.turn("spine04", [1, 0, 0], 3).turn("spine02", [1, 0, 0], -5).turn("neck01", [1, 0, 0], 8).turn("neck03", [1, 0, 0], 6)
    for s, k in (("L", 1), ("R", -1)):
        p.aim(f"upperleg01.{s}", [0.06 * k, 0.0, -1], f"lowerleg01.{s}")
        p.aim(f"lowerleg01.{s}", [0.03 * k, 0.03, -1], f"foot.{s}")
        p.aim(f"foot.{s}", [-0.05 * k, -0.42, -1], f"toe2-1.{s}")
        p.turn(f"clavicle.{s}", [0, 0, 1], -5 * k)
        p.aim(f"upperarm01.{s}", [0.17 * k, -0.10, -1], f"lowerarm01.{s}", -30 * k)
        p.aim(f"lowerarm01.{s}", [-0.02 * k, -0.04, -1], f"wrist.{s}", -40 * k)
        p.aim(f"wrist.{s}", [0.02 * k, 0.0, -1], f"finger3-1.{s}", -10 * k)
        p.curl(s, 20)
    return p
