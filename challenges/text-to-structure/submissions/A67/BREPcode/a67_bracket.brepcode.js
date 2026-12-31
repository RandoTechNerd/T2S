// NASA Text-to-Structure challenge, case A67 (dataset v0.56). Units mm, challenge frame.
// Same plate and component as A65, a third corner: here the load screws sit on the +y side of
// the fixed ones, so the A65 model is built with x and y swapped and swapped back at the end.
const GAP = 17.526;          // space between the plate and the component
const R = 5.5;               // corner radius of the outline round each fastener
const WALL = 3;              // side wall thickness
const SKIN = 3.3;            // top and bottom skin thickness
const DEEP = 28;             // depth of the box where it hangs beside the component (free space)
const BELLY = 14;            // length of the bottom ramp from the load block down to full depth
const LOAD_T = 14;           // block height under the load screws (heads sit on top)
const BULK = 4.3;            // from the load screw line back to the box's end wall
const X0 = -96;              // (swapped) where the top starts to ramp down toward the load block
const DRAIN_D = 3;           // powder-out holes through both side walls, at mid height
const DRAIN_X = -84;
const FIX_D = 2.845;         // #4-40 threaded holes (nominal, per the challenge rules)
const LOAD_D = 3.264;        // #4 normal-fit clearance holes

// swapped coordinates: [y, x]
const P1 = [-112.532, -160.697], P2 = [-101.467, -149.631];   // fixed, threaded, from the plate
const L1 = [-65.202, -183.261], L2 = [-65.202, -171.882];     // load, clearance, into the component
const XB = L1[0] - BULK;     // end of the ramp: right of it the load block
const DROP = GAP - LOAD_T;
const RAMP = Math.atan2(DROP, XB - X0) * 180 / Math.PI;

const post = ([x, y], r, z0, h) => translate([x, y, z0], cylinder({ r, h }));
const hole = ([x, y], d) => translate([x, y, -GAP], cylinder({ d, h: GAP + 1 }));   // 17.5 deep, also where the body is deeper
const outline = (r, z0, h) => hull({ exact: true }, post(P1, r, z0, h), post(P2, r, z0, h), post(L1, r, z0, h), post(L2, r, z0, h));
const above = (dz) => union(
  intersection(translate([X0, -250, -dz], rotate([0, RAMP, 0], cube([60, 200, 30]))), translate([X0 - 1, -250, -GAP], cube([XB - X0 + 1, 200, 60]))),
  translate([XB, -250, -DROP - dz], cube([40, 200, 30])),
);

// everything below the bottom ramp (from the load block's underside down to full depth), raised by dz
const BETA = Math.atan2(DEEP - GAP, BELLY) * 180 / Math.PI;
const below = (dz) => translate([XB, -250, -GAP + dz], rotate([0, -BETA, 0], translate([-60, 0, -30], cube([60, 200, 30]))));
const leftOf = (x) => translate([-400, -250, -DEEP - 1], cube([400 + x, 200, DEEP + 2]));

const blank = difference(
  union(intersection(outline(R, -DEEP, DEEP), leftOf(XB)), outline(R, -GAP, GAP)),
  above(0), below(0));
const hollow = difference(
  intersection(outline(R - WALL, -DEEP + SKIN, DEEP - 2 * SKIN), leftOf(XB - WALL)),
  above(SKIN), below(SKIN * 1.25),
  post(P1, R - WALL + 0.4, -DEEP, DEEP), post(P2, R - WALL + 0.4, -DEEP, DEEP),
);
const drain = translate([DRAIN_X, -200, -DEEP / 2], rotate([-90, 0, 0], cylinder({ d: DRAIN_D, h: 80 })));
const swapped = difference(blank, hollow, drain, hole(P1, FIX_D), hole(P2, FIX_D), hole(L1, LOAD_D), hole(L2, LOAD_D));
const bracket = mirror([1, 0, 0], rotate([0, 0, 90], swapped));   // (x, y) -> (y, x)

return assembly({
  bracket: { shape: bracket, color: "#c9d1d9", material: "Aluminum 6061-T6 (LPBF A6061-RAM2, T6)" },
});
