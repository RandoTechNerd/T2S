# NASA's Text-to-Spaceship Standards

<p align="center"><img src="assets/NASA_logo.svg" alt="NASA logo"></p>

**Summary:** This repository holds open standards, documents, datasets and assets for the NASA Text-to-Spaceship effort.

## What is Text-to-Spaceship?

**The Text-to-Spaceship vision:** use Super Intelligence (SI) and computational design and analysis tools to accelerate time-to-science, and to give scientists and engineers working on science mission concepts new and enabling capabilities.

Originally envisioned by Ryan McClelland and Matthew Vaerewyck at NASA Goddard Space Flight Center, Text-to-Spaceship is a call to industry and the public at large to support standards and data exchange formats around the Text-to-Spaceship vision.

For more on the Text-to-Spaceship vision:

[YouTube: Ryan McClelland NASA "From Text to Spaceship: Advancing AI in Aerospace" at CDFAM NYC 2024](https://youtu.be/DV_DVw0UIF0)

[YouTube: 2025 NASA Small Business Innovation Research (SBIR) Ignite Ask Me Anything (AMA)](https://youtu.be/0pYiw5Q2-xQ&t=622)

[YouTube: How to Deploy AI Agents in Engineering Teams to Build a Scalable Competitive Advantage](https://youtu.be/CGAON6B-Szw?t=786)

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
