# DFT-STUDIO — Initial Architecture

## Product boundary

DFT-STUDIO has a multidomain architectural direction. Its first implementation is deliberately narrower: support the computational and audiovisual work for a presentation centered on the Discrete Fourier Transform (DFT), with a limited complementary treatment of the Z-transform.

The initial milestone is not a general physics simulator, a universal mathematical platform, a web service, or a SaaS product.

## Scientific authority

Mathematical definitions, notation, transform conventions, algorithms, examples, physical interpretations, and application claims for the presentation must be extracted from and checked against the owner's research corpus in NotebookLM and its underlying sources.

The software implementation must follow an approved technical specification. It must not silently choose conventions or invent claims to fill gaps.

Terminology must be checked against the source material. In the signal-processing context, distinguish the Z-transform (Transformada Z) from unrelated uses of the word zeta.

## Current code boundary

The initial package provides only:

- Installable Python package metadata.
- A minimal command-line entry point.
- Automated test and quality-check configuration.

No DFT or Z-transform algorithm is implemented in this bootstrap commit. That work follows the NotebookLM-backed specification and an explicit implementation task.

## Growth rule

Add a module only when a validated requirement needs it. Do not create empty placeholders for future disciplines.

Keep these responsibilities separate as the project grows:

- Reusable package code under src/dft_studio/.
- Experiment definitions and run metadata under experiments/.
- Input and derived data under data/.
- Audiovisual project files under production/.
- Generated outputs under outputs/.
- Automated checks under tests/.

## Design constraints

- One project virtual environment.
- Cohesive modules and typed interfaces.
- Object-oriented design where it provides meaningful boundaries.
- Pure functions are appropriate for stateless calculations.
- Scientific outputs must be traceable to source, configuration, code revision, and execution.
- External research tools such as NotebookLM and Mendeley remain outside the repository.
