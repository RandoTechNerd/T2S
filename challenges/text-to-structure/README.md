# Text-to-Structure Design Challenge

An open benchmark of spacecraft bracket design problems, for **Super Intelligence (SI) systems and human designers alike**.

The cases are real NASA bracket applications from Evolved Structures, NASA Goddard Space Flight Center's work on generatively designed structures. They are not artificial problems built to stress optimization algorithms. Each case defines the bracket's interfaces, the components it carries, the volumes it must stay out of, the loads and stiffness it must meet, and how designs are ranked.

**Meet the requirements, then maximize performance.** Each case ranks designs on one metric, set by its objective: lowest mass, or highest first natural frequency within the mass limit.

**This is the first set.** These 18 cases are simpler applications from a database of more than 70. Later releases will add more, including more complex interfaces and applications with thermal conductance constraints.

**Open ended:** no deadline, no prizes, no winners. Verified results go on a per-case leaderboard.

---

## How it works

1. **Pick a case** from the [case table](#the-cases) and download its folder from `cases/`.
2. **Design a bracket** with any method: generative design, SI CAD agent, topology optimization, manual CAD, or a mix.
3. **Check it** against the **Must have** requirements. Every one must pass.
4. **Submit** it through a GitHub issue (see [Submitting](#submitting)).
5. **We verify it** independently. Verified entries are added to the leaderboard.

---

## What's in each case folder

| File | What it is |
| :--- | :--- |
| `problem.json` | The full problem, in the [structures format](../../schemas/structures/structure.md): fixed fasteners, loading interfaces (the components the bracket carries, with their masses and centers of gravity), material, load factors (g), design constraints, and the optimization objective. See [Case file fields](#case-file-fields). |
| `obstacles.step` | Keep-out geometry, in millimetres and in the same coordinate frame as the JSON. Present in every case except A29 and A46. See [Obstacles](#obstacles). |

The JSON is the source of truth and is meant to be read on its own. This README only explains it. If the two ever disagree, the JSON wins; please open an issue so we can fix the README.

---

## Requirements

Every case uses the same three tiers.

### Must have (pass/fail)

Miss any one of these and the design does not pass.

| # | Requirement |
| :--- | :--- |
| M1 | **Strength:** max von Mises × `design_constraints.safety_factor` < yield, for every load case (the factor is 1.5 in every case). |
| M2 | **Frequency:** first natural frequency ≥ `design_constraints.min_natural_frequency (Hz)`, if the case has one. |
| M3 | **Mass:** mass ≤ `design_constraints.max_mass (kg)`, if the case has one. |
| M4 | **Keep-outs:** no material inside the obstacles in `obstacles.step` (see [Obstacles](#obstacles)). |
| M5 | **Interfaces:** connects every fixed fastener and every loading-interface fastener in the JSON. |
| M6 | **Material:** uses the material given in the JSON. |
| M7 | **Manufacturable:** can be built by the method you name (for example 3-axis milling, 5-axis milling, additive manufacturing, casting). |

### Goal (how passing designs are ranked)

Each case names one objective in `optimization_criteria`.

| Case objective | Better means |
| :--- | :--- |
| `minimize_mass` | Lighter |
| `maximize_stiffness` | Higher first natural frequency, still at or under the mass limit |

A frequency floor is a **floor, not a target**. In `minimize_mass` cases, exceeding it does not improve your rank.

### Extra credit (optional, shown on the leaderboard)

| Extra | What to show |
| :--- | :--- |
| Frequency margin | First mode ≥ 1.2 × the floor |
| Buckling | Buckling load factor ≥ 2 |
| Manufacturing plan | A short plan for how it would be built (setups, tooling, build orientation, supports) |
| Editable CAD | Native or parametric CAD source (for example a CAD part file, or a CadQuery or FeatureScript script), not just a mesh |

---

## Setting up the analysis

So that results are comparable across entries, use these conventions.

- **Units:** millimetres, kilograms, and g for load factors, as named in the JSON keys. Every `obstacles.step` is in millimetres, in the same coordinate frame as the JSON.
- **Fixed interface:** the cylindrical faces of every `fixed_fasteners` hole are fixed in all degrees of freedom. The same boundary condition applies to the static and the modal analysis.
- **Supported loads:** each loading interface is a point mass `load_mass (kg)` at `load_location (mm)`, connected to the hole faces of its `load_fasteners` by a load-distributing connection that adds no stiffness: an **RBE3** in Nastran or OptiStruct, a distributing coupling in Abaqus or CalculiX, or a deformable remote point in Ansys. **Do not use a rigid connection** (RBE2, kinematic coupling, rigid remote point), which ties the fasteners together and artificially stiffens the bracket. The same connection applies to the static and the modal analysis.
- **Load cases:** three separate static load cases, one per axis. Case x applies each component mass × the x load factor along x, and likewise for y and z. M1 must pass in all three. A load case whose factor is 0 is skipped. The load factors also act on the bracket's own mass. Use g = 9.80665 m/s².
- **Modal analysis:** the same fixed hole faces and load connections, with the point masses included.
- **Mass:** all bracket material, including bosses and pads around fastener holes. The component masses and the fastener hardware are excluded.
- **Material properties:** use the values in each case's `material` block (modulus, Poisson's ratio, density, yield strength), so that every entry and the verification compute margins and frequencies the same way.

---

## Obstacles

- Every keep-out is an obstacle in `obstacles.step`, which the case JSON names under `geometry.obstacles`. This includes clear apertures and fields of view. Anything outside the obstacles is open design space.
- The obstacles also model the supported components and the surfaces the bracket mounts to, so fastener locations sit on obstacle faces. Material may touch an obstacle but not enter it.
- A case with no `obstacles.step` (A29, A46) has no keep-outs.

---

## Case file fields

Each `problem.json` follows the [Text-to-Structure problem format](../../schemas/structures/structure.md) and validates against its [JSON Schema](../../schemas/structures/schema.json). Notes specific to this challenge:

| Field | In this challenge |
| :--- | :--- |
| `schema_version` | The version of the format the file follows. |
| `bracket_id` | Case ID, matching the folder name. |
| `project_name`, `project_desc` | Intentionally blank. |
| `geometry.obstacles` | Names `obstacles.step` in every case that has one. |
| `material` | A custom material with typical property values. M6 requires this material. |
| `design_constraints` | The must-have limits for M1 to M3. `manufacturing_method` is `any` in every case: use any method you can name and justify (M7). |
| `optimization_criteria` | The Goal. |
| `additional_notes` | Background, not requirements. "Originally designed for CNC machining" records the design intent of the source part; it does not mean the part was built, and it is not a constraint. |

---

## The cases

Every case uses a safety factor of 1.5 on yield. A dash means the case has no frequency floor or no mass limit.

| Case | Objective | f₁ floor | Mass limit | Material | Components (total mass) | Load factors x / y / z (g) | Fixed fasteners | Obstacles |
| :--- | :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| A10 | `minimize_mass` | 100 Hz | - | Al 6061-T6 | 1 (5 kg) | 3 / 0 / 0 | 4 | yes |
| A15 | `maximize_stiffness` | 100 Hz | 0.2 kg | Al 6061-T6 | 1 (1.35 kg) | 10 / 3 / 3 | 3 | yes |
| A19 | `minimize_mass` | - | - | Al 6061-T6 | 2 (24.1 kg) | 29 / 9 / -18 | 6 | yes |
| A20 | `minimize_mass` | 50 Hz | - | Al 6061-T6 | 1 (93.6 kg) | 17.5 / 17.5 / 17.5 | 8 | yes |
| A22 | `minimize_mass` | 100 Hz | - | Al 6061-T6 | 2 (1 kg) | 69 / 69 / 69 | 4 | yes |
| A29 | `minimize_mass` | 100 Hz | - | Al 6061-T6 | 1 (0.269 kg) | 68 / 68 / 68 | 4 | none |
| A36 | `maximize_stiffness` | 100 Hz | 0.14 kg | Al 6061-T6 | 3 (0.485 kg) | 68 / 68 / 68 | 4 | yes |
| A39 | `minimize_mass` | - | - | Al 6061-T6 | 2 (0.1 kg) | 68 / 68 / 68 | 2 | yes |
| A41 | `minimize_mass` | 140 Hz | - | Al 6061-T6 | 1 (0.68 kg) | 68 / 68 / 68 | 3 | yes |
| A44 | `minimize_mass` | 150 Hz | - | Al 6061-T6 | 3 (0.225 kg) | 68 / 68 / 68 | 3 | yes |
| A46 | `minimize_mass` | 100 Hz | - | Al 6061-T6 | 1 (2.8 kg) | -49 / -49 / -49 | 4 | none |
| A55 | `minimize_mass` | - | - | Al 6061-T6 | 1 (6.804 kg) | 2 / 2 / 9 | 4 | yes |
| A58 | `minimize_mass` | 100 Hz | - | Al 6061-T6 | 2 (0.41 kg) | 4.2 / 5.6 / 4.2 | 3 | yes |
| A59 | `minimize_mass` | - | - | Ti-6Al-4V | 1 (0.322 kg) | 63.725 / 63.725 / 63.725 | 6 | yes |
| A65 | `minimize_mass` | 100 Hz | - | Al 6061-T6 | 1 (2 kg) | 2 / 2 / 2 | 2 | yes |
| A66 | `minimize_mass` | 100 Hz | - | Al 6061-T6 | 1 (2 kg) | 2 / 2 / 2 | 2 | yes |
| A67 | `minimize_mass` | 100 Hz | - | Al 6061-T6 | 1 (2 kg) | 2 / 2 / 2 | 2 | yes |
| A68 | `minimize_mass` | - | - | Al 6061-T6 | 1 (1 kg) | 10.2 / 10.2 / 10.2 | 4 | yes |

A65, A66 and A67 share the same obstacles, with different fastener layouts.

---

## Submitting

Open a **new issue** using the **Submission** form, titled `<Case>: <Institution>: <Lead author>` (for example `A10: The University: R. Name`).

The form asks for:

| Field | Required |
| :--- | :---: |
| Case ID and dataset version (for example `A10`, `v0.55`) | ✅ |
| Geometry file (STEP) | ✅ |
| Mass (kg) | ✅ |
| First natural frequency (Hz) | ✅ |
| Max von Mises per load case (MPa) | ✅ |
| Images of the design | ✅ |
| Manufacturing method | ✅ |
| Must-have compliance (M1 to M7) | ✅ |
| Modeling assumptions (solver, mesh, boundary conditions) | ✅ |
| Method category: fully automated / human in the loop / generative design / manual CAD | ✅ |
| Tool or model used | ✅ |
| Prompt, number of attempts, amount of human editing, time or cost | SI entries |
| Extra-credit claims, with evidence | optional |

Experienced users can open a pull request instead, adding `challenges/text-to-structure/submissions/<case>/<team>/` with your files and a `results.json` in the format shown in [`submissions/README.md`](submissions/README.md).

Questions: open a new issue using the **Question** form.

---

## Verification

We re-run every submission in our own model and post a pass/fail block on the issue. Your self-reported numbers are kept, but **the leaderboard uses the verified numbers**, and they may differ from yours.

Peak stress at bolt holes and fixed edges depends on the mesh. **Stress evaluation rule:** _to be published before the first submissions are verified._

Verified entries are copied into `submissions/<case>/<team>/` and included in the next tagged release.

---

## Why safety factor 1.5 on yield

It meets or exceeds the NASA-STD-5001B minimums for metallic structures (Table 1: yield 1.25 protoflight, 1.0 prototype; ultimate 1.4). Because Ftu ≥ Fty, it also covers the 1.4 ultimate factor. Factors apply to limit stress, including additive thermal or pressure stresses (§4.2a).

---

## Leaderboard

_No verified submissions yet. Be the first._

---

## License and citation

Everything in this folder (`challenges/text-to-structure/`) is released under CC0 1.0 (see [LICENSE](LICENSE)). The [schemas](../../schemas/) are under the Apache License 2.0 (see the [repository LICENSE](../../LICENSE)). To cite this dataset, use [CITATION.cff](../../CITATION.cff).
