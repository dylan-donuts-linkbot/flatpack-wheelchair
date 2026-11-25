# Safety

**This is an untested prototype design. It is not a medical device, it is not certified to any standard, and it comes with no warranty.** A wheelchair failure can cause serious injury. If you build one, you do so at your own risk.

## What has been done
- A shell finite-element model of the 4 mm, 420 mm seat configuration under seven static load cases with a 100 kg user (see [docs/ENGINEERING.md](docs/ENGINEERING.md)).
- Static stability calculations on level ground with assumed centre-of-mass positions.
- Automated geometric checks for every generated configuration: part clashes, caster-to-tyre and caster-to-footplate clearance, bolt positions in their slots, and cut-profile sanity.

## What has not been done
- No prototype has been built, ridden or tested.
- No fatigue analysis. Wheelchair frames usually fail in fatigue, at welds, after many kerb drops. The model leaves out weld toes and joint ends, and that is exactly where cracks start.
- No dynamic, impact or tip testing.
- No testing to ISO 7176-8 (static, impact and fatigue strength), ISO 7176-1/2 (stability) or any other part of ISO 7176.
- Only the default seat size, 4 mm plate, 6 in everyday casters and 8 in offroad casters have a strength analysis. Every other parameter value is geometry-checked only.

## Before anyone sits in it
1. Have a qualified welder do the welds, or inspect them: full penetration at every tab, no undercut, no cracks.
2. Test the frame without a person: hang 1.5× the user's mass on the seat, load the footplate and back, and drop it off a 50 mm kerb onto a hard floor repeatedly. Inspect every weld afterwards.
3. Fit anti-tip bars until the user and a clinician are confident in the rear stability, especially with the axle in the forward holes.
4. Have a wheelchair seating professional (OT/PT or trained wheelchair service provider) check the fit, cushion and posture. The WHO *Guidelines on the provision of manual wheelchairs in less resourced settings* describe the service steps.
5. Inspect the welds, axle and caster arm bolts every month.

## Hard limits
- User mass: the analysis used 100 kg. Do not exceed it without a new analysis.
- Plate: only 4 mm mild steel (yield ≥ 235 MPa) is analysed. Thinner plate is lighter and weaker.
- Never use a hardware-store plate caster in place of a wheelchair fork caster. The arm is designed around a barrel and stem bearings.
