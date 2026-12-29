# NASA Text-to-Spaceship

<p align="center"><img src="assets/NASA_logo.svg" alt="NASA logo"></p>

**Summary:** This repository holds the open standards, documents, datasets and assets of the NASA Text-to-Spaceship effort.

**Status:** Early release (v0.x). Formats may change between versions; see the [CHANGELOG](CHANGELOG.md).

## What is Text-to-Spaceship?

**The Text-to-Spaceship vision:** a mission starts as written requirements, and Super Intelligence (SI) systems, working with computational design and analysis tools, turn those words into designs, analyses and documents, from a single part up to a whole spacecraft. The goal is to accelerate time-to-science: cut mission development time by more than an order of magnitude, give scientists and engineers new and enabling capabilities, and find designs that outperform what human intuition alone would reach.

It grew out of Evolved Structures at NASA Goddard Space Flight Center, where generative design produces spacecraft brackets and optical benches in hours instead of weeks. Text-to-Structure takes the next step: plain-language requirements in, a manufacturable, analyzed part out. Text-to-Spaceship extends that from components to subsystems such as structures, circuits and optics, and on to complete missions.

Text-to-Spaceship was originally envisioned by Ryan McClelland at NASA Goddard Space Flight Center.

## Why open standards and datasets?

No single team or tool will build all of this. Shared formats let any tool, from any company, university or NASA team, read the same problem and compare answers. Public datasets let everyone measure progress on the same real problems. This repository holds both, and it is a call to industry and the public at large to adopt, test and extend them.

For more on the Text-to-Spaceship vision: [YouTube: "Text To Spaceship: Accelerating Mission Development With AI at NASA", Ryan McClelland, CDFAM 2026](https://youtu.be/j_JOKHVwrJo)

## What is in this repository?

Open standards, schemas and datasets that promote interoperability between engineering tools. The intended audience includes students, researchers, and companies that build engineering tools.

| Folder | Contents |
| :--- | :--- |
| [schemas/](schemas/) | JSON schemas and specifications. Today: the [structures schema](schemas/structures/), which defines a structural design problem for a bracket. Circuits, optics and more are planned. |
| [challenges/text-to-structure/](challenges/text-to-structure/) | The **Text-to-Structure Design Challenge**: 18 real spacecraft bracket problems in the structures format, open to SI systems and human designers alike, with a verified leaderboard. |

## Contributing

- **Design challenge:** submit a design through the **Submission** issue form. See the [challenge README](challenges/text-to-structure/).
- **Questions:** open an issue with the **Question** form.
- **Schemas:** to propose a change, open an issue. We are not taking pull requests for the schemas at this time.
- To take part in other ways, reach out to Ryan McClelland on [LinkedIn](https://www.linkedin.com/in/ryan-mcclelland-7b00184) or post with the hashtag [#Text2Spaceship](https://linkedin.com/search/results/all/?keywords=%23text2spaceship).

[![Share on LinkedIn](https://img.shields.io/badge/Share-LinkedIn-0077B5?logo=linkedin)](https://www.linkedin.com/sharing/share-offsite/?url=https://github.com/nasa/T2S) [![Share on X](https://img.shields.io/badge/Share-X-black?logo=x)](https://twitter.com/intent/tweet?text=%23Text2Spaceship&url=https://github.com/nasa/T2S)

## License and citation

The schemas, documentation and assets are released under the Apache License 2.0 (see [LICENSE](LICENSE)). The Text-to-Structure Design Challenge dataset in `challenges/text-to-structure/` is released under CC0 1.0 (see [its LICENSE](challenges/text-to-structure/LICENSE)). To cite the dataset, use [CITATION.cff](CITATION.cff). To cite a schema, cite this repository and the schema version. [CHANGELOG.md](CHANGELOG.md) lists what changed in each version.
