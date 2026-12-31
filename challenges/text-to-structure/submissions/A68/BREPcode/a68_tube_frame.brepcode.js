// NASA Text-to-Structure challenge, case A68 (dataset v0.56). Units mm, challenge frame.
// A braced frame of hollow tubes: 4 legs from the base bolts to the load bolts, X-braces on
// all four sides, a ring at mid height. Every tube's bore opens into a small pocket inside the
// boss it ends in, and bores meet where tubes cross, so the whole inside is one connected space
// that powder can leave through one small hole per boss.
const LEG = 5;               // leg outside diameter
const BRACE = 3.4;           // brace and top tie outside diameter
const RING = 3;              // mid ring outside diameter
const WALL = 0.5;            // tube wall
const BOSS_D = 10;           // boss diameter round each 1/4-20 threaded hole
const BOSS_L = 18;           // boss length: 10 of thread, then a solid cap holding the pocket
const THREAD = 10;           // threaded depth, at least 1.5 x 6.35
const HOLE_D = 6.35;         // 1/4-20 nominal, per the challenge rules
const POCKET = 2.7;          // radius of the pocket where the bores meet inside each boss
const DRAIN_D = 1.5;         // powder-out hole from each pocket
const TOP_Y = 406.4;         // the load bolts enter here, heading -y

const BX = 104.775, BZ = 173.038;   // base (fixed) bolts at (+-BX, 0, +-BZ), entering +y
const TX = 90.236, TZ = 79.228;     // load bolts at (+-TX, 406.4, +-TZ)
const CAP = THREAD + 4;             // how far into each boss the tubes' meeting point sits

// a round bar from a to b, run `over` mm past both ends, its axis nudged sideways by `off`.
// The nudges and unequal overruns keep any two bars from meeting on exactly the same point,
// which the exact kernel cannot cut.
const bar = (a0, b0, d, over = 0, off = [0, 0, 0]) => {
  const a = [a0[0] + off[0], a0[1] + off[1], a0[2] + off[2]], b = [b0[0] + off[0], b0[1] + off[1], b0[2] + off[2]];
  const v = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const L = Math.hypot(v[0], v[1], v[2]);
  const u = [v[0] / L, v[1] / L, v[2] / L];
  const pol = Math.acos(u[2]) * 180 / Math.PI, az = Math.atan2(u[1], u[0]) * 180 / Math.PI;
  const start = [a[0] - u[0] * over, a[1] - u[1] * over, a[2] - u[2] * over];
  return translate(start, rotate([0, 0, az], rotate([0, pol, 0], cylinder({ d, h: L + 2 * over }))));
};
const B = (sx, sz) => [sx * BX, CAP, sz * BZ];
const T = (sx, sz) => [sx * TX, TOP_Y - CAP, sz * TZ];
const M = (sx, sz) => [sx * (BX + TX) / 2, TOP_Y / 2, sz * (BZ + TZ) / 2];
const along = (y0) => (x, z) => translate([x, y0, z], rotate([-90, 0, 0], cylinder({ d: BOSS_D, h: BOSS_L })));
const drill = (x, y0, z) => translate([x, y0, z], rotate([-90, 0, 0], cylinder({ d: HOLE_D, h: THREAD + 1 })));

// every tube once: [from, to, outside diameter, overrun, sideways nudge]
const S = [[1, 1], [1, -1], [-1, 1], [-1, -1]];
const tubes = [];
for (const [sx, sz] of S) {
  tubes.push([B(sx, sz), T(sx, sz), LEG, 1.6, [0, 0, 0]]);                    // leg
  tubes.push([B(sx, sz), T(-sx, sz), BRACE, 1.0, [0, 0, 0.45 * sx]]);         // X-brace on the +-z sides
  tubes.push([B(sx, sz), T(sx, -sz), BRACE, 0.5, [0.45 * sz, 0, 0]]);         // X-brace on the +-x sides
}
for (const s of [1, -1]) {
  tubes.push([T(1, s), T(-1, s), BRACE, 0.8, [0, 0.9, 0]]);                   // top tie (clear of the cylinder)
  tubes.push([M(1, s), M(-1, s), RING, 0.3, [0, 0, 0]]);                      // mid ring
  tubes.push([M(s, 1), M(s, -1), RING, 0.3, [0, 0, 0]]);
}

const solids = [];
for (const [sx, sz] of S) solids.push(along(0)(sx * BX, sz * BZ), along(TOP_Y - BOSS_L)(sx * TX, sz * TZ));
for (const [a, b, d, over, off] of tubes) solids.push(bar(a, b, d, over, off));
let frame = union(...solids);

// hollow it: one bore at a time, each a little shorter than its tube so the ends stay closed
for (const [a, b, d, over, off] of tubes) frame = difference(frame, bar(a, b, d - 2 * WALL, over - 0.6, off));
// the pockets the bores open into, a drain hole from each, and the threaded holes
for (const [sx, sz] of S) {
  for (const [p, y0] of [[B(sx, sz), -1], [T(sx, sz), TOP_Y - THREAD]]) {
    frame = difference(frame, translate(p, sphere({ r: POCKET })));
    frame = difference(frame, translate([p[0], p[1], p[2]], rotate([0, sx * 90, 0], cylinder({ d: DRAIN_D, h: BOSS_D }))));
    frame = difference(frame, drill(p[0], y0, p[2]));
  }
}

return assembly({
  frame: { shape: frame, color: "#c9d1d9", material: "Aluminum 6061-T6" },
});
