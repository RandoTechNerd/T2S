# Changelog

One version number covers the whole repository: the schemas and the Text-to-Structure Design Challenge dataset. Each version is a release tag.

## v0.55 (2026-12-30)

Challenge:

- Analysis convention: each supported component connects to its fastener holes through a load-distributing connection that adds no stiffness (RBE3 or equivalent), not a rigid connection. Results computed with a rigid connection are not comparable.
- Submissions must be STEP. Mesh files (STL, 3MF) are not accepted.
- The case table lists the same facts for every case, generated from the case files.

Schema (structures):

- Wording only: the items a bracket carries are now called components. No rule changed.

Repository:

- Removed the NASA logo.

## v0.54 (2026-12-29)

Schema (structures):

- Added the optional `schema_version` field, so a file can state which version of the format it follows.
- The schema address (`$id`) is now tied to the release tag.
- The specification lists the full set of commonly used material names again.

Challenge:

- Case files are renamed from `schema_v0_53.json` to `problem.json`, and each carries `schema_version`.
- Added a Question issue form.

## v0.53 (2026-12-29)

Repository:

- The repository is now laid out as the Text-to-Spaceship standards repository: `schemas/` for the formats and `challenges/text-to-structure/` for the design challenge.
- Licenses: Apache 2.0 for the schemas and documentation, CC0 1.0 for the challenge dataset.

Schema (structures), first public version:

- `optimization_criteria` is a single string, `minimize_mass` or `maximize_stiffness`. It was an object holding `natural_frequency` and `mass_limit (kg)`.
- The frequency floor and the mass ceiling are in `design_constraints`, as `min_natural_frequency (Hz)` and `max_mass (kg)`. `design_constraints` is closed: an unknown key fails validation.
- `maximize_stiffness` requires `max_mass (kg)`.
- `safety_factor` defaults to 1.5 (was 2.0). `manufacturing_method` defaults to `any` (was `CNC`).
- `environmental_conditions` was removed. It was never used.

Challenge:

- Each case names its `obstacles.step` under `geometry.obstacles` and carries its material properties in the `material` block.
- The A41 and A59 obstacle files are now in millimetres, like every other case. The geometry is unchanged.

## v0.52 (2026-12-29)

- First public release of the Text-to-Structure Design Challenge: 18 bracket design cases.
