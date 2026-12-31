# docs/ — template_data_descriptor

## What this repo is

A public exemplar for **FAIR-style data descriptor papers and dataset release
packets**. It treats the dataset, schema, provenance chain, licensing, and
validation report as the research object under test. It ships a small public
synthetic demonstration dataset (CSV fixtures under `data/`), a
machine-readable descriptor (`data/example_descriptor.json`) with media types,
sha256 checksums, row counts, and a typed six-field data dictionary, plus a
tested validation library. See the repo [`README.md`](../README.md).

## Directory map

| Path | Role |
| --- | --- |
| `src/data_descriptor/` | Descriptor schema, verification (checksum/row-count recompute), registry, and figure-data modules |
| `scripts/` | Thin orchestrators: `generate_figures.py`, `generate_release_artifacts.py` |
| `tests/` | Zero-mock tests incl. mismatch/verification negative controls |
| `docs/manuscript/` | Section sources (`00_abstract.md` … `99_references.md`), config, references |
| `data/` | Demonstration dataset fixtures and the example descriptor |
| `output/` | Generated figures and release artifacts (never hand-edited) |

## How to run / test

From the repository root:

```bash
uv run --locked --extra dev pytest -q --cov=src --cov-fail-under=90
```

Project-local scripts (see `scripts/README.md`):

```bash
uv run python scripts/generate_figures.py
uv run python scripts/generate_release_artifacts.py
```

Follow [the fork guide](forking.md) to adapt the live manuscript
configuration, preserve its ordered file list and separate the publisher's
evidence from the new project.

## Documentation in this tree

- [`AGENTS.md`](AGENTS.md) — agent-facing layout and conventions.

## Status

Publication-track exemplar: `manuscript/` is complete and gate-guarded; this
docs/ tree was added by the docs-audit pass of 2026-08-29.

## Repository standard

- [Documentation index](documentation-index.md) — index of standard and existing documents
- [Repository standard](repository-standard.md) — the docxology public-repository standard
- [Verification](verification.md) — reproducible commands and evidence
- Guides: [getting started](guides/getting-started.md), [testing](guides/testing.md), [manuscript rendering](guides/manuscript-rendering.md), [versioning and releases](guides/versioning-and-releases.md)

