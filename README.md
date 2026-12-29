# Text-to-Structure Design Challenge

An open benchmark of spacecraft bracket design problems, for **Super Intelligence (SI) systems and human designers alike**.

Each case is a real bracket problem: where it bolts on, what it carries, what it must avoid, and what "good" means.

Design a bracket that meets the requirements, then go as far beyond them as you can.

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
| `schema_v0_52.json` | The full problem: fixed fasteners, loading interfaces, load masses and their locations, material, load factors (g), design constraints, and the optimization objective. See [Case file fields](#case-file-fields). |
| `obstacles.step` | Keep-out geometry, in the same coordinate frame as the JSON. Present in every case except A29 and A46. See [Obstacles](#obstacles). |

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

- **Units:** millimetres, kilograms, and g for load factors, as named in the JSON keys. Each `obstacles.step` declares its own length unit in its header: millimetres in most cases, inches in A41 and A59. CAD tools convert on import, and the imported geometry lines up with the JSON millimetre coordinates.
- **Fixed interface:** the cylindrical faces of every `fixed_fasteners` hole are fixed in all degrees of freedom. The same boundary condition applies to the static and the modal analysis.
- **Supported loads:** each loading interface is a point mass `load_mass (kg)` at `load_location (mm)`, rigidly tied to the hole faces of its `load_fasteners`.
- **Load cases:** three separate static load cases, one per axis. Case x applies load mass × the x load factor along x, and likewise for y and z. M1 must pass in all three. A load case whose factor is 0 is skipped. The load factors also act on the bracket's own mass. Use g = 9.80665 m/s².
- **Modal analysis:** fixed hole faces as above, with the load masses included as point masses.
- **Mass:** all bracket material, including bosses and pads around fastener holes. The load masses and the fastener hardware are excluded.
- **Material properties:** use the values below, so that every entry and the verification compute margins and frequencies the same way.

| Material, as named in the JSON (typical values; titanium in the annealed condition) | E (GPa) | Poisson's ratio | Density (kg/m³) | Yield strength (MPa) |
| :--- | :---: | :---: | :---: | :---: |
| Aluminum 6061-T6 | 68.9 | 0.33 | 2700 | 276 |
| Titanium (Ti-6Al-4V) | 113.8 | 0.34 | 4430 | 880 |

---

## Obstacles

- Every keep-out is an obstacle in `obstacles.step`, including clear apertures and fields of view. Anything outside the obstacles is open design space.
- The obstacles also model the supported items and the surfaces the bracket mounts to, so fastener locations sit on obstacle faces. Material may touch an obstacle but not enter it.
- A case with no `obstacles.step` (A29, A46) has no keep-outs.

---

## Case file fields

| Field | Meaning |
| :--- | :--- |
| `bracket_id` | Case ID, matching the folder name. |
| `project_name`, `project_desc` | Intentionally blank. |
| `geometry.fixed_fasteners[]` | Bolts that fix the bracket to its support. Each has a `type` (always `bolt`), `name`, `location (mm)`, `install_vector` (unit vector along the bolt axis), `mount_type` (`clearance` or `threaded`), and `bolt_spec`. |
| `bolt_spec` | `size` and `thread_pitch`. Inch sizes (`1/4`, `#6` and so on) give threads per inch; metric sizes (`M4`, `M8`) give pitch in millimetres. |
| `geometry.loading_interfaces[]` | Each supported item: `load_name`, `load_mass (kg)`, `load_location (mm)`, and the `load_fasteners[]` that attach it to the bracket (same fields as a fixed fastener, without `type`). |
| `material` | Required bracket material. |
| `load_factors (g)` | Quasi-static load factors in x, y and z. |
| `design_constraints.safety_factor` | Factor on yield for M1. |
| `design_constraints.min_natural_frequency (Hz)` | Frequency floor for M2. Absent means no floor. |
| `design_constraints.max_mass (kg)` | Mass ceiling for M3. Absent means no ceiling. |
| `design_constraints.manufacturing_method` | `any` in every case: use any method you can name and justify (M7). |
| `optimization_criteria` | The single objective: `minimize_mass` or `maximize_stiffness`. |
| `additional_notes` | Background notes. Not requirements. "Originally designed for CNC machining" records the design intent of the source part; it does not mean the part was built, and it is not a constraint. |

---

## The cases

| Case | Objective | Must-have constraints | Notes |
| :--- | :--- | :--- | :--- |
| A10 | `minimize_mass` | SF 1.5, f₁ ≥ 100 Hz | |
| A15 | `maximize_stiffness` | SF 1.5, f₁ ≥ 100 Hz, mass ≤ 0.2 kg | |
| A19 | `minimize_mass` | SF 1.5 | |
| A20 | `minimize_mass` | SF 1.5, f₁ ≥ 50 Hz | Large support carrying 93.6 kg |
| A22 | `minimize_mass` | SF 1.5, f₁ ≥ 100 Hz | Load factor 69 g on each axis |
| A29 | `minimize_mass` | SF 1.5, f₁ ≥ 100 Hz | Card mount. Load factor 68 g on each axis. No obstacles file. |
| A36 | `maximize_stiffness` | SF 1.5, f₁ ≥ 100 Hz, mass ≤ 0.14 kg | |
| A39 | `minimize_mass` | SF 1.5 | |
| A41 | `minimize_mass` | SF 1.5, f₁ ≥ 140 Hz | |
| A44 | `minimize_mass` | SF 1.5, f₁ ≥ 150 Hz | |
| A46 | `minimize_mass` | SF 1.5, f₁ ≥ 100 Hz | No obstacles file |
| A55 | `minimize_mass` | SF 1.5 | Load factors 2 g / 2 g / 9 g (x / y / z) |
| A58 | `minimize_mass` | SF 1.5, f₁ ≥ 100 Hz | |
| A59 | `minimize_mass` | SF 1.5 | Ti-6Al-4V |
| A65 | `minimize_mass` | SF 1.5, f₁ ≥ 100 Hz | Same obstacles as A66 and A67, different interfaces |
| A66 | `minimize_mass` | SF 1.5, f₁ ≥ 100 Hz | See A65 |
| A67 | `minimize_mass` | SF 1.5, f₁ ≥ 100 Hz | See A65 |
| A68 | `minimize_mass` | SF 1.5 | |

---

## Submitting

Open a **new issue** using the **Submission** form, titled `<Case>: <Institution>: <Lead author>` (for example `A10: The University: R. Name`).

The form asks for:

| Field | Required |
| :--- | :---: |
| Case ID and dataset version (for example `A10`, `v0.52`) | ✅ |
| Geometry file (STEP preferred, STL accepted) | ✅ |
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

Experienced users can open a pull request instead, adding `submissions/<case>/<team>/` with your files and a `results.json` in the format shown in [`submissions/README.md`](submissions/README.md).

Questions: open an issue with the **question** label.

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

Everything in this repository is released under CC0 1.0 (see `LICENSE`). To cite this dataset, use `CITATION.cff`.
