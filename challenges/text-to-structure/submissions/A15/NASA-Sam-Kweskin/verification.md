## Verification: PASS

A15, NASA: Sam Kweskin, [issue #2](https://github.com/nasa/T2S/issues/2). Judged against v0.54, the version it was submitted to.

| Check | Result | Detail |
| :--- | :--- | :--- |
| M1 Strength | PASS | x 25.2, y 6.9, z 7.8 MPa (limit 184) |
| M2 Frequency | PASS | 193.1 Hz (floor 100) |
| M3 Mass | PASS | 0.1991 kg (limit 0.2) |
| M4 Keep-outs | PASS | no material in any keep-out or behind a slab |
| M5 Interfaces | PASS | all 7 holes found |
| M6 Material | PASS | analysed as Aluminum 6061-T6 |
| M7 Manufacturable | PASS | Judged by the maintainer |

The leaderboard uses the current (v0.56) analysis rules, so that entries can be compared: point masses on RBE3 connections, and the published stress rule. The frequency is lower than submitted because v0.54 used a rigid connection.

| | Submitted (v0.54) | Verified (v0.54 rules) | Verified (v0.56 rules, leaderboard) |
| :--- | ---: | ---: | ---: |
| Mass (kg) | 0.1991 | 0.1991 | 0.1991 |
| First frequency (Hz) | 192.9 | 193.1 | 184.5 |
| Max von Mises x (MPa) | 23.1 | 25.2 | 21.3 |
| Max von Mises y (MPa) | 5.4 | 6.9 | 5.8 |
| Max von Mises z (MPa) | 6.0 | 7.8 | 4.9 |

Checked with CalculiX and Gmsh, second-order tetrahedra, two meshes (52,346 and 85,884 nodes). Buckling and the other extra-credit claims were not checked.
