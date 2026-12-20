# Quality validation {#sec:quality}

Release review checks descriptor metadata and separately compares the
descriptor's file declarations with the available bytes.

## The validation gate reacts to defects

`validate_descriptor()` emits severity-tagged findings for missing required keys,
unsafe or duplicate file paths, malformed checksums, unknown media types,
duplicate or malformed fields, constraint violations, missing primary keys, and
thin provenance. `build_descriptor_report()` starts its structural readiness
score at 1.0, deducts 0.25 per error and 0.10 per warning, and floors the score
at zero. A report is valid when structural validation finds no errors.

To show the gate is not vacuous, [@fig:quality_gate] compares the shipped fixture
against a deliberately-perturbed copy produced by `demo_broken_descriptor()`
(which strips the license, corrupts a checksum, zeroes a row count, and removes a
unit). The clean fixture produces zero findings; the perturbed demo produces
several errors and warnings.

![Quality gate: validation findings by severity for the clean fixture descriptor (left, zero findings) versus a deliberately-broken demonstration copy (right). The demonstration perturbation is clearly named in code and never treated as real data — it exists only to prove the gate reacts. Counts come from `severity_counts()`.](../../output/figures/quality_gate.png){#fig:quality_gate}

## Descriptor↔file verification

A checksum is only meaningful if something checks it. `verify_descriptor_files()`
checks descriptor-relative file declarations against files under the supplied
base directory. It reports these outcomes.

- `verified`: the digest and row count both match.
- `absent`: no file is available to verify.
- `checksum_mismatch`: the data-row count could be read and the digest differs.
- `row_mismatch`: the digest matches and the data-row count differs.
- `unsupported_media`: the verifier cannot count the file's data rows. This
  outcome takes precedence when reading the row count fails, even if the
  digest also differs.
- `unsafe_path`: file verification rejects the path under its file-path policy.

A metadata-only release may declare files it does not distribute. For those
files, `absent` records that no byte-level verification was performed.

[@fig:checksum_verification] shows this reconciliation for the shipped fixture:
both files verify, their row counts agree, and each recomputed digest matches
its declaration. The score in the figure comes from structural validation.
File verification reports its own outcomes and leaves that score unchanged.

![Descriptor↔file verification: declared versus recomputed row counts and checksum agreement per file, from `verify_descriptor_files()`. Both shipped fixture files verify against their bytes on disk; the title reports the descriptor’s readiness score. If a fixture file were edited without updating the descriptor, the corresponding row would flip to a mismatch status and the test suite would fail.](../../output/figures/checksum_verification.png){#fig:checksum_verification}

## Machine-readable release manifest

The release manifest records the schema fingerprint, per-file checksums and row
counts, field-constraint summaries, provenance steps, and the readiness verdict.

`build_release_bundle_manifest()` produces this deterministic JSON-ready record
without including the dataset bytes. The
`scripts/generate_release_artifacts.py`
script writes the manifest, readiness report, and constraint summary to
`output/reports/` for pre-publication review. The report generator uses the
descriptor as input and writes structural findings even when it exits with
status 2 for an invalid descriptor. Run file verification separately to
establish which available bytes match the declarations.

## Validation evidence

Every capability above is exercised by the zero-mock `tests/` suite: structural
validation and negative controls, order-independent schema fingerprints,
byte-level verification against real temporary files, figure-data preparation, and
an integration test that runs the figure script end to end and asserts real PNGs
are written. Coverage exceeds the 90% project gate with no mocks.
