"""Geometry checks run on every generated design.

These are fast, analytical or sampling checks. They do not replace the shell finite-element model
described in docs/ENGINEERING.md, and they do not replace physical testing.
"""
import math
import numpy as np
import shapely
from shapely.geometry import Point
from shapely.prepared import prep

STEEL_DENSITY = 7.85e-6     # kg/mm^3
TYRE_W = 32.0               # rear tyre width used for clearance, mm
PUSHRIM_OFFSET = 28.0       # wheel plane to pushrim plane, mm (typical; check the wheel)


def swing_radius(c, z):
    """Horizontal reach of a swivelling fork caster at height z above the floor (wheel + fork legs)."""
    rw = c["d"] / 2
    if z <= c["d"]:
        reach = c["trail"] + math.sqrt(max(rw ** 2 - (z - rw) ** 2, 0.0))
    elif z <= c["crown"]:
        reach = c["trail"] + 6.0
    else:
        return 0.0
    return math.hypot(reach, 14.0)


def tyre_clearance(p, g, c, y_stem):
    """Fore-aft gap between the caster swing and the rear tyre for each axle hole column. {y_ax: (gap_mm, z)}"""
    R = p["wheel_d"] / 2; xw = g["x_sp"] + p["hub"] + p["t"]
    dx = max(0.0, abs(g["x_c"] - xw) - TYRE_W / 2)
    out = {}
    for y_ax in p["axle_ys"]:
        worst = None
        for z in np.linspace(1.0, c["crown"], 80):
            r = swing_radius(c, z)
            if r <= dx: continue
            gap = (y_stem - math.sqrt(r ** 2 - dx ** 2)) - (y_ax + math.sqrt(max(R ** 2 - (R - z) ** 2, 0.0)))
            if worst is None or gap < worst[0]: worst = (gap, z)
        out[y_ax] = worst
    return out


def front_clearance(p, g, c, y_stem):
    """Offroad: gap between the caster swing (behind the stem) and the footplate / paddle. mm."""
    hw, xsp = g["hw"], g["x_sp"]
    out = []
    for name, x_edge, y_edge, z0, z1 in (("footplate", hw, p["fp_y1"], min(p["fp_rows"]) - 30, max(p["fp_rows"])),
                                         ("paddle", xsp, p["paddle"][1], 54, 187)):
        dx = abs(g["x_c"] - x_edge)
        best = None
        for z in np.linspace(max(z0, 1), min(z1, c["crown"]), 40):
            r = swing_radius(c, z)
            if r <= dx: continue
            gap = (y_stem - math.sqrt(r ** 2 - dx ** 2)) - y_edge
            best = gap if best is None else min(best, gap)
        out.append((name, best))
    return out


def stability(p, g, c, y_stem):
    """Static rigid-body stability on level ground. CG assumptions scale with seat depth and height."""
    H = p["SRH"] + 120.0
    cg = {"sitting": 0.43 * p["SD"], "leaning forward": 0.43 * p["SD"] + 120, "reaching forward": 0.43 * p["SD"] + 200}
    xr = g["x_sp"] + p["hub"] + p["t"]
    y_ax = p["axle_use"][0]
    ycc = y_stem - c["trail"]
    side = {}
    for nm, y in cg.items():
        ax, ay, bx, by = xr, y_ax, g["x_c"], ycc
        dx, dy = bx - ax, by - ay
        m = abs((0 - ax) * dy - (y - ay) * dx) / math.hypot(dx, dy)
        side[nm] = round(math.degrees(math.atan2(m, H)), 1)
    rear = {f"axle {ya:.0f}": round(math.degrees(math.atan2(cg["sitting"] - ya, H)), 1) for ya in p["axle_ys"]}
    return dict(assumptions=dict(cg_height_mm=H, cg_fore_aft_mm=cg),
                side_tip_deg=side, rear_tip_sitting_deg=rear,
                forward_margin_reaching_deg=round(math.degrees(math.atan2(ycc - cg["reaching forward"], H)), 1),
                caster_load_share_sitting_pct=round(100 * (cg["sitting"] - y_ax) / (ycc - y_ax)),
                wheelbase_mm=round(ycc - y_ax))


def part_sanity(A):
    """Every outline is a single valid polygon and every slot sits inside its part's body."""
    p = A["p"]; issues = []
    for P in A["parts"] + A["alt_arm"] + A["options"]:
        o = P.outline(p)
        if not o.is_valid or o.area < 100: issues.append(f"{P.key}: invalid outline")
        body = prep(P.body(p).buffer(-0.5))
        for s in P.slots:
            if not body.contains(s):
                issues.append(f"{P.key}: a slot breaks out of the part edge at {tuple(round(v) for v in s.centroid.coords[0])}")
    return issues


def interference(A, grid=4.0, inset=0.6):
    """Sampling clash check: points inside each part's solid (3 layers through its thickness) must not lie
    inside any other part's solid. Tabs pass through slots, so a correct design has zero hits."""
    p = A["parts"][0] and A["p"]
    solids = []
    for P in A["parts"]:
        o = P.outline(p)
        for side, M in P.instances():
            solids.append((P.key + side, P, o, M))
    pts = []
    for key, P, o, M in solids:
        minx, miny, maxx, maxy = o.bounds
        us, vs = np.meshgrid(np.arange(minx + grid / 2, maxx, grid), np.arange(miny + grid / 2, maxy, grid))
        us, vs = us.ravel(), vs.ravel()
        inside = shapely.contains_xy(o.buffer(-inset), us, vs)
        us, vs = us[inside], vs[inside]
        for w in (-P.t / 2 + inset, 0.0, P.t / 2 - inset):
            loc = np.stack([us, vs, np.full_like(us, w), np.ones_like(us)])
            pts.append((key, (M @ loc)[:3].T))
    hits = {}
    for key_b, Pb, ob, Mb in solids:
        Minv = np.linalg.inv(Mb); obi = ob.buffer(-inset); bmin = obi.bounds
        for key_a, X in pts:
            if key_a == key_b or len(X) == 0: continue
            L = (Minv @ np.c_[X, np.ones(len(X))].T)[:3].T
            m = (np.abs(L[:, 2]) < Pb.t / 2 - inset) & (L[:, 0] > bmin[0]) & (L[:, 0] < bmin[2]) & (L[:, 1] > bmin[1]) & (L[:, 1] < bmin[3])
            if not m.any(): continue
            n = int(shapely.contains_xy(obi, L[m, 0], L[m, 1]).sum())
            if n: hits[tuple(sorted((key_a, key_b)))] = hits.get(tuple(sorted((key_a, key_b))), 0) + n
    return hits


