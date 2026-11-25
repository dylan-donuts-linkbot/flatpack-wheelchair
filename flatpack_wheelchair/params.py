"""User-facing parameters: the single source of truth for names, units, defaults and allowed ranges.

`SCHEMA` is exported to `parameters.schema.json` (see `python -m flatpack_wheelchair schema`).
Each entry maps a user-facing id to the generator's internal key (`key`).

Range vocabulary used throughout:
  hard_min / hard_max   the generator refuses values outside this range (geometry breaks or is unsafe).
  min / max             the range the geometry has been swept and checked across (builds, no part
                        clashes, clearance checks pass at the defaults of every other parameter).
  validated             the point (or set) where the full strength model was run. Anything else is
                        geometry-checked only: see docs/ENGINEERING.md.
"""
import json

SCHEMA_VERSION = "1.0.0"
DESIGN_REV = "D"

SCHEMA = {
    # ------------------------------------------------------------------ fit
    "seat_width": dict(key="SW", group="fit", label="Seat width", unit="mm", type="number", default=420, step=10,
        min=340, max=500, hard_min=340, hard_max=500, validated=[420],
        tolerance="±2 mm as built (set by laser-cut cross plates)",
        help="Clear width between the two side plates. Measure hip width seated, add 0–25 mm for clothing. Too wide makes the pushrims hard to reach; too narrow causes pressure on the hips."),
    "seat_depth": dict(key="SD", group="fit", label="Seat depth", unit="mm", type="number", default=420, step=10,
        min=380, max=480, hard_min=360, hard_max=480, validated=[420],
        tolerance="±2 mm",
        help="Backrest plane to front edge of the seat. Measure from the back of the buttocks to the back of the knee, subtract 25–50 mm so the seat edge doesn't press behind the knee. The knee hoop, caster arm slots and footplate all move with this value."),
    "seat_height_front": dict(key="SFH", group="fit", label="Seat height, front", unit="mm", type="number", default=490, step=5,
        min=440, max=540, hard_min=440, hard_max=540, validated=[490],
        tolerance="±5 mm (depends on caster and axle choices; fine-tuned with the arm slots)",
        help="Floor to top of the seat rail at the front edge, before cushion. Must clear the knees under a table/desk once a cushion is added."),
    "seat_height_rear": dict(key="SRH", group="fit", label="Seat height, rear", unit="mm", type="number", default=440, step=5,
        min=400, max=490, hard_min=400, hard_max=490, validated=[440],
        tolerance="±5 mm; the axle row adds ±30 mm after building",
        help="Floor to top of the seat rail at the backrest, with the axle in its middle row. Front minus rear is the seat 'dump' (rake); 30–60 mm is typical for active users."),
    "back_height": dict(key="back_h", group="fit", label="Back post length above the seat", unit="mm", type="number", default=360, step=10,
        min=280, max=460, hard_min=280, hard_max=460, validated=[360],
        tolerance="±2 mm; the post also has 3 height holes 25 mm apart",
        help="Lower backs free the shoulder blades for pushing; higher backs give more trunk support."),
    "recline_default": dict(key="recline_default", group="fit", label="Back angle hole used for the drawings", unit="deg from vertical", type="enum",
        default=10, options=[4, 10, 16], validated=[10],
        help="The side plate always gets all three recline holes (about 87°, 93° and 99° seat-to-back). This only sets how the back is drawn and which hole the documentation assumes."),
    "footplate_heights": dict(key="fp_rows", group="fit", label="Footplate height rows", unit="mm above floor", type="array",
        default=[75, 100, 125, 150], item_min=70, item_max=160, min_items=1, max_items=4, validated=[[75, 100, 125, 150]],
        tolerance="Rows must be ≥ 20 mm apart",
        help="Heights (top of footplate) of the slot rows cut in the paddles. Seat-to-footplate distance = front seat height − row height − cushion compression. Ground clearance under the footplate is the row height minus about 30 mm (plate + rib)."),
    "footplate_row": dict(key="fp_row_use", group="fit", label="Footplate row fitted", unit="index", type="integer", default=1, min=0, max=3,
        help="Which row the footplate is drawn in (0 = lowest). Changeable after building with no tools."),

    # ------------------------------------------------------------------ wheels and casters
    "rear_wheel_diameter": dict(key="wheel_d", group="wheels", label="Rear wheel outside diameter", unit="mm", type="enum",
        default=610, options=[559, 610, 635, 660], option_labels=["22 in", "24 in", "25 in", "26 in"],
        validated=[610], help="Tyre outside diameter. Sets the axle height. 24 in (610) is the default."),
    "rear_axle_fore_aft": dict(key="axle_use_y", group="wheels", label="Rear axle hole, fore-aft", unit="mm ahead of the backrest", type="enum",
        default=70, options=[10, 40, 70, 100], validated=[70],
        help="Assembly setting (all 12 holes are always cut). Forward = easier to push and wheelie, less stable backwards. Start new users at 10 or 40. Some holes are blocked by the caster swing for small seat depths: the report lists usable holes."),
    "rear_axle_row": dict(key="axle_use_z", group="wheels", label="Rear axle hole, row", unit="mm from middle row", type="enum",
        default=0, options=[-30, 0, 30], validated=[0],
        help="Assembly setting. +30 (upper hole) lowers the rear of the seat by 30 mm, −30 raises it. Shift the caster arms by the same amount to keep the seat rake."),
    "axle_diameter": dict(key="axle_d", group="wheels", label="Axle rod diameter", unit="mm", type="enum", default=15.9, options=[15.9],
        option_labels=["5/8 in"], help="Threaded-rod axle through both side plates. Only 5/8 in is supported; the hole is cut at 16.6 mm."),
    "caster_kit": dict(key="arm", group="wheels", label="Caster kit", type="enum", default="everyday", options=["everyday", "offroad"],
        validated=["everyday", "offroad"],
        help="Everyday: caster beside the heel, compact. Offroad: casters ahead of the toes joined by a bumper bar; longer wheelbase, rolls over more. Both kits bolt to the same slots, so a builder can cut both."),
    "caster_size": dict(key="caster_in", group="wheels", label="Caster wheel size", unit="in", type="enum", default=6, options=[4, 5, 6, 8],
        validated=["6 with everyday", "8 with offroad"], depends="everyday allows 4, 5, 6; offroad allows 6, 8",
        help="Standard wheelchair fork caster. Smaller rolls easier and turns tighter indoors; larger rolls over gaps and grass."),
    "caster_crown_measured": dict(key="caster_crown", group="wheels", label="Measured fork crown height", unit="mm", type="number",
        default=None, nullable=True, min=115, max=260, hard_min=90, hard_max=270,
        help="Floor to the top of the fork crown (where the barrel sits), measured on the actual fork. Leave empty to use the estimate for the chosen size (4 in 125, 5 in 150, 6 in 175, 8 in 228 — estimates, not measurements)."),
    "caster_trail_measured": dict(key="caster_trail", group="wheels", label="Measured caster trail", unit="mm", type="number",
        default=None, nullable=True, min=20, max=55, hard_min=10, hard_max=90,
        help="Horizontal distance from the stem axis to the wheel axle. Leave empty for the estimate (35/40/45/55 mm)."),
    "caster_outboard": dict(key="caster_out_mm", group="wheels", label="Caster stem outboard of the side plate", unit="mm", type="number",
        default=66, min=55, max=90, hard_min=55, hard_max=90, validated=[66],
        help="Puts the caster outside the frame footprint (66 mm ≈ 2.6 in). More outboard is more stable sideways but wider."),
    "caster_arm_shift": dict(key="arm_dz", group="wheels", label="Caster arm shift in the slots", unit="mm", type="number", default=0,
        min=-30, max=30, hard_min=-60, hard_max=80, step=5,
        help="Moves both arms up (+) or down (−) in the slots from the nominal position for the caster. Use it to level the seat after changing the rear axle row (+30 for the top row, −30 for the bottom row) or to match a measured fork. Assembly setting only — the slots are cut the same."),
    "barrel_od": dict(key="barrel_od", group="wheels", label="Caster barrel outside diameter", unit="mm", type="number", default=38,
        min=30, max=48, hard_min=30, hard_max=48, help="Tube that holds the fork stem bearings. Pick it after buying the fork: bearing outside diameters differ by brand."),
    "barrel_length": dict(key="barrel_len", group="wheels", label="Caster barrel length", unit="mm", type="number", default=64,
        min=45, max=90, hard_min=45, hard_max=90, help="Usually the fork stem length minus room for the nut. Also sets the arm's depth."),

    # ------------------------------------------------------------------ fabrication
    "plate_thickness": dict(key="t", group="fabrication", label="Plate thickness", unit="mm", type="enum", default=4.0,
        options=[3.0, 3.4, 4.0, 4.76], option_labels=["3 mm", "10 ga (3.4 mm)", "4 mm", "3/16 in (4.76 mm)"], validated=[4.0],
        help="One thickness for every part. Only 4 mm has a strength analysis. Thinner plate is lighter but has NOT been checked and will be weaker; 3/16 in is the nearest common US size and is heavier."),
    "slot_clearance": dict(key="slot_clear", group="fabrication", label="Slot clearance (total)", unit="mm", type="number", default=0.3,
        min=0.1, max=1.5, hard_min=0.1, hard_max=1.5, step=0.05,
        help="Slot width minus plate thickness. Fiber laser / waterjet 0.3; plasma 0.8. Too tight and tabs won't seat; too loose and the frame won't self-square."),
    "footplate_rib": dict(key="fp_rib", group="fabrication", label="Footplate rib depth", unit="mm", type="number", default=20,
        min=0, max=35, hard_min=0, hard_max=35,
        help="Rib welded under the footplate. 0 removes it (the bare plate sags about 3× more under a foot load)."),

    # ------------------------------------------------------------------ user (checks only)
    "user_mass": dict(key=None, group="user", label="User body mass", unit="kg", type="number", default=100, min=30, max=100, hard_min=20, hard_max=140,
        validated=[100], help="Not used for geometry. The strength model used 100 kg. Above 100 kg the design is outside its checked range."),
}

