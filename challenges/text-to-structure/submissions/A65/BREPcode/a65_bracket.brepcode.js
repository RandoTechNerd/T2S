// NASA Text-to-Structure challenge, case A65 (dataset v0.56). Units mm, challenge frame.
// Plate above: z = 0 .. +10.  Component below: top face at z = -17.526.
// A thin-walled closed box (torsion + bending) between two fixed bosses and a load block.
// Paste into BREPcode (brepcode.com). Every const below is a slider.
const GAP = 17.526;          // space between the plate and the component
const R = 5.5;               // corner radius of the outline round each fastener
const WALL = 1.5;            // side wall thickness
const SKIN = 3.7;            // top and bottom skin thickness
const LOAD_T = 14;           // block height under the load screws (heads sit on top)
const BULK = 4.3;            // from the load screw line back to the box's end wall
const X0 = -306;             // where the top starts to ramp down toward the load block
const DRAIN_D = 3;           // powder-out holes through both side walls, at mid height
const DRAIN_X = -300;
const FIX_D = 2.845;         // #4-40 threaded holes (nominal, per the challenge rules)
const LOAD_D = 3.264;        // #4 normal-fit clearance holes

const P1 = [-322.351, 49.122], P2 = [-311.285, 60.188];   // fixed, threaded, from the plate
const L1 = [-283.997, 35.535], L2 = [-283.997, 46.914];   // load, clearance, into the component
const XB = L1[0] - BULK;     // end of the ramp: right of it the load block
const DROP = GAP - LOAD_T;
const RAMP = Math.atan2(DROP, XB - X0) * 180 / Math.PI;

const post = ([x, y], r, z0, h) => translate([x, y, z0], cylinder({ r, h }));
const hole = ([x, y], d) => translate([x, y, -GAP - 1], cylinder({ d, h: GAP + 2 }));
const outline = (r, z0, h) => hull({ exact: true }, post(P1, r, z0, h), post(P2, r, z0, h), post(L1, r, z0, h), post(L2, r, z0, h));
// everything above the top surface (flat, then the ramp, then the load block's seat), lowered by dz
const above = (dz) => union(
  intersection(translate([X0, 0, -dz], rotate([0, RAMP, 0], cube([60, 100, 30]))), translate([X0 - 1, 0, -GAP], cube([XB - X0 + 1, 100, 60]))),
  translate([XB, 0, -DROP - dz], cube([40, 100, 30])),
);

const blank = difference(outline(R, -GAP, GAP), above(0));
const hollow = difference(
  intersection(outline(R - WALL, -GAP + SKIN, GAP - 2 * SKIN), translate([-400, 0, -GAP], cube([400 + XB - WALL, 100, GAP]))),
  above(SKIN),
  post(P1, R - WALL + 0.4, -GAP, GAP), post(P2, R - WALL + 0.4, -GAP, GAP),
);
const drain = translate([DRAIN_X, 20, -GAP / 2], rotate([-90, 0, 0], cylinder({ d: DRAIN_D, h: 60 })));
const bracket = difference(blank, hollow, drain, hole(P1, FIX_D), hole(P2, FIX_D), hole(L1, LOAD_D), hole(L2, LOAD_D));

// The neighbours, cropped to the corner the bracket lives in (reference only, from obstacles.step)
const plate = translate([-329.505, 22, 0], cube([62, 47.22, 10]));
const component = translate([-288.265, 22, -52], cube([20.76, 29.181, 52 - GAP]));

return assembly({
  bracket: { shape: bracket, color: "#c9d1d9", material: "Aluminum 6061-T6 (LPBF A6061-RAM2, T6)" },
  plate: { shape: plate, color: "#4f6f96", buy: "reference: mounting plate", explode: [0, 0, 26] },
  component: { shape: component, color: "#c98a2b", buy: "reference: 2 kg component", explode: [0, 0, -14] },
});
