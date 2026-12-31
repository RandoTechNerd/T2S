// NASA Text-to-Structure challenge, case A66 (dataset v0.56). Units mm, challenge frame.
// Same plate and component as A65, opposite corner: the load screws sit on the -x side of the
// fixed ones, so the A65 model is built mirrored (x -> -x) and flipped back at the end.
const GAP = 17.526;          // space between the plate and the component
const R = 5.5;               // corner radius of the outline round each fastener
const WALL = 1.2;            // side wall thickness
const SKIN = 2.1;            // top and bottom skin thickness
const LOAD_T = 14;           // block height under the load screws (heads sit on top)
const BULK = 4.3;            // from the load screw line back to the box's end wall
const X0 = 164.2;            // (mirrored) where the top starts to ramp down toward the load block
const DRAIN_D = 3;           // powder-out holes through one side wall, at mid height
const FIX_D = 2.845;         // #4-40 threaded holes (nominal, per the challenge rules)
const LOAD_D = 3.264;        // #4 normal-fit clearance holes

// mirrored coordinates: [-x, y]
const P1 = [149.631, 49.122], P2 = [160.697, 60.188];   // fixed, threaded, from the plate
const L1 = [171.882, 35.535], L2 = [171.882, 46.914];   // load, clearance, into the component
const XB = L1[0] - BULK;     // end of the ramp: right of it the load block
const DROP = GAP - LOAD_T;
const RAMP = Math.atan2(DROP, XB - X0) * 180 / Math.PI;

const post = ([x, y], r, z0, h) => translate([x, y, z0], cylinder({ r, h }));
const hole = ([x, y], d) => translate([x, y, -GAP - 1], cylinder({ d, h: GAP + 2 }));
const outline = (r, z0, h) => hull({ exact: true }, post(P1, r, z0, h), post(P2, r, z0, h), post(L1, r, z0, h), post(L2, r, z0, h));
const above = (dz) => union(
  intersection(translate([X0, 0, -dz], rotate([0, RAMP, 0], cube([60, 100, 30]))), translate([X0 - 1, 0, -GAP], cube([XB - X0 + 1, 100, 60]))),
  translate([XB, 0, -DROP - dz], cube([40, 100, 30])),
);

const blank = difference(outline(R, -GAP, GAP), above(0));
const hollow = difference(
  intersection(outline(R - WALL, -GAP + SKIN, GAP - 2 * SKIN), translate([0, 0, -GAP], cube([XB - WALL, 100, GAP]))),
  above(SKIN),
  post(P1, R - WALL + 0.4, -GAP, GAP), post(P2, R - WALL + 0.4, -GAP, GAP),
);
const drainAt = (x) => translate([x, 20, -GAP / 2], rotate([-90, 0, 0], cylinder({ d: DRAIN_D, h: 22 })));
const mirrored = difference(blank, hollow, drainAt(157.5), drainAt(164), hole(P1, FIX_D), hole(P2, FIX_D), hole(L1, LOAD_D), hole(L2, LOAD_D));
const bracket = mirror([1, 0, 0], mirrored);

return assembly({
  bracket: { shape: bracket, color: "#c9d1d9", material: "Aluminum 6061-T6 (LPBF A6061-RAM2, T6)" },
});