GROUPS = {"fit": "Fit to the user", "wheels": "Wheels and casters", "fabrication": "Fabrication", "user": "User"}

# Allowed combinations that are not simple ranges.
RULES = [
    dict(id="caster_kit_size", text="Everyday kit: caster_size 4, 5 or 6. Offroad kit: caster_size 6 or 8."),
    dict(id="seat_rake", text="seat_height_front − seat_height_rear must be between 0 and 80 mm."),
    dict(id="axle_below_rail", text="seat_height_rear must be at least (rear_wheel_diameter / 2 + 90) mm so the 3×4 axle grid fits under the seat rail."),
    dict(id="arm_in_slots", text="Both caster arm bolt pairs must land inside the slots (165–340 mm above the floor): crown height + caster_arm_shift + 50 ≥ 165 and + 80 ≤ 340."),
    dict(id="tyre_clearance", text="The everyday caster's swing must clear the rear tyre by ≥ 8 mm with the axle in the chosen fore-aft hole. Holes that fail are reported as unusable (warning); the chosen hole failing is an error."),
    dict(id="offroad_height", text="The offroad frame's bottom must sit ≥ 15 mm above the highest footplate row (crown height + caster_arm_shift − 2 ≥ highest row + 15), or it hits the footplate pins."),
    dict(id="footplate_clearance", text="The offroad caster's swing must clear the footplate and paddle by ≥ 5 mm."),
    dict(id="footplate_tabs", text="The footplate must keep ≥ 40 mm of tab length on each side after its rear corners are cut for the everyday caster."),
    dict(id="forward_stability", text="With the user reaching forward, the centre of mass must stay behind the caster contact (forward margin > 0°)."),
]

