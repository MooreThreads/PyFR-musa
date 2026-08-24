# PyFR-musa

PyFR-musa is maintained by Moore Threads as a MUSA adaptation of PyFR, a Python framework for high-order flux reconstruction computational fluid dynamics.

## Source Lineage

- Upstream repository: https://github.com/PyFR/PyFR
- Inherited source version: v3.1
- Upstream baseline commit: `1ba9826e6a0907073f28fa720d131a2220ece235`
- MUSA migration ref: `origin/pyfr-musa-gluon`
- MUSA migration commit: `f8977ab2a8be512301fbc2af91d4ecd8569d6b3e`

## MUSA Adaptation

- adds a MUSA backend package and MUSA kernel templates under pyfr.backends.musa
- extends package data so MUSA kernel templates are installed with the Python package
- retains inherited CPU, CUDA, HIP, OpenCL, documentation, examples, and tooling source layout

The repository preserves the inherited upstream source structure unless a file is part of the MUSA adaptation. CUDA, CPU, Python, examples, tests, documentation, and third-party source material are retained so the published tree remains a complete source distribution.

## Dependencies

- Python
- setuptools build backend
- MUSA SDK for MUSA backend execution
- Python dependencies declared by pyproject.toml

Install project-specific dependencies according to the inherited build files and use a MUSA SDK environment when building MUSA targets.

## Build

```bash
python -m pip install -e .
```

These commands describe the static source build entry points. This publication workflow did not run a build or runtime test.

## Basic Usage

- use the inherited pyfr command-line entry point
- select the MUSA backend from a PyFR configuration in a MUSA-capable environment

## Repository Layout

- pyfr: Python package source
- pyfr/backends/musa: MUSA backend implementation
- doc and docs: inherited documentation source

## Contributing

Contributions should keep MUSA-specific changes clearly scoped, preserve upstream attribution, and avoid removing inherited platform support unless a change is explicitly agreed for this fork.

## Attribution and License

This project is derived from PyFR at the source version and baseline listed above. Upstream copyright and notice material is retained in the source tree. See [LICENSE](LICENSE) for the Moore Threads license declaration for this MUSA adaptation and the inherited source license terms.
