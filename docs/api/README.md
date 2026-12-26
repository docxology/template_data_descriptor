# Data Descriptor Python interfaces

Import the library as `data_descriptor`. The [project metadata](../../pyproject.toml)
requires Python 3.14 or newer. The [source guide](../../src/data_descriptor/README.md)
maps the implementation. The [checkout scripts](../../scripts/README.md) are
the command entry points. The package declares no installed console command.

## Descriptor and file checks

- `validate_descriptor(descriptor)` returns structured findings from the
  parsed descriptor mapping. `build_descriptor_report(descriptor)` adds
  validity, readiness, field and file counts, and a schema fingerprint.
  These checks use the descriptor metadata.
- `verify_descriptor_files(descriptor, base_dir)` compares the local file
  bytes and data row counts with the declaration. Pass the directory against
  which descriptor-relative file paths should resolve. It returns per-file
  records in declaration order for mapping entries. The
  [verification guide](../verification.md) documents media types, status
  handling and the synthetic fixture.
- `build_release_bundle_manifest(descriptor)` returns metadata for local
  release review. `build_publication_receipt` requires an approved owner
  attestation and compares its payload digest with the caller-supplied
  digest. The caller computes the digest from the payload bytes. See the
  [forking guide](../forking.md) for the publication boundary.

## Read the release-review reports

[`generate_release_artifacts.py`](../../scripts/generate_release_artifacts.py)
writes three JSON documents to its selected output directory. Its standard
output contains `valid`, `readiness_score`, and an `outputs` mapping
from each filename to its written path.

| File | Contents |
| --- | --- |
| `descriptor_report.json` | Metadata validity, readiness score, schema fingerprint, declared field and file counts, and findings with `severity`, `code`, and `message`. |
| `release_bundle_manifest.json` | Release-review metadata, including declared file entries, field summaries, provenance step names, and findings. It contains declarations for review. See the [verification guide](../verification.md) to check local file bytes. |
| `field_constraints.json` | Schema fingerprint, declared field count, and the `constraints` array of field summaries. |

`valid` is true when there are no error findings. The readiness score
starts at 1, subtracts 0.25 per error and 0.10 per warning, rounds to three
decimal places, and has a minimum of zero. A warning-only descriptor
can be valid with a reduced score.

Field summaries follow the declaration order and include mapping
entries. Each contains `name`, `field_type`, `unit`, `has_bounds`,
`allowed_values_count`, and `has_pattern`. The bounds flag records a
non-null minimum or maximum, the allowed-values count counts list
entries, and the pattern flag records a truthy declaration. For a
malformed field list the declared `field_count` can exceed the number
of summaries because the count includes all list entries. Consult the
findings for metadata validation, including when an invalid descriptor
produces its reports and exits 2.

## Figure output and checkout scripts

`generate_descriptor_figure_assets(project_root)` prepares the example
descriptor and file checks, renders figures under `output/figures/`, and
writes the figure registry and `output/data/descriptor_figure_inputs.json`.
The [figure guide](../manuscript/figures/README.md) describes the retained
example and the supported headless route. Use the package-root
`render_descriptor_figures` for the current pipeline; it is the only figure
renderer and it writes to `output/figures/`.

- [`generate_figures.py`](../../scripts/generate_figures.py) calls the current
  figure asset pipeline.
- [`generate_release_artifacts.py`](../../scripts/generate_release_artifacts.py)
  accepts `--descriptor` and `--output-dir`. After successfully writing the
  descriptor report, field constraints and review manifest, it returns 0
  for a valid descriptor or 2 for an invalid descriptor. Input parsing,
  artifact construction or writes can fail before this return. Use the
  separate file verification check to compare declarations with local files.

## Package-level exports

The [package initializer](../../src/data_descriptor/__init__.py) re-exports
the following names. Use the source module for signatures and return types.

| Source module | Package exports |
| --- | --- |
| [`data_descriptor.descriptor`](../../src/data_descriptor/descriptor.py) | `DescriptorFinding`, `DescriptorReport`, `FieldConstraintSummary`, `PUBLICATION_RECEIPT_SCHEMA`, `build_publication_receipt`, `build_descriptor_report`, `build_release_bundle_manifest`, `descriptor_fingerprint`, `summarize_field_constraints`, `validate_descriptor` |
| [`data_descriptor.figures`](../../src/data_descriptor/figures.py) | `DESCRIPTOR_FIGURE_SPECS`, `FIGURE_REGISTRY_SCHEMA`, `DescriptorFigureSpec`, `FileInventoryRow`, `ProvenanceStep`, `SchemaRow`, `demo_broken_descriptor`, `descriptor_figure_spec`, `descriptor_figure_specs_for_data`, `file_inventory_rows`, `provenance_steps`, `schema_table_rows`, `severity_counts`, `verification_table_rows` |
| [`data_descriptor.figure_pipeline`](../../src/data_descriptor/figure_pipeline.py) | `DescriptorFigureInputs`, `DescriptorFigureRun`, `FigurePublisher`, `generate_descriptor_figure_assets`, `load_descriptor_figure_inputs`, `publish_descriptor_figure_run`, `render_descriptor_figures` |
| [`data_descriptor.registry`](../../src/data_descriptor/registry.py) | `FigureRegistryError`, `build_generated_figure_registry`, `publish_generated_figures`, `write_generated_figure_registry` |
| [`data_descriptor.verification`](../../src/data_descriptor/verification.py) | `FileVerification`, `STATUS_UNSAFE_PATH`, `STATUS_UNSUPPORTED_MEDIA`, `count_rows`, `compute_file_digest`, `count_csv_rows`, `count_jsonl_rows`, `verification_summary`, `verify_descriptor_files` |

## Generated API index

`docs/api/index.md` is generated from the package source under `src/` by
`scripts/build_api_docs.py --write` (Python AST, no imports). Verify freshness
with `python scripts/build_api_docs.py --check`; never hand-edit the generated
index.