FIXED = {
    "axle_positions_fore_aft_mm": [10, 40, 70, 100],
    "axle_positions_vertical_mm": [-30, 0, 30],
    "recline_options_deg_from_vertical": [4, 10, 16],
    "bolt_hole_mm": 8.5,
    "arm_slot_z_mm": [165, 340],
    "material": "Hot-rolled mild steel, S235JR / ASTM A36 / A1011 SS Gr 36 or equivalent (yield ≥ 235 MPa)",
}


def defaults():
    return {k: v["default"] for k, v in SCHEMA.items()}


def to_internal(user):
    """User-facing dict (ids from SCHEMA) -> generator overrides. Unknown ids raise."""
    over = {}
    for k, v in (user or {}).items():
        if k not in SCHEMA: raise KeyError(f"unknown parameter '{k}'")
        key = SCHEMA[k]["key"]
        if key is None or v is None: continue
        if SCHEMA[k]["type"] == "array": v = tuple(float(x) for x in v)
        over[key] = v
    if "axle_use_y" in over or "axle_use_z" in over:
        over["axle_use"] = (float(over.pop("axle_use_y", 70.0)), float(over.pop("axle_use_z", 0.0)))
    return over


def check_ranges(user):
    """Returns (errors, warnings) from ranges, enums and combination rules. Geometry checks are in checks.py."""
    errs, warns = [], []
    u = defaults(); u.update({k: v for k, v in (user or {}).items()})
    for k, v in u.items():
        if k not in SCHEMA: errs.append(dict(id=k, msg="unknown parameter")); continue
        s = SCHEMA[k]
        if v is None:
            if not s.get("nullable"): errs.append(dict(id=k, msg="required"))
            continue
        if s["type"] == "enum":
            if v not in s["options"]: errs.append(dict(id=k, msg=f"must be one of {s['options']}"))
        elif s["type"] == "array":
            if not (s["min_items"] <= len(v) <= s["max_items"]): errs.append(dict(id=k, msg=f"needs {s['min_items']}–{s['max_items']} values"))
            if any(x < s["item_min"] or x > s["item_max"] for x in v): errs.append(dict(id=k, msg=f"each value must be {s['item_min']}–{s['item_max']}"))
            vs = sorted(v)
            if any(b - a < 20 for a, b in zip(vs, vs[1:])): errs.append(dict(id=k, msg="rows must be at least 20 mm apart"))
        else:
            lo, hi = s.get("hard_min", s.get("min")), s.get("hard_max", s.get("max"))
            if lo is not None and v < lo or hi is not None and v > hi:
                errs.append(dict(id=k, msg=f"outside the allowed range {lo}–{hi} {s.get('unit', '')}".strip()))
            elif (s.get("min") is not None and v < s["min"]) or (s.get("max") is not None and v > s["max"]):
                warns.append(dict(id=k, msg=f"outside the checked range {s['min']}–{s['max']}; geometry builds but has not been swept"))
        if k == "caster_size":
            if (u.get("caster_kit"), v) not in (("everyday", 6), ("offroad", 8)):
                warns.append(dict(id=k, level="unvalidated", msg="strength analysis was only run with 6 in (everyday) and 8 in (offroad) casters"))
            continue
        if s.get("validated") and v not in s["validated"] and k != "footplate_row":
            warns.append(dict(id=k, level="unvalidated", msg=f"strength analysis was only run at {s['validated']}"))
    if u["footplate_row"] >= len(u["footplate_heights"]): errs.append(dict(id="footplate_row", msg="row index beyond the number of rows"))
    ok = {"everyday": (4, 5, 6), "offroad": (6, 8)}[u["caster_kit"]] if u["caster_kit"] in ("everyday", "offroad") else ()
    if u["caster_size"] not in ok: errs.append(dict(id="caster_size", rule="caster_kit_size", msg=f"{u['caster_kit']} kit takes {list(ok)} in casters"))
    rake = u["seat_height_front"] - u["seat_height_rear"]
    if not 0 <= rake <= 80: errs.append(dict(id="seat_height_front", rule="seat_rake", msg=f"seat rake {rake:.0f} mm; must be 0–80"))
    if u["seat_height_rear"] < u["rear_wheel_diameter"] / 2 + 90:
        errs.append(dict(id="seat_height_rear", rule="axle_below_rail", msg=f"rear seat must be ≥ {u['rear_wheel_diameter'] / 2 + 90:.0f} mm with this wheel"))
    if u["user_mass"] > 100: warns.append(dict(id="user_mass", level="unvalidated", msg="above the 100 kg used in the strength model"))
    return errs, warns


def schema_json():
    return dict(schema_version=SCHEMA_VERSION, design="flatpack-wheelchair", design_rev=DESIGN_REV, units="mm unless stated",
                groups=GROUPS, parameters=SCHEMA, rules=RULES, fixed=FIXED,
                range_vocabulary=dict(hard_min_max="refused outside", min_max="geometry swept and checked",
                                      validated="strength model run at these values only"))


if __name__ == "__main__":
    print(json.dumps(schema_json(), indent=1))
