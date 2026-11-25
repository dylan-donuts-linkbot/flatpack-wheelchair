"""Core geometry kernel for flat-pack plate parts.

Every part is a flat 2D profile in its own (u, v) plane, placed in 3D by an origin O and unit
vectors U, V (normal N = U x V). Parts lock together with tab-and-slot joints.

World coordinates (mm): x = lateral (+ right), y = fore-aft (+ forward, 0 = backrest plane),
z = up (0 = ground). Parts marked `mirror` are built on the right side and have an identical
flipped twin on the left (flat plate has no face side, so both are cut from one profile).
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint, box
from shapely.ops import unary_union
from shapely import affinity

# ----------------------------------------------------------------------------- helpers
def v3(*a): return np.array(a, dtype=float)
def unit(a): a = np.asarray(a, float); return a / np.linalg.norm(a)

def strip(p0, p1, w, caps=True):
    """Member strip of width w between 2D points, with round joints."""
    g = LineString([p0, p1]).buffer(w / 2.0, cap_style=2, join_style=2)
    if caps:
        g = unary_union([g, Point(p0).buffer(w / 2.0, 24), Point(p1).buffer(w / 2.0, 24)])
    return g

def poly_strip(pts, w):
    return unary_union([strip(pts[i], pts[i + 1], w) for i in range(len(pts) - 1)])

def fillet_in(g, r):  # closing: fills concave corners with radius r
    return g.buffer(r, quad_segs=8, join_style=1).buffer(-r, quad_segs=8, join_style=1)

def round_out(g, r):  # opening: rounds convex corners with radius r
    return g.buffer(-r, quad_segs=6, join_style=1).buffer(r, quad_segs=6, join_style=1)

def largest(g):
    if g.geom_type == "Polygon": return g
    return max(g.geoms, key=lambda q: q.area)

# ----------------------------------------------------------------------------- part
class Part:
    def __init__(self, key, name, O, U, V, t, color, mirror=False, center=False, desc=""):
        self.key, self.name, self.t, self.color, self.desc = key, name, t, color, desc
        self.O, self.U, self.V = v3(*O), unit(U), unit(V)
        self.N = np.cross(self.U, self.V)
        self.mirror = mirror          # True -> also a flipped copy on the left side
        self.center = center          # symmetric about x=0 (u axis == world x)
        self.boundary = None          # 2D outer envelope
        self.members = []             # 2D material strips / pads
        self.tabs, self.slots, self.holes = [], [], []
        self.ext = []                 # FEA: stem extension to host mid-plane
        self.bolts = []               # (u, v, dia, tag)
        self.keepout = []             # 2D zones where no tabs/slots may go
        self.fea_holes = []           # (u,v,dia,tag) holes the FE model needs as curves
        self.cutouts = []             # 2D lightening / relief cut-outs subtracted from the outline

    # coordinate transforms
    def L(self, P):
        d = np.asarray(P, float) - self.O
        return (float(d @ self.U), float(d @ self.V))
    def W(self, u, v, w=0.0):
        return self.O + u * self.U + v * self.V + w * self.N
    def Lpoly(self, pts3):
        return Polygon([self.L(p) for p in pts3])

    def body(self, p):
        mem = unary_union(self.members)
        mem = fillet_in(mem, p["r_in"])
        b = self.boundary.intersection(mem)
        b = round_out(b, p["r_out"])
        b = largest(b.buffer(0))
        keep = [r for r in b.interiors if Polygon(r).area > p.get("min_hole_area", 900.0)]
        return Polygon(b.exterior.coords, [r.coords for r in keep])

    def outline(self, p):
        g = self.body(p)
        if self.tabs: g = unary_union([g] + self.tabs)
        cuts = list(self.slots) + list(self.cutouts) + [Point(u, v).buffer(d / 2, 32) for (u, v, d, tag) in self.holes_all()]
        if cuts: g = g.difference(unary_union(cuts))
        return largest(g.buffer(0))

    def holes_all(self):
        return list(self.holes) + list(self.bolts)

    def fea_surface(self, p):
        """Mid-surface for FE: body (no slots/tabs) + extensions to host mid-planes."""
        g = self.body(p)
        if self.ext: g = unary_union([g] + self.ext)
        cuts = [Point(u, v).buffer(d / 2, 12) for (u, v, d, tag) in self.holes_all()]
        if cuts: g = g.difference(unary_union(cuts))
        return largest(g.buffer(0))

    def instances(self):
        """4x4 transforms placing local (u,v,w) into world. Right side + mirrored left."""
        M = np.eye(4); M[:3, 0] = self.U; M[:3, 1] = self.V; M[:3, 2] = self.N; M[:3, 3] = self.O
        out = [("R" if self.mirror else "", M)]
        if self.mirror:
            S = np.diag([-1.0, 1, 1, 1])
            out = [("R", M), ("L", S @ M)]
        return out


# ----------------------------------------------------------------------------- joints
class Joint:
    def __init__(self, stem, host, p0, p1, prot=None, n=None, keep_ends=12.0, kind="tab"):
        self.stem, self.host, self.p0, self.p1 = stem, host, np.asarray(p0, float), np.asarray(p1, float)
        self.prot, self.n, self.keep_ends, self.kind = prot, n, keep_ends, kind
        self.tab_centers = []


def make_joint_geometry(J, joints, p):
    stem, host = J.stem, J.host
    e = J.p1 - J.p0; Lj = float(np.linalg.norm(e)); e = e / Lj
    s = np.sign((host.O - J.p0) @ host.N) or 1.0
    dh = s * host.N                                  # into host
    d = dh - (dh @ stem.N) * stem.N; d = d - (d @ e) * e; d = unit(d)
    cosang = float(d @ dh)
    depth = host.t / cosang
    prot = p["tab_prot"] if J.prot is None else J.prot
    tl = p["tab_len"]
    # FEA extension of the stem edge to the host mid-plane
    stem.ext.append(stem.Lpoly([J.p0 - e * 0.01, J.p1 + e * 0.01, J.p1 + d * depth / 2, J.p0 + d * depth / 2]).buffer(0.05))
    # material strip in host along the joint (so slots always land in metal)
    a2, b2 = host.L(J.p0 + d * depth / 2), host.L(J.p1 + d * depth / 2)
    host.members.append(strip(a2, b2, stem.t + 2 * 12.0, caps=True))
    # tab positions
    inset = tl / 2 + J.keep_ends
    usable = Lj - 2 * inset
    if J.n is not None: n = J.n
    elif usable < tl * 0.5: n = 1
    else: n = max(2, int(round(usable / p["tab_pitch"])) + 1)
    if n == 1: ts = [Lj / 2]
    else: ts = list(np.linspace(inset, Lj - inset, n))
    # avoid other joints in same host / keepouts
    others = [K for K in joints if K is not J and K.host is host]
    def clash(tpos):
        c = J.p0 + e * tpos + d * depth / 2
        c2 = Point(host.L(c))
        for K in others:
            ek = unit(K.p1 - K.p0); sk = np.sign((host.O - K.p0) @ host.N) or 1.0
            dk = sk * host.N
            dk2 = dk - (dk @ K.stem.N) * K.stem.N; dk2 = dk2 - (dk2 @ ek) * ek; dk2 = unit(dk2)
            depk = host.t / float(dk2 @ dk)
            seg = LineString([host.L(K.p0 + dk2 * depk / 2), host.L(K.p1 + dk2 * depk / 2)])
            if seg.distance(c2) < tl / 2 + 8 + K.stem.t: return True
        for z in host.keepout:
            if z.distance(c2) < tl / 2 + 4: return True
        for z in stem.keepout:
            if z.distance(Point(stem.L(J.p0 + e * tpos))) < tl / 2 + 4: return True
        return False
    final = []
    for t0 in ts:
        if not clash(t0): final.append(t0); continue
        ok = None
        for dt in np.arange(4, 80, 4):
            for sg in (1, -1):
                tt = t0 + sg * dt
                if inset * 0.6 <= tt <= Lj - inset * 0.6 and not clash(tt): ok = tt; break
            if ok is not None: break
        if ok is not None: final.append(ok)
    J.tab_centers = final
    for tpos in final:
        c = J.p0 + e * tpos
        a, b = c - e * tl / 2, c + e * tl / 2
        stem.tabs.append(stem.Lpoly([a, b, b + d * (depth + prot), a + d * (depth + prot)]))
        pts = []
        for q in (a, b):
            for sn in (-1, 1):
                for dd in (0.0, depth):
                    pts.append(host.L(q + stem.N * sn * stem.t / 2 + d * dd))
        slot = MultiPoint(pts).convex_hull.buffer(p["slot_clear"] / 2, join_style=2)
        host.slots.append(slot)
    return final


def mirror_center_features(part):
    """Center parts are built from right-side joints only; mirror those features to x<0."""
    def m(g): return affinity.scale(g, xfact=-1, yfact=1, origin=(0, 0))
    part.tabs = part.tabs + [m(g) for g in part.tabs]
    part.slots = part.slots + [m(g) for g in part.slots]
    part.members = part.members + [m(g) for g in part.members]
    part.ext = part.ext + [m(g) for g in part.ext]
    part.holes = part.holes + [(-u, v, d, tag + "_L") for (u, v, d, tag) in part.holes if u != 0]
    part.bolts = part.bolts + [(-u, v, d, tag + "_L") for (u, v, d, tag) in part.bolts if u != 0]


def x_brace(cell, w):
    """Diagonals across a roughly-rectangular cell (min rotated rectangle)."""
    r = cell.minimum_rotated_rectangle
    c = list(r.exterior.coords)[:4]
    return [strip(c[0], c[2], w), strip(c[1], c[3], w)]


def auto_lighten(part, perim_w, diag_w, min_cell=150.0, x_min=200.0):
    """Perimeter band + X diagonals in big cells. Members from joints already present."""
    B = part.boundary
    part.members.append(B.difference(B.buffer(-perim_w, join_style=2)))
    base = unary_union(part.members)
    cells = B.buffer(-1).difference(base)
    geoms = [cells] if cells.geom_type == "Polygon" else list(cells.geoms)
    for c in geoms:
        if c.area < 400: continue
        r = c.minimum_rotated_rectangle
        xs = [q for q in r.exterior.coords][:4]
        l1 = math.dist(xs[0], xs[1]); l2 = math.dist(xs[1], xs[2])
        if min(l1, l2) > min_cell and max(l1, l2) > x_min:
            part.members += x_brace(c, diag_w)


