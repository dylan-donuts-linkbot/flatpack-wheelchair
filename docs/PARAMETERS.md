# Parameters

Generated from `flatpack_wheelchair/params.py` by `tools/make_docs.py`. Do not edit by hand.

Range vocabulary:

- **Range**: the values the geometry has been swept across. Every value in it builds, has no part clashes and passes the clearance checks with the other parameters at their defaults. Combinations can still fail a rule; the validator says which.
- **Refused outside**: hard limits. The generator returns an error.
- **Strength-checked at**: the only values where the finite-element model was run. Anything else is geometry-checked only (see [ENGINEERING.md](ENGINEERING.md)).

## Fit to the user

| id | Label | Unit | Default | Range | Strength-checked at |
|---|---|---|---|---|---|
| `seat_width` | Seat width | mm | 420 | 340–500 | 420 |
| `seat_depth` | Seat depth | mm | 420 | 380–480 (refused outside 360–480) | 420 |
| `seat_height_front` | Seat height, front | mm | 490 | 440–540 | 490 |
| `seat_height_rear` | Seat height, rear | mm | 440 | 400–490 | 440 |
| `back_height` | Back post length above the seat | mm | 360 | 280–460 | 360 |
| `recline_default` | Back angle hole used for the drawings | deg from vertical | 10 | 4, 10, 16 | 10 |
| `footplate_heights` | Footplate height rows | mm above floor | [75, 100, 125, 150] | 1–4 values, each 70–160 | [75, 100, 125, 150] |
| `footplate_row` | Footplate row fitted | index | 1 | 0–3 | — |

**`seat_width`** — Clear width between the two side plates. Measure hip width seated, add 0–25 mm for clothing. Too wide makes the pushrims hard to reach; too narrow causes pressure on the hips. *Tolerance:* ±2 mm as built (set by laser-cut cross plates).

**`seat_depth`** — Backrest plane to front edge of the seat. Measure from the back of the buttocks to the back of the knee, subtract 25–50 mm so the seat edge doesn't press behind the knee. The knee hoop, caster arm slots and footplate all move with this value. *Tolerance:* ±2 mm.

**`seat_height_front`** — Floor to top of the seat rail at the front edge, before cushion. Must clear the knees under a table/desk once a cushion is added. *Tolerance:* ±5 mm (depends on caster and axle choices; fine-tuned with the arm slots).

**`seat_height_rear`** — Floor to top of the seat rail at the backrest, with the axle in its middle row. Front minus rear is the seat 'dump' (rake); 30–60 mm is typical for active users. *Tolerance:* ±5 mm; the axle row adds ±30 mm after building.

**`back_height`** — Lower backs free the shoulder blades for pushing; higher backs give more trunk support. *Tolerance:* ±2 mm; the post also has 3 height holes 25 mm apart.

**`recline_default`** — The side plate always gets all three recline holes (about 87°, 93° and 99° seat-to-back). This only sets how the back is drawn and which hole the documentation assumes.

**`footplate_heights`** — Heights (top of footplate) of the slot rows cut in the paddles. Seat-to-footplate distance = front seat height − row height − cushion compression. Ground clearance under the footplate is the row height minus about 30 mm (plate + rib). *Tolerance:* Rows must be ≥ 20 mm apart.

**`footplate_row`** — Which row the footplate is drawn in (0 = lowest). Changeable after building with no tools.

## Wheels and casters

| id | Label | Unit | Default | Range | Strength-checked at |
|---|---|---|---|---|---|
| `rear_wheel_diameter` | Rear wheel outside diameter | mm | 610 | 559 (22 in), 610 (24 in), 635 (25 in), 660 (26 in) | 610 |
| `rear_axle_fore_aft` | Rear axle hole, fore-aft | mm ahead of the backrest | 70 | 10, 40, 70, 100 | 70 |
| `rear_axle_row` | Rear axle hole, row | mm from middle row | 0 | -30, 0, 30 | 0 |
| `axle_diameter` | Axle rod diameter | mm | 15.9 | 15.9 (5/8 in) | — |
| `caster_kit` | Caster kit |  | everyday | everyday, offroad | everyday, offroad |
| `caster_size` | Caster wheel size | in | 6 | 4, 5, 6, 8 | 6 with everyday, 8 with offroad |
| `caster_crown_measured` | Measured fork crown height | mm | None | 115–260 (refused outside 90–270) | — |
| `caster_trail_measured` | Measured caster trail | mm | None | 20–55 (refused outside 10–90) | — |
| `caster_outboard` | Caster stem outboard of the side plate | mm | 66 | 55–90 | 66 |
| `caster_arm_shift` | Caster arm shift in the slots | mm | 0 | -30–30 (refused outside -60–80) | — |
| `barrel_od` | Caster barrel outside diameter | mm | 38 | 30–48 | — |
| `barrel_length` | Caster barrel length | mm | 64 | 45–90 | — |

**`rear_wheel_diameter`** — Tyre outside diameter. Sets the axle height. 24 in (610) is the default.

**`rear_axle_fore_aft`** — Assembly setting (all 12 holes are always cut). Forward = easier to push and wheelie, less stable backwards. Start new users at 10 or 40. Some holes are blocked by the caster swing for small seat depths: the report lists usable holes.

