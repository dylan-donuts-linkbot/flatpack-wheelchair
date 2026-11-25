"""Sweep each parameter across its range (others at default) for both caster kits; prints OK/FAIL per value."""
import json, itertools, sys
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flatpack_wheelchair import api, params as P
S = P.SCHEMA
res = {}
def run(u):
    r = api.validate(u)
    return r["ok"], [e["msg"] for e in r["errors"]][:2], r["info"]
one = {
 "seat_width": range(340, 501, 20), "seat_depth": range(360, 481, 20), "seat_height_front": range(440, 541, 20),
 "seat_height_rear": range(400, 491, 10), "back_height": range(280, 461, 30), "recline_default": [4, 10, 16],
 "rear_wheel_diameter": [559, 610, 635, 660], "caster_outboard": range(50, 91, 10), "caster_arm_shift": range(-60, 81, 20),
 "barrel_od": [30, 34, 38, 42, 45, 48], "barrel_length": [45, 50, 64, 80, 90], "plate_thickness": [3.0, 3.4, 4.0, 4.76],
 "slot_clearance": [0.1, 0.3, 0.8, 1.5], "footplate_rib": [0, 15, 20, 30, 35], "footplate_row": [0, 1, 2, 3],
 "caster_crown_measured": [90, 110, 140, 175, 200, 230, 260, 270], "caster_trail_measured": [10, 30, 45, 60, 80, 90],
}
for k, vals in one.items():
    for v in vals:
        for kit, cs in (("everyday", 6), ("offroad", 8)):
            u = {k: v, "caster_kit": kit, "caster_size": cs}
            if k == "seat_height_front": u["seat_height_rear"] = min(v - 30, 470)
            if k == "seat_height_rear": u["seat_height_front"] = max(v + 30, 460) if v + 30 <= 540 else 540
            ok, e, i = run(u)
            res[f"{k}={v} {kit}"] = (ok, e)
            print(f"{k}={v} {kit}: {'OK' if ok else 'FAIL'} {e}", flush=True)
for kit, sizes in (("everyday", [4, 5, 6, 8]), ("offroad", [4, 5, 6, 8])):
    for cs in sizes:
        for dz in (-30, 0, 30):
            ok, e, i = run({"caster_kit": kit, "caster_size": cs, "caster_arm_shift": dz})
            print(f"kit {kit} {cs}in dz{dz}: {'OK' if ok else 'FAIL'} {e}", flush=True)
for SW, SD in itertools.product((360, 420, 480), (380, 420, 460)):
    for kit, cs in (("everyday", 6), ("everyday", 4), ("offroad", 8)):
        ok, e, i = run({"seat_width": SW, "seat_depth": SD, "caster_kit": kit, "caster_size": cs})
        print(f"SW{SW} SD{SD} {kit}{cs}: {'OK' if ok else 'FAIL'} {e} tyre={i.get('caster_tyre_clearance_mm')} fwd={i.get('stability',{}).get('forward_margin_reaching_deg')}", flush=True)
for wd, srh in itertools.product((559, 610, 635, 660), (410, 440, 470)):
    ok, e, i = run({"rear_wheel_diameter": wd, "seat_height_rear": srh, "seat_height_front": srh + 50})
    print(f"wheel{wd} SRH{srh}: {'OK' if ok else 'FAIL'} {e} tyre={i.get('caster_tyre_clearance_mm')}", flush=True)
