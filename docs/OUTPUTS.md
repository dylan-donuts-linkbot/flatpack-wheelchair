# Generated files

`python -m flatpack_wheelchair generate params.json out/` (or `api.generate`) writes:

| File | Contents |
|---|---|
| `dxf/<kit>_<KEY>_<name>_x<qty>.dxf` | One part per file, mm. `kit` is `frame`, `everyday`, `offroad` or `option`. |
| `dxf/NEST_2500x1250.dxf` | Every frame part and the chosen kit(s) nested on one sheet (layer `SHEET` is the sheet outline). |
| `bom.csv` | One row per part: key, name, kit, qty, thickness, mass each, cut length, pierces, joining method, bounding box, description. |
| `report.json` | Validation result plus `info`, BOM, nest stats, hardware list and every resolved internal parameter. |
| `model.json` | 3D viewer data (below). |
| `assembly.stl` | Assembled frame with the active caster kit and options, each plate extruded to thickness. For viewing only, not for CAM. |
| `side.svg`, `nest.svg` | Previews. |

## DXF conventions
- Units mm, R2010 format, 2D polylines only.
- Layer `CUT_OUTER` (red): outer profile. `CUT_INNER` (blue): holes, slots, cut-outs. `LABEL` (green): part tag. **Do not cut the label.**
- The arm slots in the side plate and the footplate slot rows are cut in every build. The chosen footplate row and arm height only affect assembly.

## report.json
```
ok, status                          see README
errors[] / warnings[]               {rule|id, msg, level?}
info.frame_mass_kg                  steel frame + active kit (no options, no hardware)
info.alt_kit_mass_kg                the other caster kit
info.options_mass_kg                {SEAT, BP} steel pans
info.arm_bolt_heights_mm            [lower, upper] bolt heights in the slots
info.caster_tyre_clearance_mm       {axle hole: gap}   (everyday kit)
info.usable_axle_fore_aft_mm        axle hole columns the caster swing does not block
info.caster_footplate_clearance_mm  (offroad kit)
info.caster_paddle_clearance_mm     (offroad kit)
info.stability                      side tip, rear tip per hole, forward margin, caster load share, wheelbase, assumptions
info.overall_width_mm               max of across the pushrims and across the caster barrel bosses
info.seat_to_footplate_mm           front seat height minus the fitted footplate row
info.footplate_ground_clearance_mm
info.clashes                        {"A/B": sample count}; must be empty
nest                                sheet, used length, utilisation, failed parts
bom[], hardware[], resolved_internal{}
```

## model.json
```json
{"units": "mm", "axes": "x right, y forward, z up; origin on the floor at the backrest plane",
 "parts": [{"key": "SP", "name": "Side plate", "kit": "frame", "t": 4.0, "color": "#8796ab",
            "rings": [[[u, v], ...], [hole ...], ...],
            "instances": [{"side": "R", "m": [16 numbers, column-major 4x4]}, {"side": "L", "m": [...]}]}]}
```
To render a part:
1. Extrude `rings[0]` (outer) minus `rings[1:]` (holes) to thickness `t`, centred on w = 0. The extrusion runs along the part's local w axis.
2. Apply each instance matrix. A three.js `Matrix4().fromArray(m)` takes it directly.

`kit` tells the viewer which parts to show for the selected caster kit, and which are options (`SEAT`, `BP`).
