# Design history

- **Rev A.** Proved the method on a 4 mm box frame with bulkheads, seat joists and a plate caster box: one generator, tab-and-slot, stick welded. It was heavy and had hospital-style geometry.
- **Rev B.** Several concepts for an active, independent user. "Flat Weld" was chosen: two side plates, cross plates and a welded core.
- **Rev C.** Changes:
  - threaded-rod axle with a 3 × 4 hole grid;
  - casters outside the frame footprint, in line with the heel;
  - knee grab hoop;
  - no frame member behind the back above the seat (a pressure risk);
  - seat and back accept a sling or a pan;
  - rear torsion box for twist with a sling seat.
  The caster rail and footplate hangers were judged too complicated.
- **Rev D (this repository).** Changes:
  - The rail and hangers are replaced by a bolt-on triangular caster arm in vertical slots, so one arm fits several caster sizes.
  - Two kits: everyday (beside the heel) and offroad (ahead of the toes).
  - The offroad arms are joined by a bumper bar after the strength model showed a lone long arm yielding the side plate in a caster side hit.
  - Knock-down footplate on paddles with a stiffening rib.
  - The generator was made parametric for seat width and depth, seat heights, wheel size, caster choice, back height, footplate rows, plate thickness and cutting clearance. Every value is range-checked, and every configuration is clash- and clearance-checked.

## Open questions
- Camber: the straight rod gives 0°.
- Hubs: the rod suits 5/8 in bores, not quick-release wheelchair wheels.
- Offroad bumper bar vs a shorter offroad reach.
- Lighter build: 3 mm plate for the low-stress parts (cross plates, back hardware, offroad kit), mixed thickness, plywood pans. Each needs the strength model re-run.
- Publishing the finite-element solver scripts in this repository.
