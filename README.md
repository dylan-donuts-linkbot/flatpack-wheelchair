# Flat-pack plate wheelchair frame (rev D)

An open-source, parametric manual wheelchair frame cut from flat steel plate. Every part is a 2D profile for laser or waterjet cutting. The parts lock together with tab-and-slot joints, so the frame squares itself before welding, and it is welded with a stick (MMA) welder. The caster arms, footplate and back bolt on.

The design aims at an **active, self-propelled user**: a rigid frame, adjustable rear axle position, casters set outside the frame footprint, knee grab handles, and no frame bar behind the user's back. It is meant for places where a well-fitted active wheelchair is out of reach, but a laser-cutting service and a stick welder are not.

> **Status: prototype design. Not tested. Not a medical device.** The frame has been checked with a shell finite-element model and static stability calculations only. Nobody has built or ridden one yet. Read [SAFETY.md](SAFETY.md) before cutting steel.

![Side view of the default configuration](examples/adult-420-everyday/side.svg)

## What it is

| | Default (adult, 420 mm seat) |
|---|---|
| Frame mass, steel only | 19.1 kg with the everyday caster arms; 22.7 kg with the offroad caster frame |
| Material | 4 mm hot-rolled mild steel (S235 / A36 class) |
| Parts | 12 profiles (16 pieces) for the frame, plus 3 profiles (6 pieces) for the everyday caster kit or 5 profiles (7 pieces) for the offroad kit |
| Plate | Fits on one 2500 × 1250 mm sheet with both caster kits (about 1.46 m of the sheet length) |
| Rear wheels | 24 in, on a 5/8 in threaded-rod axle through 12 holes (4 fore-aft × 3 heights) |
| Casters | Standard wheelchair fork casters, 4–8 in, in a steel barrel on a bolt-on arm |
| Seat and back | Sling or bolt-on pan, both supported |

### Caster kits
Both kits bolt to the same two vertical slots in each side plate, so a builder can cut both and swap them with eight bolts.

- **Everyday arm** (4, 5 or 6 in casters): the caster stem sits beside the heel, 66 mm outside the side plate.
- **Offroad frame** (6 or 8 in casters): the two arms are joined by a bumper bar ahead of the toes. That gives a long wheelbase for kerbs, grass and gravel. The bar is structural: it shares a side hit on one caster between both side plates.

## Using the generator

```bash
pip install -r requirements.txt
python -m flatpack_wheelchair schema > my_schema.json                 # every parameter, range and rule
python -m flatpack_wheelchair validate presets/adult-420-offroad.json  # check a parameter set
python -m flatpack_wheelchair generate presets/adult-420-everyday.json out/
python -m flatpack_wheelchair generate - out/ --both-kits             # defaults, cut both caster kits
```

From Python (this is what a website backend calls):

```python
from flatpack_wheelchair.api import validate, generate
report = validate({"seat_width": 400, "seat_depth": 440, "caster_kit": "offroad", "caster_size": 8})
if report["ok"]:
    generate({"seat_width": 400, "seat_depth": 440, "caster_kit": "offroad", "caster_size": 8}, "out/")
```

`validate` never raises on bad input. It returns `ok`, a `status`, `errors`, `warnings` and computed `info` (mass, clearances, stability, width, seat-to-footplate distance). `generate` refuses to write files unless validation passes. The status is one of:

| status | meaning |
|---|---|
| `analysed configuration` | Every parameter is at a value the finite-element model was run at. |
| `geometry-checked only` | Builds cleanly and passes every geometric and stability check, but the strength model has not been run at these values. |
| `error` | Something is out of range, a rule is broken, or parts collide. The messages say what. |

Outputs are described in [docs/OUTPUTS.md](docs/OUTPUTS.md): one DXF per part, a nested sheet DXF, BOM (CSV), report (JSON), a 3D model as JSON and STL, and SVG previews.

## Documentation

| File | For |
|---|---|
| [docs/PARAMETERS.md](docs/PARAMETERS.md) | Every user parameter: meaning, unit, default, range, tolerance, rules. Generated from the code. |
| [parameters.schema.json](parameters.schema.json) | The same, machine-readable, for a website or an AI assistant. |
| [docs/AI_CONTEXT.md](docs/AI_CONTEXT.md) | Guidance for an AI assistant helping someone choose parameters. |
| [docs/ENGINEERING.md](docs/ENGINEERING.md) | Load cases, results, stability, what has and hasn't been checked. |
| [docs/BUILD.md](docs/BUILD.md) | Material, cutting, tolerances, assembly and welding, hardware. |
| [docs/OUTPUTS.md](docs/OUTPUTS.md) | File formats and conventions. |
| [docs/DESIGN_HISTORY.md](docs/DESIGN_HISTORY.md) | How the design got here, and why. |
| [SAFETY.md](SAFETY.md) | Read this first. |

## Repository layout

```
flatpack_wheelchair/   generator package
  params.py            parameter schema, ranges and combination rules (single source of truth)
  design.py            the rev D frame geometry
  core.py              plate-part and tab-and-slot joint kernel
  back.py              back posts, flanges, crossbar
  checks.py            clearance, stability, part-sanity and 3D clash checks
  export.py            DXF, nest, BOM, model JSON, STL, SVG writers
  nest.py              sheet nesting
  api.py               validate() / generate()
presets/               example parameter sets
examples/              generated output for the default everyday configuration
tools/make_docs.py     regenerates parameters.schema.json and docs/PARAMETERS.md
tests/                 pytest suite
```

## Licence

Code is under the [MIT licence](LICENSE). Drawings, documentation and generated files are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both carry **no warranty**; see [SAFETY.md](SAFETY.md).
