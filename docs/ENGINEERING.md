# Engineering basis

This file records what has been checked, how, and with what result. Anything not listed here has not been checked.

## 1. Structure

The frame is two side plates tied by a rear torsion box (two cross plates and two caps) and a front cross plate under the seat edge. Each side plate carries:

- the seat rail;
- a 3 × 4 axle grid;
- the back-post ear;
- a knee hoop the user can grab;
- two slotted uprights for the caster arm;
- a paddle at the bottom that takes the footplate.

The seat ledges carry a sling or a bolt-on pan. Nothing structural crosses behind the user's back above the seat.

Main design decisions:

- **Rear torsion box.** A sling seat gives no torsional stiffness. Without the box, one caster dropping into a hole twisted the frame about 23 mm in an earlier revision; with it, about 8.6 mm. An X-brace at axle height did not help.
- **Front cross plate right behind the arm's rear slot.** A side load on a caster arm puts a twisting moment into the side plate. The rear arm bolts sit 17 mm from the front cross plate, which takes that moment in-plane.
- **Offroad bumper bar.** With two separate arms reaching 370 mm forward, a 500 N side hit on one caster bent the side plate to 494 MPa, which is past yield. A closed box arm only reduced that to 386 MPa and was heavier. Joining the arm tips with a channel-section bar turns the moment into in-plane forces in both side plates: 171 MPa.
- **Footplate rib.** Held only at its sides, the bare 4 mm footplate spans 420 mm and sagged 7.0 mm under 1000 N. A 20 mm rib under its front edge reduced that to 3.9 mm.

## 2. Strength model

**Method**
- Shell finite-element model of every plate at its mid-surface, solved in OpenSees with 6 mm triangular shell elements.
- Steel: S235 (yield 235 MPa), linear-elastic.
- User: 100 kg.
- Sling seat by default. The sling load is applied as vertical load plus an inward pull on the ledges (1.67 × the vertical).
- The caster load enters through a rigid ring at both barrel holes. The four arm bolts on each side are rigid links to the side plate. The axle is a beam through both side plates.
- Peaks within 2.5 plate thicknesses of a joint end, bolt hole or axle hole are excluded from the reported values. Those spots still exist in the real frame; they are where fatigue cracks would start.

**Load cases** (static screens chosen during design; they are not ISO 7176-8 test loads)

| Case | Load |
|---|---|
| 4 g drop | Seated user, 4 × body weight, reacted at the wheels and casters |
| 2 g, one caster in a hole | 2 × body weight with one caster unsupported (twist case) |
| Side strike | 600 N sideways at the rear tyre |
| Footrest | 1000 N down on the footplate |
| Caster bump | 1000 N rearward at the caster contact |
| Caster side hit | 500 N sideways at the caster contact |
| Backrest push | 1000 N rearward on the back |

**Results.** Final runs for the rev D geometry:

| Build | Worst case | Peak stress | Safety factor on yield |
|---|---|---|---|
| Everyday arm, 6 in caster, sling seat | Caster side hit (arm base plate) | 171 MPa | 1.37 |
| Offroad frame, 8 in caster, sling seat | Caster side hit (side plate) | 171 MPa | 1.37 |
| Everyday arm, steel seat pan option | 4 g drop (edge of the pan's bolted lap) | 206 MPa | 1.14 |

Every case in the sling builds peaked at 171 MPa or less.

Per-case values for the everyday build. Rows marked † come from the run just before the footplate rib was added; the rib does not carry those loads.

| Case | Peak (part) | Deflection |
|---|---|---|
| 4 g drop † | 150 MPa (seat ledge) | 4.4 mm |
| 2 g, one caster in a hole † | 132 MPa (arm top plate) | 8.6 mm front-corner drop |
| Side strike † | 166 MPa (side plate, at the axle) | — |
| Footrest 1000 N | 134 MPa (footplate) | 3.9 mm |
| Caster bump † | 103 MPa (side plate) | — |
| Caster side hit | 171 MPa (arm base plate) | — |

Offroad build, final run:

| Case | Peak (part) | Deflection |
|---|---|---|
| Caster side hit | 171 MPa (side plate) | 7.4 mm |
| Caster bump | 77 MPa (U plate) | 0.7 mm |
| Backrest 1000 N | 79 MPa (back post) | 1.6 mm |

**Geometry differences between the analysed model and this repository** (the solver scripts are not yet published here):

1. The lightening pattern of the front cross plate (`FX`) is a reconstruction. It is 2.30 kg here against 2.67 kg analysed. In the analysis its peak was about 115 MPa, so the margin should hold, but this has not been re-run.
2. The offroad arm strips are 54 mm wide here, not 44 mm, so the outer web's slots sit inside the plate edge instead of breaking through it. The change adds material.

Re-run the strength model before relying on either part.

**Not covered:**
- fatigue;
- welds (assumed full strength);
- buckling;
- impact;
- any plate thickness other than 4 mm;
- any seat size other than 420 × 420 mm;
- users over 100 kg.

## 3. Stability

These are static, rigid-body calculations on level ground (`checks.stability`), not a test. Assumptions:

- Combined user + chair centre of mass at (rear seat height + 120 mm) above the floor.
- Fore-aft position of the centre of mass: 0.43 × seat depth ahead of the backrest when sitting upright, +120 mm when leaning forward, +200 mm when reaching.
- Real users vary by ±50 mm or more.

Default configuration (420 seat, axle at the 70 mm hole):

| | Everyday, 6 in | Everyday, 4 in | Offroad, 8 in |
|---|---|---|---|
| Side tip, reaching forward | 26.3° | 26.3° | 25.7° |
| Forward margin when reaching | 4.5° | 5.5° | 33.1° |
| Weight on casters, sitting | 31 % | 30 % | 16 % |
| Wheelbase, axle to caster contact | 355 mm | 365 mm | 675 mm |

Rear tip angle, sitting, by axle hole: 16.9° (10 mm), 14.1° (40), 11.2° (70), 8.2° (100). Moving the axle forward makes pushing and wheelies easier and the chair tippier backwards. Fit anti-tips for new users.

The everyday caster sits beside the heel (stem 50 mm behind the footplate's rear edge), so the forward margin is small when the user reaches far forward. The validator rejects a configuration whose forward margin is ≤ 0° and warns below 3°.

## 4. Clearances checked for every configuration

| Check | Limit |
|---|---|
| Everyday caster swing to rear tyre, for each axle hole column | ≥ 8 mm. The chosen hole failing is an error; other failing holes are reported as unusable. |
| Offroad caster swing to footplate and paddle | ≥ 5 mm |
| Arm bolts inside the slots | lower bolt ≥ 165 mm, upper bolt ≤ 340 mm |
| Offroad frame above the footplate pins | bottom ≥ highest row + 15 mm |
| Footplate tab zone after the caster cut-out | ≥ 40 mm |
| Part-to-part clash | Sampled on a 4 mm grid, three layers through each plate: zero overlaps allowed |
| Every slot inside its part's body | Slots may not break an edge |

The caster swing envelope is modelled from wheel diameter, trail and crown height. A 6 in everyday caster clears the tyre by about 20 mm with the axle in its most forward hole.

## 5. Parameter sweep

`tests/test_generator.py` and the sweep in `tools/` (re-run with `python tools/sweep.py`) build each parameter across its range with the others at default, for both kits. The ranges in [PARAMETERS.md](PARAMETERS.md) are the ones that passed. The validator rejects combinations that fail a rule, with a message naming the rule.
