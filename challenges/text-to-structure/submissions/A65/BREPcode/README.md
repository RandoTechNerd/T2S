# A65: BREPcode: RandoTechNerd

Text-to-Structure Design Challenge, case A65, dataset v0.56. Self-checked, not yet verified by NASA.

| | Result | Requirement |
| :--- | :--- | :--- |
| Mass | 31.19 g (0.03119 kg) | minimize |
| First natural frequency | 105.6 Hz | at least 100 Hz |
| Max von Mises, load x / y / z | 11.8 / 14.3 / 12.6 MPa | under 184 MPa (276 / 1.5) |

## The design

A thin-walled closed box between the two fixed fasteners and the two load fasteners: 3.7 mm top and bottom skins, 1.5 mm side walls, solid bosses at the fixed holes and a solid block under the load screws. The top ramps from the plate down to the screw seats so the skin runs straight into the load block.

Why a box: the 2 kg component hangs about 100 mm away from two #4 screws that are 11 mm apart, so the bracket sees bending and twist at the same time. Steps on the way, all checked the same way:

| Version | Mass | First mode |
| :--- | :--- | :--- |
| Solid block | 39.7 g | 93 Hz (fails) |
| Open webs between four bosses | 18.8 g | 54 Hz (fails, twists) |
| Closed box, stepped top | 23.3 g | 79 Hz (fails) |
| Closed box, ramped top, thicker skins (this entry) | 31.2 g | 105.6 Hz |

## Must-have compliance

- M1 Strength: peak 14.3 MPa x 1.5 = 21.5 MPa, under 276 MPa yield, all three load cases.
- M2 Frequency: 105.6 Hz against a 100 Hz floor (5.6 % margin).
- M3 Mass: no limit in this case.
- M4 Keep-outs: the part fills the 17.526 mm gap between the plate (z = 0) and the component (z = -17.526) and touches both without entering. Checked by intersecting it with both in BREPcode: no overlap.
- M5 Interfaces: CF1, CF2, ML1, ML2 all connected.
- M6 Material: analysed with the case's Aluminum 6061-T6 values. See the manufacturing note below.
- M7 Manufacturable: laser powder bed fusion. The closed cavity cannot be milled.
- M8 Installable: fixed holes are #4-40 threaded through 17.5 mm of boss (6.2 D). Load holes are plain clearance holes with a flat seat 4.3 mm wide round each one and open space straight above. Order: screw the bracket to the component first (heads clear the plate by 0.7 mm), then bolt through the plate.

## Manufacturing note (please read before verifying M6 / M7)

Wrought 6061 does not print well. The intended route is a printable 6061 powder such as A6061-RAM2, T6 heat treated, whose published yield (about 260 to 300 MPa) and modulus (about 76 GPa) are at or above the case values. If that does not count as "the material given", this entry fails M6 and I would like to know. Print corner-down so every inside face is 45 degrees or steeper and needs no support. Two 3 mm holes through the side walls at mid height let the powder out. Drill and tap the four fastener holes after printing.

## Modeling assumptions

- gmsh 4.12 second-order tets (198,387 nodes, 132,358 elements), 0.40 mm at the fixed holes (0.14 D), 1.6 mm elsewhere. CalculiX 2.21.
- Fixed: all nodes on the cylindrical faces of CF1 and CF2, all three translations.
- Load: 2 kg at the given CG, tied to the ML1 and ML2 hole faces by an RBE3 written as explicit equations (mean motion plus least-squares rotation, no added stiffness). Node weights are area-consistent: mid-side nodes carry A/3, corner nodes 0.
- Statics: three cases, 2 g on the component and on the bracket's own mass. Stress within 0.15 D of a fixed hole face is excluded.
- Modal: same supports, same RBE3, point mass included. 105.7 Hz from the eigen solve on a 54k-node mesh; 105.6 Hz on the fine mesh from the 3 x 3 flexibility of the CG (the two methods agree to 0.1 Hz where both were run). Second mode 116 Hz.
- One thing worth knowing: with equal weights on every node of the quadratic faces instead of area weights, the same load produces stress spikes at the load-hole corners (282 MPa on a solid block). Frequency is unaffected. If the verification uses equal weights, the stress result will differ from mine.

## How it was made

Method category: human in the loop. An AI agent (Claude) wrote and edited the parametric model in BREPcode through its MCP bridge and ran each check; RandoTechNerd set the task. Eight design versions, about two hours end to end including building the analysis script. No topology optimizer.

Extra credit claimed: editable CAD (a65_bracket.brepcode.js, every dimension a named parameter; paste it into brepcode.com).

## Files

- design.step: the bracket, millimetres, challenge frame. Exported from BREPcode's exact kernel, then translated back from the print bed to the fastener locations.
- a65_bracket.brepcode.js: parametric source.
- check_fea.py: the analysis script (gmsh + CalculiX).
- a65_bracket_hero.png, a65_bracket_cutaway.png, a65_bracket_in_place_exploded.png