**`rear_axle_row`** — Assembly setting. +30 (upper hole) lowers the rear of the seat by 30 mm, −30 raises it. Shift the caster arms by the same amount to keep the seat rake.

**`axle_diameter`** — Threaded-rod axle through both side plates. Only 5/8 in is supported; the hole is cut at 16.6 mm.

**`caster_kit`** — Everyday: caster beside the heel, compact. Offroad: casters ahead of the toes joined by a bumper bar; longer wheelbase, rolls over more. Both kits bolt to the same slots, so a builder can cut both.

**`caster_size`** — Standard wheelchair fork caster. Smaller rolls easier and turns tighter indoors; larger rolls over gaps and grass. *Depends on:* everyday allows 4, 5, 6; offroad allows 6, 8.

**`caster_crown_measured`** — Floor to the top of the fork crown (where the barrel sits), measured on the actual fork. Leave empty to use the estimate for the chosen size (4 in 125, 5 in 150, 6 in 175, 8 in 228 — estimates, not measurements).

**`caster_trail_measured`** — Horizontal distance from the stem axis to the wheel axle. Leave empty for the estimate (35/40/45/55 mm).

**`caster_outboard`** — Puts the caster outside the frame footprint (66 mm ≈ 2.6 in). More outboard is more stable sideways but wider.

**`caster_arm_shift`** — Moves both arms up (+) or down (−) in the slots from the nominal position for the caster. Use it to level the seat after changing the rear axle row (+30 for the top row, −30 for the bottom row) or to match a measured fork. Assembly setting only — the slots are cut the same.

**`barrel_od`** — Tube that holds the fork stem bearings. Pick it after buying the fork: bearing outside diameters differ by brand.

**`barrel_length`** — Usually the fork stem length minus room for the nut. Also sets the arm's depth.

## Fabrication

| id | Label | Unit | Default | Range | Strength-checked at |
|---|---|---|---|---|---|
| `plate_thickness` | Plate thickness | mm | 4.0 | 3.0 (3 mm), 3.4 (10 ga (3.4 mm)), 4.0 (4 mm), 4.76 (3/16 in (4.76 mm)) | 4.0 |
| `slot_clearance` | Slot clearance (total) | mm | 0.3 | 0.1–1.5 | — |
| `footplate_rib` | Footplate rib depth | mm | 20 | 0–35 | — |

**`plate_thickness`** — One thickness for every part. Only 4 mm has a strength analysis. Thinner plate is lighter but has NOT been checked and will be weaker; 3/16 in is the nearest common US size and is heavier.

**`slot_clearance`** — Slot width minus plate thickness. Fiber laser / waterjet 0.3; plasma 0.8. Too tight and tabs won't seat; too loose and the frame won't self-square.

**`footplate_rib`** — Rib welded under the footplate. 0 removes it (the bare plate sags about 3× more under a foot load).

## User

| id | Label | Unit | Default | Range | Strength-checked at |
|---|---|---|---|---|---|
| `user_mass` | User body mass | kg | 100 | 30–100 (refused outside 20–140) | 100 |

**`user_mass`** — Not used for geometry. The strength model used 100 kg. Above 100 kg the design is outside its checked range.

## Combination rules

These are checked after the single-value ranges. Breaking one is an error unless noted.

- **caster_kit_size**: Everyday kit: caster_size 4, 5 or 6. Offroad kit: caster_size 6 or 8.
- **seat_rake**: seat_height_front − seat_height_rear must be between 0 and 80 mm.
- **axle_below_rail**: seat_height_rear must be at least (rear_wheel_diameter / 2 + 90) mm so the 3×4 axle grid fits under the seat rail.
- **arm_in_slots**: Both caster arm bolt pairs must land inside the slots (165–340 mm above the floor): crown height + caster_arm_shift + 50 ≥ 165 and + 80 ≤ 340.
- **tyre_clearance**: The everyday caster's swing must clear the rear tyre by ≥ 8 mm with the axle in the chosen fore-aft hole. Holes that fail are reported as unusable (warning); the chosen hole failing is an error.
- **offroad_height**: The offroad frame's bottom must sit ≥ 15 mm above the highest footplate row (crown height + caster_arm_shift − 2 ≥ highest row + 15), or it hits the footplate pins.
- **footplate_clearance**: The offroad caster's swing must clear the footplate and paddle by ≥ 5 mm.
- **footplate_tabs**: The footplate must keep ≥ 40 mm of tab length on each side after its rear corners are cut for the everyday caster.
- **forward_stability**: With the user reaching forward, the centre of mass must stay behind the caster contact (forward margin > 0°).

## Fixed by the design

Not adjustable in this revision:

- `axle_positions_fore_aft_mm`: [10, 40, 70, 100]
- `axle_positions_vertical_mm`: [-30, 0, 30]
- `recline_options_deg_from_vertical`: [4, 10, 16]
- `bolt_hole_mm`: 8.5
- `arm_slot_z_mm`: [165, 340]
- `material`: Hot-rolled mild steel, S235JR / ASTM A36 / A1011 SS Gr 36 or equivalent (yield ≥ 235 MPa)
