"""Public API for the website or any other caller.

    from flatpack_wheelchair.api import validate, generate
    result = validate({"seat_width": 400, "caster_kit": "offroad", "caster_size": 8})
    if result["ok"]: generate({"seat_width": 400}, "out/")
"""
import copy
from . import params as P
from . import design, checks, export

HARDWARE = [
    dict(item="Axle rod", spec="5/8 in cold-rolled round bar, wheel_d-dependent length (≈ seat width + 190 mm), threaded 5/8-11 for 40 mm at each end", qty=1),
    dict(item="Axle nuts", spec="5/8-11 nylon-insert lock nuts + flat washers", qty=2),
    dict(item="Axle spacers", spec="Washers or plate-drop rings, 16.6 mm bore, to fill side plate → hub (≈ 45 mm)", qty="set"),
    dict(item="Rear wheels", spec="Wheels whose hubs take a 5/8 in (16 mm) axle; quick-release wheelchair hubs do NOT fit without adapters", qty=2),
    dict(item="Casters", spec="Standard wheelchair fork casters with stem bearings; size per caster_size", qty=2),
    dict(item="Caster barrels", spec="Steel tube, OD = barrel_od, length = barrel_length, bored for the fork's stem bearings", qty=2),
    dict(item="Caster arm bolts", spec="M8 × 25 button head (head inside, next to the legs), washers, nylon-insert nuts outside", qty=8),
    dict(item="Back post bolts", spec="M8 bolts + nyloc nuts: pivot, recline and crossbar", qty=8),
    dict(item="Footplate pins", spec="5 mm clevis or R-clip pins", qty=4),
    dict(item="Seat and back", spec="Sling (wrapped and screwed to the ledges / post flanges), or the optional pans bolted with M6", qty="—"),
]


def _build(user):
    over = P.to_internal(user)
    return design.build_D(over)


def validate(user=None, clash=True):
    """Range/rule checks, then builds the geometry and runs the geometry checks. Never raises on bad input."""
    user = dict(user or {})
    errs, warns = P.check_ranges(user)
    info = {}
    if not errs:
        try:
            A = _build(user)
            e2, w2, info = checks.run_all(A, clash=clash)
            errs += e2; warns += w2
        except Exception as ex:          # geometry kernel failed for this combination
            errs.append(dict(rule="build", msg=f"geometry could not be built: {type(ex).__name__}: {ex}"))
    unvalidated = [w for w in warns if w.get("level") == "unvalidated"]
    status = "error" if errs else ("geometry-checked only" if unvalidated else "analysed configuration")
    return dict(ok=not errs, status=status, errors=errs, warnings=warns, info=info,
                params=dict(P.defaults(), **user), design_rev=P.DESIGN_REV, schema_version=P.SCHEMA_VERSION)


def generate(user, out_dir, kits=None, options=True, nest=True):
    """Validate, then write DXFs, nest, BOM, 3D model and report into out_dir. Refuses to write if validation fails."""
    rep = validate(user)
    if not rep["ok"]:
        return rep
    A = _build(user)
    kits = kits or ("frame", A["p"]["arm"])
    rep["hardware"] = copy.deepcopy(HARDWARE)
    rep["resolved_internal"] = {k: v for k, v in A["p"].items() if k not in ("w",)}
    return export.write_all(A, out_dir, rep, kits=tuple(kits), options=options, do_nest=nest)