def mass(A, parts=None):
    p = A["p"]
    return sum(P.outline(p).area * P.t * STEEL_DENSITY * len(P.instances()) for P in (parts if parts is not None else A["parts"]))


def run_all(A, clash=True):
    p, g = A["p"], A["g"]
    tab = p["casters"]; kind = p["arm"]; c = tab[p["caster_in"]]
    y_stem = p["y_every"] if kind == "everyday" else p["y_off"]
    errs, warns, info = [], [], {}
    # arm in slots
    zb = c["crown"] + p["arm_dz"]
    lo, hi = zb + 50, zb + 80
    info["arm_bolt_heights_mm"] = [lo, hi]
    if lo < p["slot_z"][0] or hi > p["slot_z"][1]:
        errs.append(dict(rule="arm_in_slots", msg=f"arm bolts at {lo:.0f}/{hi:.0f} mm fall outside the slots {p['slot_z'][0]:.0f}–{p['slot_z'][1]:.0f} mm"))
    # tyre: per axle hole column
    if kind == "everyday":
        tc = tyre_clearance(p, g, c, y_stem)
        info["caster_tyre_clearance_mm"] = {f"{k:.0f}": (None if v is None else round(v[0], 1)) for k, v in tc.items()}
        bad = [k for k, v in tc.items() if v is not None and v[0] < 8]
        info["usable_axle_fore_aft_mm"] = [k for k in p["axle_ys"] if k not in bad]
        if p["axle_use"][0] in bad or len(bad) == len(p["axle_ys"]):
            errs.append(dict(rule="tyre_clearance", msg=f"caster swing hits the rear tyre with the axle at {p['axle_use'][0]:.0f} mm"))
        elif bad:
            warns.append(dict(rule="tyre_clearance", msg=f"axle holes {', '.join(f'{b:.0f}' for b in bad)} mm put the tyre in the caster's swing: do not use them with this caster"))
        # footplate tab zone
        hw = g["hw"]; sw = tab[6]["swivel_r"] + 6.0
        y_full = g["fp_tab_y0"]
        info["footplate_tab_length_mm"] = round(p["fp_y1"] - y_full, 1)
        if p["fp_y1"] - y_full < 40:
            errs.append(dict(rule="footplate_tabs", msg=f"only {p['fp_y1'] - y_full:.0f} mm of footplate tab zone left"))
        if c["swivel_r"] > tab[6]["swivel_r"] + 0.5:
            errs.append(dict(rule="caster_kit_size", msg="caster swings wider than the footplate cut-outs (sized for a 6 in caster)"))
    else:
        if zb - 2 < max(p["fp_rows"]) + 15:
            errs.append(dict(rule="offroad_height", msg=f"offroad frame sits too low ({zb:.0f} mm): it would hit the footplate pins; use a taller caster or shift the arm up"))
        for name, gap in front_clearance(p, g, c, y_stem):
            info[f"caster_{name}_clearance_mm"] = None if gap is None else round(gap, 1)
            if gap is not None and gap < 5:
                errs.append(dict(rule="footplate_clearance", msg=f"offroad caster swing reaches the {name} ({gap:.0f} mm)"))
    st = stability(p, g, c, y_stem); info["stability"] = st
    if st["forward_margin_reaching_deg"] <= 0:
        errs.append(dict(rule="forward_stability", msg="centre of mass passes the caster contact when reaching forward"))
    elif st["forward_margin_reaching_deg"] < 3:
        warns.append(dict(rule="forward_stability", msg=f"forward margin only {st['forward_margin_reaching_deg']}° when reaching"))
    # dimensions
    xw = g["x_sp"] + p["hub"] + p["t"]
    info["overall_width_mm"] = round(2 * max(xw + PUSHRIM_OFFSET + 12, g["x_c"] + p["barrel_od"] / 2 + 22))
    info["seat_to_footplate_mm"] = round(p["SFH"] - p["fp_rows"][p["fp_row_use"]])
    info["footplate_ground_clearance_mm"] = round(p["fp_rows"][p["fp_row_use"]] - p["t"] - (p["fp_rib"] or 0))
    info["frame_mass_kg"] = round(mass(A), 2)
    info["options_mass_kg"] = {P.key: round(mass(A, [P]), 2) for P in A["options"]}
    info["alt_kit_mass_kg"] = round(mass(A, A["alt_arm"]), 2)
    # geometry
    for s in part_sanity(A): errs.append(dict(rule="geometry", msg=s))
    if clash:
        hits = interference(A)
        info["clashes"] = {f"{a}/{b}": n for (a, b), n in hits.items()}
        for (a, b), n in hits.items():
            errs.append(dict(rule="interference", msg=f"parts {a} and {b} overlap ({n} sample points)"))
    return errs, warns, info
