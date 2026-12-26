# manuscript - template_data_descriptor

Full manuscript for the data descriptor exemplar, rendered by the monorepo
pipeline (Pandoc). Sections, in render order:

- `00_abstract.md` — abstract
- `01_introduction.md` — background and what the template provides
- `02_data_description.md` — the demonstration dataset and file inventory
- `03_schema.md` — schema / data dictionary and schema fingerprint
- `04_provenance.md` — provenance chain
- `05_quality_validation.md` — validation gate and descriptor↔file verification
- `06_usage_notes.md` — regenerating artifacts and forking guidance
- `99_references.md` — references

Figures are generated under [`output/figures/`](../../output/figures/)
(see the [figure guide](figures/README.md)) and are embedded in prose with
blocks such as `![Schema overview](../../output/figures/schema_overview.png){#fig:schema_overview}`. Configuration lives in
`config.yaml` (forkable defaults in `config.yaml.example`). Every quantitative
claim is derived from `data/example_descriptor.json` and the tested
`src/data_descriptor/` package — the prose transcribes no volatile numbers.

## Repository-standard render path

`docs/manuscript/config.yaml` lists the canonical ordered section `files` for the docxology public-repository standard. Validate and render an offline Markdown/HTML edition with `python scripts/render_manuscript.py --root . --validate-only` and `python scripts/render_manuscript.py --root . --formats md,html`; rendered output and `render_manifest.json` go to `output/manuscript/` and are regenerable.
The eight token-free sections listed in `docs/manuscript/config.yaml` render offline with `python scripts/render_manuscript.py --root . --formats md,html`; the repository manuscript README documents the FAIR descriptor paper workflow.

