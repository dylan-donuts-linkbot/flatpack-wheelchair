# Building it

Read [SAFETY.md](../SAFETY.md) first.

## Material
- Hot-rolled mild steel plate or sheet, yield ≥ 235 MPa. Grades that qualify: S235JR, ASTM A36, A1011 SS Gr 36, Q235B, SS400, IS 2062 E250.
- One thickness for every part. The strength analysis covers **4 mm** only. In the US, 3/16 in (4.76 mm) is the nearest common size; set `plate_thickness: 4.76` and regenerate so the slots fit.
- Clean off mill scale where you weld.

## Cutting
- Fiber laser or waterjet: `slot_clearance` 0.3 mm. Plasma: 0.8 mm. These are starting values. Cut one tab-and-slot test pair first and adjust.
- Each DXF holds one part. `x2` in the file name means cut two; left and right are the same profile, flipped.
- Cut inner contours (`CUT_INNER`) before the outer profile (`CUT_OUTER`). Don't cut the `LABEL` layer; etch or mark it if the machine can.
- Typical laser tolerance is ±0.1–0.2 mm. Ask your shop. Anything worse than ±0.3 mm needs a larger slot clearance.
- Deburr the tabs and slots. A tab that won't seat by hand pressure plus a soft mallet needs the slot clearance increased, not a bigger hammer.

## Hardware
| Item | Specification | Qty |
|---|---|---|
| Axle rod | 5/8 in cold-rolled round bar. Cut to the outside of both pushrims + 2 × 40 mm. Thread 5/8-11 for 40 mm at each end. | 1 |
| Axle nuts | 5/8-11 nylon-insert lock nuts + flat washers | 2 |
| Axle spacers | Washers or rings cut from plate drops, 16.6 mm bore, to fill the gap from side plate to hub (≈ 45 mm) | set |
| Rear wheels | Hubs that take a 5/8 in (16 mm) axle. Quick-release wheelchair hubs do **not** fit without adapters. | 2 |
| Casters | Standard wheelchair fork casters with stem bearings, size per `caster_size` | 2 |
| Caster barrels | Steel tube, OD = `barrel_od`, length = `barrel_length`, bored for the fork's stem bearings | 2 per kit |
| Caster arm bolts | M8 × 25 button head inside (next to the legs), washers, nylon-insert nuts outside | 8 |
| Back bolts | M8 + nyloc nuts: post pivot, recline, crossbar | 8 |
| Footplate pins | 5 mm clevis or R-clip pins | 4 |
| Seat and back | Sling (wrapped and screwed to the seat ledges and post flanges), or the optional pans bolted with M6 | — |

Buy the caster forks **before** cutting the arms. Stem bearings come in several sizes by brand. Measure the fork from the floor to the top of the crown, and the trail, and enter them as `caster_crown_measured` and `caster_trail_measured`.

## Assembly and welding
Part keys match the DXF names and `bom.csv`.

1. **Rear box.** Stand `RX` and `RX2` in the slots of the bottom cap `RXB`, then drop the top cap `RXT` onto their top tabs.
2. **Frame.** Lay one side plate `SP`, inside face up, on a flat table. Push in:
   - the rear box;
   - the front cross plate `FX`;
   - the seat ledge `SL` for that side.
   Fit the other `SL` onto `FX`. Lower the second `SP` on top.
3. **Square it.**
   - Slide the axle rod through the same hole in both side plates so the axle holes stay coaxial while welding.
   - Check the frame diagonals (within 2 mm) and that the side plates are parallel (within 1 mm over the seat depth).
   - Tack every tab.
4. **Weld.** E6013 2.5 mm rod, 70–90 A on 4 mm; or E7018 if you have a dry rod supply.
   - Use 30–40 mm stitches with about a 4 mm leg, alternating sides to limit distortion.
   - Wrap each weld around the joint end; joint ends are the highest-stress spots.
   - Recheck the diagonals between passes.
5. **Caster arm kit.**
   - Everyday: tabs of `AT` and `AL` into `AB`.
   - Offroad: tabs of `OT`/`OL` into `OB`, then `OO` and `OF` into `OT`/`OL`.
   - Push the barrel through both plates, square it to the plates (it must end up vertical when the seat is at its intended rake), tack and weld. Press in the bearings after welding.
6. **Footplate.** Weld the rib `FR` under `FP`. The footplate drops into the paddle slots at any row and is held by pins outside the side plates.
7. **Back.**
   - Weld each post flange `PF` to its post `PW`.
   - Bolt each post to the ear on its side plate: one pivot bolt, plus a recline bolt in one of three holes.
   - Bolt on the crossbar `BB`.
8. **Fit-up.**
   - Bolt the caster arms through the slots at the height for your caster (`info.arm_bolt_heights_mm` in the report). Adjust until the caster stem is vertical.
   - Fit the axle, spacers and wheels, then the seat and back.
9. **Finish.** Paint or powder-coat after a full weld inspection.

## Adjustments after building
| Setting | How |
|---|---|
| Rear axle fore-aft (10 / 40 / 70 / 100 mm) | Move the rod to another hole column; only use holes listed as usable in the report |
| Rear seat height (±30 mm) | Move the rod to another hole row; slide both caster arms the same amount to keep the seat rake |
| Back angle (≈ 87° / 93° / 99°) | Move the recline bolt; pull it to fold the back flat for transport |
| Back height (3 positions, 25 mm apart) | Move the post on its pivot holes |
| Footplate height | Lift it out, drop it into another row, refit the pins |
| Caster size or kit | Swap forks, or swap arm kits (8 bolts) and re-set the arm height |
