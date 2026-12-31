## Verification: PASS

A36, NASA: Sam Kweskin, [issue #3](https://github.com/nasa/T2S/issues/3). Judged against v0.54, the version it was submitted to.

| Check | Result | Detail |
| :--- | :--- | :--- |
| M1 Strength | PASS | x 38.8, y 87.3 (+16% on the finer mesh), z 30.8 MPa (limit 184) |
| M2 Frequency | PASS | 455.2 Hz (floor 100) |
| M3 Mass | PASS | 0.1398 kg (limit 0.14) |
| M4 Keep-outs | PASS | no material in any keep-out or behind a slab |
| M5 Interfaces | PASS | all 16 holes found |
| M6 Material | PASS | analysed as Aluminum 6061-T6 |
| M7 Manufacturable | PASS | Judged by the maintainer |

The leaderboard uses the current (v0.56) analysis rules, so that entries can be compared: point masses on RBE3 connections, and the published stress rule. The frequency is lower than submitted because v0.54 used a rigid connection.

| | Submitted (v0.54) | Verified (v0.54 rules) | Verified (v0.56 rules, leaderboard) |
| :--- | ---: | ---: | ---: |
| Mass (kg) | 0.1398 | 0.1398 | 0.1398 |
| First frequency (Hz) | 455.6 | 455.2 | 346.5 |
| Max von Mises x (MPa) | 33.5 | 38.8 | 70.6 |
| Max von Mises y (MPa) | 86.8 | 87.3 | 143.0 |
| Max von Mises z (MPa) | 28.4 | 30.8 | 58.0 |

Notes:
- The peak stress rose 22% on the finer mesh under the v0.56 rules, so it is not a converged value. The limit is 184 MPa.
- The threaded holes are 1.1 to 1.3 D deep. v0.54 had no thread length rule. A resubmission under v0.56 would need at least 1.5 D (M8).

Checked with CalculiX and Gmsh, second-order tetrahedra, two meshes (210,883 and 304,431 nodes). Buckling and the other extra-credit claims were not checked.
