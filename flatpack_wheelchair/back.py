"""Back posts, post flanges and crossbar, and their holes in the side plate."""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box
from .core import Part, Joint, round_out, v3

COL = dict(sp="#8796ab", seat="#c9a227", x="#5f8a6a", caster="#3f6d9a", fp="#7b68a6", back="#cfd5dc", flange="#9aa6b4", tube="#b07a3c")


def add_back(parts, J, p, g, folded=False):
    t = p["t"]; hw = g["hw"]; seat = g["seat"]
    b = math.radians(p["recline_default"])
    UP, VP = v3(0, math.cos(b), math.sin(b)), v3(0, -math.sin(b), math.cos(b))
    PW = Part("PW", "Back post", (hw + t + t / 2, g["y_piv"], g["z_piv"]), UP, VP, t, COL["back"], mirror=True,
              desc="Back post. Pivot + 3 recline holes (87/93/99 deg seat-to-back) and 3 height positions.")
    u_rear = -p["post_w"] / 2
    v_bot, v_top = -30.0, p["back_h"] + 30
    PW.boundary = round_out(Polygon([(u_rear, v_bot), (u_rear + p["post_w"], v_bot), (u_rear + p["post_w"], v_top - 60), (u_rear + 32, v_top), (u_rear, v_top)]), 4)
    PW.members.append(PW.boundary.buffer(5))
    PF = Part("PF", "Back post flange", (0, 0, 0), (1, 0, 0), VP, t, COL["flange"], mirror=True,
              desc="Makes the post an L-section." + (" Bent from the same blank." if folded else " Welded to the post."))
    PF.O = v3(hw + 2 * t, *PW.W(u_rear - t / 2, 0)[1:]); PF.N = np.cross(PF.U, PF.V)
    pf_v0 = p["ear_h"] + 48.0; pf_v1 = v_top - 6
    PF.boundary = box(-p["post_flange"], pf_v0, 0.0 if folded else 8.0, pf_v1)
    PF.members.append(PF.boundary.buffer(5))
    BB = Part("BB", "Back crossbar", (0, 0, 0), (1, 0, 0), VP, t, COL["flange"], center=True, desc="Ties the posts; carries the backrest strap or board.")
    BB.O = v3(0, *PF.W(0, 0, t)[1:]); BB.N = np.cross(BB.U, BB.V)
    BB.boundary = box(-(hw + 2 * t), pf_v1 - 46, hw + 2 * t, pf_v1); BB.members.append(BB.boundary.buffer(5))
    for sx in (1, -1):
        for dv in (12, 34):
            BB.holes.append((sx * (hw + 2 * t - 13), pf_v1 - dv, p["bolt_hole"], f"bb{dv}{'L' if sx < 0 else ''}"))
    for i in range(-2, 3):
        BB.holes.append((i * 70.0, pf_v1 - 23, 26.0, f"lh{i}"))
    PF.bolts += [(-13.0, pf_v1 - 12, p["bolt_hole"], "bb12"), (-13.0, pf_v1 - 34, p["bolt_hole"], "bb34")]
    J.append(Joint(PW, PF, PW.W(u_rear, pf_v0 + 2), PW.W(u_rear, pf_v1 - 2), prot=0.0, kind="fold" if folded else "tab"))
    # pivot + recline holes on ear, 3 height positions on post
    return PW, PF, BB, u_rear


def back_holes(SP, PW, p, g):
    rads = (p["ear_h"] - 15.0, p["ear_h"])
    SP.bolts.append((g["y_piv"], g["z_piv"], p["bolt_hole"], "pivot"))
    for i, ang in enumerate(p["recline"]):
        r = rads[i % 2]; bb = math.radians(ang)
        SP.bolts.append((g["y_piv"] - r * math.sin(bb), g["z_piv"] + r * math.cos(bb), p["bolt_hole"], f"rec{ang:.0f}"))
    for k, dv in enumerate((0.0, -25.0, -50.0)):  # height positions: post shifts up by 25/50
        PW.bolts.append((0.0, dv, p["bolt_hole"], f"piv_h{k}"))
        for r in sorted(set(rads)):
            PW.bolts.append((0.0, dv + r, p["bolt_hole"], f"rec_r{r:.0f}_h{k}"))


def fea_spec(p, g, seat_parts, seat_region):
    y_ax, dz = p["axle_use"]
    return dict(axle_tag=f"axle{y_ax:.0f}_{dz:+.0f}", axle_y=y_ax, axle_z=g["AH"] + dz, hub=p["hub"] + p["t"],
                seat_parts=seat_parts, seat_region=seat_region)


