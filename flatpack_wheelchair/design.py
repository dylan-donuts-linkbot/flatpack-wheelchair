"""Rev D: Flat Weld frame with bolt-on caster arms.

Kept from rev C: side plates with knee hoop, seat ledges (sling or pan), rear torsion box, front cross plate,
threaded-rod axle, back posts with sling/pan mounts.
New:
- Casters: standard wheelchair fork casters in a short steel barrel. The barrel is held by a triangular arm
  (two horizontal plates + a vertical base plate) that bolts to the outside of the two front uprights of the
  side plate through vertical slots. The slots set the arm height for the caster size (4 to 8 in).
  Everyday arm: caster beside the heel. Offroad frame: both arms joined by a bumper bar ahead of the toes
  (a lone long arm twisted the side plate in a caster side hit).
- Footrest: back to a knock-down footplate tabbed into a paddle at the bottom of each side plate,
  with its rear corners cut clear of the everyday caster swing.
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPoint
from shapely.ops import unary_union
from shapely import affinity
from .core import Part, Joint, make_joint_geometry, mirror_center_features, auto_lighten, strip, round_out, v3, unit
from .back import COL, add_back, back_holes, fea_spec


def add_axle_grid_R(P, p, g):
    for yy in p["axle_ys"]:
        for dz in p["axle_dz"]:
            P.holes.append((yy, g["AH"] + dz, p["axle_hole"], f"axle{yy:.0f}_{dz:+.0f}"))


def lighten_fx(FX, hw, z0, z1, curve, z_sh, band=18.0, col=45.0, diag=22.0):
    """Front cross plate: perimeter band, solid side columns under the ledges, solid bottom band, X diagonals."""
    B = FX.boundary
    FX.members.append(B.difference(B.buffer(-band, join_style=2)))
    for sx in (1, -1):
        FX.members.append(box(min(sx * hw, sx * (hw - col)), -1e4, max(sx * hw, sx * (hw - col)), 1e4).intersection(B))
    zb = B.bounds[1]
    FX.members.append(box(-hw, zb, hw, z0).intersection(B))
    ztop = min(z for _, z in curve) - band
    a, b = (-(hw - col), z0), (hw - col, ztop)
    FX.members += [strip(a, b, diag), strip((a[0], b[1]), (b[0], a[1]), diag)]

# standard wheelchair fork casters (approximate; check the actual fork): crown = floor to underside of barrel
CASTERS = {4: dict(d=102.0, crown=125.0, trail=35.0), 5: dict(d=127.0, crown=150.0, trail=40.0),
           6: dict(d=152.0, crown=175.0, trail=45.0), 8: dict(d=203.0, crown=228.0, trail=55.0)}
for c in CASTERS.values():
    c["swivel_r"] = math.hypot(c["trail"] + c["d"] / 2, 14.0)

BASE = dict(
    t=4.0, SW=420.0, SD=420.0, SFH=490.0, SRH=440.0, lip=8.0,
    wheel_d=610.0, axle_d=15.9, axle_hole=16.6, axle_ys=(10.0, 40.0, 70.0, 100.0), axle_dz=(-30.0, 0.0, 30.0), axle_use=(70.0, 0.0),
    hub=45.0, caster_crown=None, caster_trail=None, caster_d=None,
    arm="everyday", caster_in=6, caster_out_mm=66.0,      # caster stem line, outboard of the side-plate outer face
    y_every=None, y_off=None, off_base_end=None, off_bar=None, off_web_y=None,
    barrel_od=38.0, barrel_len=64.0,
    rear_up=None, front_up=None, y_slot_r=None, y_slot_f=None, slot_z=(165.0, 340.0), arm_dz=0.0,
    paddle=None, sp_bottom=160.0,
    fp_rows=(75.0, 100.0, 125.0, 150.0), fp_row_use=1, fp_y0=None, fp_y1=None, fp_rib=20.0,
    ledge_w=30.0, fx_y=None, rx_y=-42.0,
    hoop_r=45.0,
    back_h=360.0, recline=(4.0, 10.0, 16.0), recline_default=10.0, ear_h=85.0,
    post_w=50.0, post_flange=26.0, bolt_hole=8.5,
    slot_clear=0.3, tab_len=25.0, tab_pitch=95.0, tab_prot=1.0, r_in=10.0, r_out=4.0, min_hole_area=900.0,
    w=dict(host_lig=9.0),
)
# Fore-aft positions of everything ahead of the backrest that hangs off the seat front.
# Stored as offsets from the seat depth SD (values were tuned at SD = 420); `resolve` turns them into y.
REL_TO_SD = dict(
    rear_up=(-20.0, 28.0), front_up=(165.0, 205.0), y_slot_r=12.0, y_slot_f=185.0, paddle=(160.0, 230.0),
    fp_y0=60.0, fp_y1=216.0, fx_y=-5.0, y_every=50.0, y_off=380.0, off_base_end=280.0, off_bar=(332.0, 382.0), off_web_y=338.0,
)


def caster_table(p):
    """Caster sizes with any measured overrides applied (caster_crown / caster_trail / caster_d apply to caster_in)."""
    tab = {k: dict(v) for k, v in CASTERS.items()}
    c = tab[int(p["caster_in"])]
    for key, src in (("crown", "caster_crown"), ("trail", "caster_trail"), ("d", "caster_d")):
        if p.get(src) is not None: c[key] = float(p[src])
    for v in tab.values():
        v["swivel_r"] = math.hypot(v["trail"] + v["d"] / 2, 14.0)
    return tab


def resolve(over=None):
    """BASE + overrides, with SD-relative positions filled in (an explicit value always wins)."""
    p = dict(BASE); p.update(over or {})
    p["caster_in"] = int(p["caster_in"])
    p["casters"] = caster_table(p)
    SD = p["SD"]
    for k, v in REL_TO_SD.items():
        if p.get(k) is None:
            p[k] = tuple(SD + x for x in v) if isinstance(v, tuple) else SD + v
    return p


COLD = dict(COL, arm="#3f6d9a", arm2="#2f5680", pan="#c9a227")


def geom(p):
    t, SW, SD = p["t"], p["SW"], p["SD"]
    g = dict(hw=SW / 2, t=t)
    g["alpha"] = math.atan2(p["SFH"] - p["SRH"], SD)
    g["seat"] = lambda y: p["SRH"] + (p["SFH"] - p["SRH"]) * y / SD
    g["AH"] = p["wheel_d"] / 2
    g["x_sp"] = SW / 2 + t / 2
    g["x_face"] = g["x_sp"] + t / 2
    g["x_c"] = g["x_face"] + p["caster_out_mm"]
    g["z_ab"] = g["AH"] + min(p["axle_dz"]) - p["axle_hole"] / 2 - 24
    g["ear_top"] = g["seat"](-35) + p["ear_h"]
    g["y_piv"], g["z_piv"] = -28.0, g["seat"](-28) - 20
    g["y_rx"], g["y_fx"] = p["rx_y"], p["fx_y"]
    g["top"] = lambda y: g["seat"](min(y, SD)) + p["lip"]
    g["cast"] = p["casters"][p["caster_in"]]
    g["z_b"] = g["cast"]["crown"]                    # barrel bottom = fork crown height
    g["y_stem"] = p["y_off"] if p["arm"] == "offroad" else p["y_every"]
    g["hoop_y"] = p["front_up"][1]
    return g


def make_arm(p, g, kind, z_b):
    """Bolt-on caster arm (right side; mirrored for the left). Returns parts, joints, bolt points (world, right side)."""
    t = p["t"]; xf = g["x_face"]; xa = xf + t / 2; xin = xa + t / 2           # base plate mid-plane and outer face
    x_c = g["x_c"]; ys = p["y_every"] if kind == "everyday" else p["y_off"]
    r_b = p["barrel_od"] / 2 + 0.25; L_b = p["barrel_len"]
    pre = "A" if kind == "everyday" else "O"
    y0 = p["rear_up"][0]; y_end = p["front_up"][1] if kind == "everyday" else p["off_base_end"]
    zt_top = z_b + L_b; z_top_plate = zt_top - t / 2; z_bot_plate = z_b + t / 2
    bolts = [(p["y_slot_r"], z_b + 50), (p["y_slot_r"], z_b + 80), (p["y_slot_f"], z_b + 50), (p["y_slot_f"], z_b + 80)]
    AB = Part(pre + "B", "Everyday arm, base" if kind == "everyday" else "Offroad frame, base", (xa, 0, 0), (0, 1, 0), (0, 0, 1), t, COLD["arm"], mirror=True,
              desc="Bolts to the outside of the side plate with four M8 bolts through the two slots. Slide it up or down to suit the caster.")
    notch = box(p["paddle"][0] - 5, z_b - 10, 2000, z_b + 38)
    AB.boundary = box(y0, z_b - 2, y_end, z_b + 92)
    if z_b - 2 < max(p["fp_rows"]) + 15:        # clear the footplate pins
        AB.boundary = AB.boundary.difference(notch)
    AB.boundary = round_out(AB.boundary, 4)
    AB.members.append(AB.boundary.buffer(1))
    for yy in np.arange(p["front_up"][0] + 45.0, y_end - 30, 45.0):
        AB.cutouts.append(Point(yy, z_b + 76).buffer(10, 20))
    for (yy, zz) in bolts:
        AB.bolts.append((yy, zz, p["bolt_hole"], f"armbolt{yy:.0f}_{zz - z_b:.0f}"))
        AB.keepout.append(Point(yy, zz).buffer(16))
    plates = []; centre = []
    boss = list(Point(x_c, ys).buffer(r_b + 22, 24).exterior.coords)
    def mx(gm): return affinity.scale(gm, xfact=-1, yfact=1, origin=(0, 0))
    for nm, zc, lab in ((pre + "T", z_top_plate, "top"), (pre + "L", z_bot_plate, "bottom")):
        if kind == "everyday":
            P_ = Part(nm, f"Everyday arm, {lab}", (0, 0, zc), (1, 0, 0), (0, 1, 0), t, COLD["arm2"], mirror=True,
                      desc="Holds the caster barrel; the barrel passes through both plates and is welded to each.")
            hull = MultiPoint([(xin + 0.05, y0 + 5), (xin + 0.05, p["paddle"][0] - 10)] + boss).convex_hull
            P_.boundary = round_out(hull, 6)
            P_.cutouts.append(Point((xin + x_c) / 2 - 6, (y0 + 5 + p["paddle"][0] - 10) / 2 + 20).buffer(18, 24))
        else:     # one U-shaped plate: both arms joined by a bumper bar ahead of the footplate
            P_ = Part(nm, f"Offroad frame, {lab}", (0, 0, zc), (1, 0, 0), (0, 1, 0), t, COLD["arm2"], center=True,
                      desc="One U-shaped plate: both offroad arms and the bumper bar ahead of the toes. Barrels pass through and are welded.")
            wb = 54.0; yp0 = p["y_slot_f"] - 70.0         # outer web sits 10 mm inside the plate edge
            arm_ = box(xin + 0.05, yp0, xin + wb, p["off_bar"][1])
            arm_ = unary_union([arm_, Point(x_c, ys).buffer(r_b + 22, 32)])
            bar = box(-x_c, p["off_bar"][0], x_c, p["off_bar"][1])
            U_ = unary_union([arm_, mx(arm_), bar])
            P_.boundary = round_out(U_.buffer(12, quad_segs=8).buffer(-12, quad_segs=8), 6)
            for yy in np.arange(p["y_slot_f"] - 30, p["off_bar"][0] - 20, 50.0):
                for sx in (1, -1):
                    P_.cutouts.append(Point(sx * (xin + 22), yy).buffer(11, 24))
            yc_ = (p["off_web_y"] + t / 2 + p["off_bar"][1]) / 2 + 2
            for xx in np.arange(-180.0, 181.0, 40.0):
                P_.cutouts.append(box(xx - 12, p["off_web_y"] + t / 2 + 7, xx + 12, p["off_bar"][1] - 8).buffer(-4).buffer(4))
            centre.append(P_)
        P_.members.append(P_.boundary.buffer(1))
        P_.holes.append((x_c, ys, 2 * r_b, "barrel"))
        plates.append(P_)
    J = []
    for P_ in plates:
        y_base1 = p["paddle"][0] - 10 if kind == "everyday" else y_end
        J.append(Joint(P_, AB, P_.W(xin + 0.05, y0 + 7 if kind == "everyday" else p["y_slot_f"] - 68), P_.W(xin + 0.05, y_base1 - 2), prot=0.0))
    parts = [AB] + plates
    if kind == "offroad":
        xo = xin + 44.0 - t / 2
        OO = Part("OO", "Offroad frame, outer web", (xo, 0, 0), (0, 1, 0), (0, 0, 1), t, COLD["arm"], mirror=True,
                  desc="Outer wall of each offroad arm.")
        y_oo1 = p["off_bar"][0] - 2.0
        OO.boundary = box(p["y_slot_f"] - 60, z_b + t, y_oo1, zt_top - t); OO.members.append(OO.boundary.buffer(1))
        for P_ in plates:
            zz = z_b + t if P_.key.endswith("L") else zt_top - t
            J.append(Joint(OO, P_, OO.W(p["y_slot_f"] - 59, zz), OO.W(y_oo1 - 1, zz)))
        for yy in np.arange(p["y_slot_f"] - 20, y_oo1 - 25, 50.0):
            OO.cutouts.append(Point(yy, (z_b + zt_top) / 2).buffer(13, 24))
        xw = x_c - r_b - 8.0
        OF = Part("OF", "Offroad frame, bumper web", (0, p["off_web_y"], 0), (1, 0, 0), (0, 0, 1), t, COLD["arm"], center=True,
                  desc="Web of the bumper bar: makes the bar a channel so a side hit on one caster is shared by both side plates.")
        OF.boundary = box(-xw, z_b + t, xw, zt_top - t); OF.members.append(OF.boundary.buffer(1))
        for P_ in plates:
            zz = z_b + t if P_.key.endswith("L") else zt_top - t
            J.append(Joint(OF, P_, OF.W(0.0, zz), OF.W(xw - 1, zz)))
        for xx in np.arange(-180.0, 181.0, 45.0):
            OF.cutouts.append(Point(xx, (z_b + zt_top) / 2).buffer(16, 24))
        parts += [OO, OF]; centre.append(OF)
    bolts3 = [np.array([xf, yy, zz]) for (yy, zz) in bolts]
    return parts, J, bolts3, dict(x=x_c, y=ys, z_b=z_b, z_t=zt_top, r=r_b), centre


def build_D(over=None):
    p = resolve(over)
    g = geom(p); t = p["t"]; hw = g["hw"]; seat = g["seat"]; SD = p["SD"]; AH = g["AH"]
    a = g["alpha"]; ca, sa = math.cos(a), math.sin(a)
    top, x_sp, y_fx = g["top"], g["x_sp"], g["y_fx"]
    zbt = p["sp_bottom"]
    parts, J = [], []

    # ---------------------------------------------------------------- side plate with knee hoop, front uprights, footplate paddle
    SP = Part("SP", "Side plate", (x_sp, 0, 0), (0, 1, 0), (0, 0, 1), t, COL["sp"], mirror=True,
              desc="Seat rail, axle grid, post ear, the knee hoop you grab, two slotted front uprights for the caster arm, and the footplate paddle.")
    yr = -70.0; R = p["hoop_r"]; zt = top(SD)
    r0, r1 = p["rear_up"]; f0, f1 = p["front_up"]; q0, q1 = p["paddle"]
    pts = [(yr, g["z_ab"]), (140, g["z_ab"]), (r0, zbt), (q0, zbt), (q0, 55), (q1, 55), (q1, 186), (f1, 186), (f1, zt),
           (SD, zt), (0, top(0)), (0, g["ear_top"]), (yr, g["ear_top"])]
    B = Polygon(pts).buffer(0)
    corner = box(f1 - R, zt - R, f1 + 1, zt + 1).difference(Point(f1 - R, zt - R).buffer(R, 48))
    SP.boundary = round_out(B.difference(corner), 3)
    M = SP.members
    M.append(Polygon([(yr, top(yr) + 2), (SD, zt + 2), (SD, zt - 30), (yr, top(yr) - 30)]))      # seat chord
    M.append(box(SD - 10, zt - 40, f1 + 1, zt + 2))                                                 # hoop top bar (grab)
    M.append(box(r0, zbt - 1, r1, zt))                                                              # rear upright (cross plate behind it)
    M.append(box(f0, 165, f1 + 1, zt + 2))                                                          # front upright
    M.append(box(r1 - 2, zbt - 1, f0 + 2, zbt + 32))                                                # hoop bottom bar
    M += [box(q0, 54, q0 + 36, 187), box(q1 - 36, 54, q1 + 1, 187), box(q0, 54, q1 + 1, 74), box(q0, 166, q1 + 1, 187)]  # paddle frame
    M.append(box(-18, g["z_ab"] - 1, 128, AH + 52))                                                 # axle grid block
    M.append(box(yr, seat(0) - 52, 2, g["ear_top"] + 1))                                            # post ear
    M.append(strip((yr + 14, g["z_ab"] + 14), (-18, g["z_ab"] + 14), 28))
    M.append(strip((116, AH + 40), (116, top(116) - 10), 24))
    M.append(strip((126, g["z_ab"] + 16), (r0 + 4, zbt + 14), 28))                                  # bottom chord
    yk = min(250.0, r0 - 120.0)
    M.append(strip((126, AH + 46), (yk, top(yk) - 14), 24))
    M.append(strip((yk, top(yk) - 14), (r0 + 6, zbt + 40), 24))
    # vertical slots for the caster arm bolts
    for yy in (p["y_slot_r"], p["y_slot_f"]):
        SP.slots.append(LineString([(yy, p["slot_z"][0]), (yy, p["slot_z"][1])]).buffer(p["bolt_hole"] / 2, quad_segs=10))
    parts.append(SP)

    # ---------------------------------------------------------------- seat ledges (sling or pan)
    yl0, yl1, lw = g["y_rx"] + t / 2 + 2.0, SD, p["ledge_w"]
    SL = Part("SL", "Seat ledge", (0, 0, 0), (0, ca, sa), (-1, 0, 0), t, COL["sp"], mirror=True,
              desc="Carries a sling (wrapped and screwed) or a bolt-on seat pan. Stiffens the seat rail against sling pull.")
    SL.O = v3(hw, 0, seat(0)) + np.cross(SL.U, SL.V) * (-t / 2)
    SL.boundary = box(yl0 / ca, 0, yl1 / ca, lw); SL.members.append(SL.boundary.buffer(3))
    for k in range(9):
        u = (20 + k * (yl1 - yl0 - 40) / 8 + yl0) / ca
        SL.slots.append(Point(u, lw / 2 + 2).buffer(3.3, 16))
    J.append(Joint(SL, SP, SL.W(yl0 / ca + 1, 0), SL.W(yl1 / ca - 1, 0)))
    parts.append(SL)

    # ---------------------------------------------------------------- cross plates + rear torsion box (as rev C)
    RX = Part("RX", "Rear cross plate", (0, g["y_rx"], 0), (1, 0, 0), (0, 0, 1), t, COL["x"], center=True,
              desc="Rear shear wall behind the axle grid. Stops below the seat, so nothing presses on the user's back.")
    rx_top = seat(g["y_rx"]) - t - 1.0
    RX.boundary = box(-hw, g["z_ab"] + 4, hw, rx_top)
    J.append(Joint(RX, SP, RX.W(hw, g["z_ab"] + 4), RX.W(hw, rx_top)))
    FX = Part("FX", "Front cross plate", (0, y_fx, 0), (1, 0, 0), (0, 0, 1), t, COL["x"], center=True,
              desc="Front shear wall under the seat edge, right behind the rear uprights: takes the caster arms' twist.")
    dip = 95.0; fx_top = seat(y_fx) - 1.5; fx_sh = seat(y_fx + t / 2) - t / ca - 0.3
    xi_ = hw - lw - 1
    xs_ = np.linspace(-xi_, xi_, 41)
    fx_curve = [(x_, fx_top - 0.6 * dip * (1 - (x_ / xi_) ** 2)) for x_ in xs_]
    FX.boundary = Polygon([(-hw, zbt), (hw, zbt), (hw, fx_sh), (xi_, fx_sh)] + fx_curve[::-1] + [(-xi_, fx_sh), (-hw, fx_sh)]).buffer(0)
    J.append(Joint(FX, SP, FX.W(hw, zbt + 1), FX.W(hw, fx_sh), prot=0.0))      # flush: the caster arm sits on the outside
    J.append(Joint(FX, SL, FX.W(xi_ + 1, fx_sh), FX.W(hw - 1, fx_sh), n=1, keep_ends=2.0, prot=0.0))
    parts += [RX, FX]
    y2 = g["y_rx"] - 24.0
    RX2 = Part("RX2", "Rear cross plate, back", (0, y2, 0), (1, 0, 0), (0, 0, 1), t, COL["x"], center=True,
               desc="Closes the rear torsion box with the rear cross plate and two caps.")
    RX2.boundary = box(-hw, g["z_ab"] + 4, hw, rx_top)
    J.append(Joint(RX2, SP, RX2.W(hw, g["z_ab"] + 4), RX2.W(hw, rx_top)))
    caps = []
    for nm_, zc_ in (("RXT", rx_top + t / 2), ("RXB", g["z_ab"] + 4 - t / 2)):
        C_ = Part(nm_, "Rear box cap", (0, 0, zc_), (1, 0, 0), (0, 1, 0), t, COL["x"], center=True, desc="Cap of the rear torsion box.")
        C_.boundary = box(-hw, y2 - t / 2 - 2, hw, g["y_rx"] + t / 2 + 2); C_.members.append(C_.boundary.buffer(1))
        J.append(Joint(C_, SP, C_.W(hw, y2 - t / 2 - 1), C_.W(hw, g["y_rx"] + t / 2 + 1), n=1))
        for W_ in (RX, RX2):
            zz = rx_top if nm_ == "RXT" else g["z_ab"] + 4
            J.append(Joint(W_, C_, W_.W(0, zz), W_.W(hw - 1, zz)))
        caps.append(C_)
    SP.members.append(box(y2 - 12, g["z_ab"] - 1, y2 + 12, g["ear_top"]))
    parts += [RX2] + caps

    # ---------------------------------------------------------------- footplate on the paddles (knock-down, 4 heights)
    z_use = p["fp_rows"][p["fp_row_use"]]
    swing = p["casters"][6]["swivel_r"] + 6.0                       # everyday arm takes casters up to 6 in
    FP = Part("FP", "Footplate", (0, 0, z_use - t / 2), (1, 0, 0), (0, 1, 0), t, COL["fp"], center=True,
              desc="Knock-down: tabs drop into one of 4 slot rows in the side-plate paddles and are pinned outside. Rear corners cut clear of the everyday caster swing.")
    fpb = box(-hw, p["fp_y0"], hw, p["fp_y1"])
    for sx in (-1, 1):
        fpb = fpb.difference(Point(sx * g["x_c"], p["y_every"]).buffer(swing, 64))
    FP.boundary = round_out(fpb, 6); FP.members.append(FP.boundary.buffer(5))
    y_full = p["y_every"] + math.sqrt(max(swing ** 2 - (g["x_c"] - hw) ** 2, 0)) + 1
    y_full = max(y_full, p["paddle"][0] + 8.0)                 # tabs must land in the paddle
    g["fp_tab_y0"] = y_full
    for j in range(3):
        vv = p["fp_y0"] + (p["fp_y1"] - p["fp_y0"]) * (j + 1) / 4
        FP.cutouts.append(box(12, vv - 10, hw - 62, vv + 10).buffer(-8).buffer(8))
        FP.cutouts.append(box(-(hw - 62), vv - 10, -12, vv + 10).buffer(-8).buffer(8))
    Jf = Joint(FP, SP, FP.W(hw, y_full), FP.W(hw, p["fp_y1"]), prot=14.0, n=2, keep_ends=4.0)
    J.append(Jf); parts.append(FP)
    FR = None
    if p["fp_rib"]:      # rib under the footplate between the two tab zones: the plate alone is a 4 mm strip spanning 420 mm
        y_r = p["fp_y1"] - 15.0                   # clear of the lightening slots
        FR = Part("FR", "Footplate rib", (0, y_r, 0), (1, 0, 0), (0, 0, 1), t, COL["fp"], center=True,
                  desc="Welded under the footplate across its full width; the footplate and rib lift out together.")
        FR.boundary = box(-(hw - 1.5), z_use - t - p["fp_rib"], hw - 1.5, z_use - t); FR.members.append(FR.boundary.buffer(1))
        J.append(Joint(FR, FP, FR.W(0.0, z_use - t), FR.W(hw - 2, z_use - t)))
        parts.append(FR)

    # ---------------------------------------------------------------- caster arms (bolt-on)
    arms = {}
    for kind, cin in (("everyday", p["caster_in"] if p["arm"] == "everyday" else 6), ("offroad", p["caster_in"] if p["arm"] == "offroad" else 8)):
        zb_ = p["casters"][cin]["crown"] + p["arm_dz"]          # arm_dz: slide the arm to keep the seat rake when the rear axle row changes
        aparts, aJ, abolts, barrel, acentre = make_arm(p, g, kind, zb_)
        arms[kind] = dict(parts=aparts, joints=aJ, bolts=abolts, barrel=barrel, caster=cin, centre=acentre)
    for kind in arms:
        J += arms[kind]["joints"]

    # ---------------------------------------------------------------- back
    PW, PF, BB, u_rear = add_back(parts, J, p, g)
    pf_top = p["back_h"] + 30 - 6 - 46                         # below the crossbar
    for k in range(6):
        vk = p["ear_h"] + 70 + k * 40.0
        if vk > pf_top - 12: break
        PF.slots.append(Point(-13.0, vk).buffer(3.3, 16))
    parts += [PW, PF, BB]
    for vv in np.arange(p["ear_h"] + 60, p["back_h"] - 20, 48.0):
        PW.cutouts.append(box(-6, vv - 14, 14, vv + 14).buffer(-5).buffer(5))

    SP.keepout.append(box(-95, seat(-40) - 50, 15, g["ear_top"] + 5))
    J.sort(key=lambda j: 0 if j.stem.key in ("FP",) else 1)
    for Jx in J: make_joint_geometry(Jx, J, p)
    for tc in Jf.tab_centers:
        FP.holes.append((hw + t + 8.0, y_full + tc, 5.5, f"pin{tc:.0f}"))
    base = [s for s in SP.slots if abs(s.centroid.y - (z_use - t / 2)) < 6 and s.centroid.x > q0 - 5]
    for z in p["fp_rows"]:
        if z == z_use: continue
        for s in base: SP.slots.append(affinity.translate(s, 0, z - z_use))
    add_axle_grid_R(SP, p, g); back_holes(SP, PW, p, g)
    for P_ in [RX, FX, FP, RX2] + caps + arms["offroad"]["centre"] + ([FR] if FR else []): mirror_center_features(P_)
    for P_ in (RX, RX2): auto_lighten(P_, 18, 20, min_cell=80, x_min=140)
    lighten_fx(FX, hw, 220.0, fx_top, fx_curve, fx_sh)
    for C_ in caps:
        for xx in np.arange(-hw + 50, hw - 40, 46.0):
            C_.cutouts.append(Point(xx, g["y_rx"] - 12).buffer(7, 16))

    # ---------------------------------------------------------------- options: seat pan, back pan
    SEAT = Part("SEAT", "Seat pan (option)", (0, 0, seat(0)) + np.array([0, -sa, ca]) * t / 2, (1, 0, 0), (0, ca, sa), t, COLD["pan"], center=True,
                desc="Bolt-on option: drops onto the ledges and bolts through them. Leave it off for a sling.")
    v0, v1 = (yl0 + 2) / ca, SD / ca
    SEAT.boundary = box(-(hw - 1), v0, hw - 1, v1); SEAT.members.append(SEAT.boundary.buffer(4))
    for i_ in range(5):
        for j_ in range(5):
            SEAT.holes.append((-hw + 54 + i_ * (2 * hw - 108) / 4, v0 + 50 + j_ * (v1 - v0 - 96) / 4, 60.0, f"sh{i_}{j_}"))
    b_ = math.radians(p["recline_default"]); VP = v3(0, -math.sin(b_), math.cos(b_))
    BP = Part("BP", "Back pan (option)", (0, 0, 0), (1, 0, 0), VP, t, COLD["pan"], center=True,
              desc="Bolt-on option: bolts to the post flanges for a rigid back with foam. Leave it off for a sling back.")
    BP.O = v3(0, *PF.W(0, 0, -t)[1:]); BP.N = np.cross(BP.U, BP.V)
    bp_v0, bp_v1 = p["ear_h"] + 52, p["back_h"] + 20
    BP.boundary = round_out(box(-(hw + 1), bp_v0, hw + 1, bp_v1), 20); BP.members.append(BP.boundary.buffer(2))
    for i_ in range(4):
        for j_ in range(3):
            BP.holes.append((-hw + 80 + i_ * (2 * hw - 160) / 3, bp_v0 + 45 + j_ * (bp_v1 - bp_v0 - 90) / 2, 52.0, f"bh{i_}{j_}"))

    use = arms[p["arm"]]; other = arms["offroad" if p["arm"] == "everyday" else "everyday"]
    A = dict(p=p, g=g, parts=parts + use["parts"], joints=J, options=[SEAT, BP], alt_arm=other["parts"], arms=arms,
             name="Flat-pack wheelchair, rev D", kind="D")
    A["fea"] = fea_spec(p, g, seat_parts={"SL"}, seat_region=lambda c: 0 <= c[1] <= SD)
    A["fea"]["axle_d"] = p["axle_d"]
    br = use["barrel"]; pre = "A" if p["arm"] == "everyday" else "O"
    A["fea"]["caster"] = dict(parts=[pre + "T", pre + "L"], x=br["x"], y=br["y"], r=br["r"], z_b=br["z_b"])
    A["fea"]["sling"] = dict(part="SL", x_in=hw - p["ledge_w"], ratio=1.67)
    bolts = use["bolts"]
    A["laps"] = [(pre + "B", "SP", (lambda c, bolts=bolts: any(np.hypot(c[1] - b[1], c[2] - b[2]) < 10.0 and abs(abs(c[0]) - b[0]) < 8 for b in bolts)))]
    A["p"]["CH"] = br["z_b"]                  # lever arm for caster loads in the FE cases
    return A


if __name__ == "__main__":
    for arm in ("everyday", "offroad"):
        A = build_D({"arm": arm, "caster_in": 6 if arm == "everyday" else 8})
        p = A["p"]
        m = sum(P.outline(p).area * P.t * 7.85e-6 * len(P.instances()) for P in A["parts"])
        ma = sum(P.outline(p).area * P.t * 7.85e-6 * len(P.instances()) for P in A["arms"][arm]["parts"])
        print(arm, "frame mass incl. arms", round(m, 2), "kg; arms", round(ma, 2), "kg; parts", sum(len(P.instances()) for P in A["parts"]),
              "barrel", {k: round(v, 1) for k, v in A["arms"][arm]["barrel"].items()})

