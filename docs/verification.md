# Verify a data descriptor offline

Use the prepared standalone `.venv` described in the
[figure preparation guide](manuscript/figures/README.md). Run this example
from the repository root. It writes review artifacts for the public synthetic
fixtures to a temporary directory and checks the file bytes separately.

```bash
(
set -eu
descriptor=data/example_descriptor.json
review_dir="$(mktemp -d)"
report_status=0
.venv/bin/python -I scripts/generate_release_artifacts.py \
  --descriptor "$descriptor" --output-dir "$review_dir" || report_status=$?
case "$report_status" in
  0) ;;
  2) [ -f "$review_dir/descriptor_report.json" ] || exit 2 ;;
  *) exit "$report_status" ;;
esac

PYTHONPATH="$PWD/src" .venv/bin/python - "$descriptor" "$review_dir" <<'PY'
import json
import sys
from pathlib import Path

from data_descriptor import verify_descriptor_files

descriptor_path = Path(sys.argv[1])
descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
report_path = Path(sys.argv[2]) / "descriptor_report.json"
report = json.loads(report_path.read_text(encoding="utf-8"))
checks = verify_descriptor_files(descriptor, descriptor_path.parent)

print(f"Review directory: {report_path.parent}")
for finding in report["findings"]:
    print(f"{finding['severity']} {finding['code']}")
for check in checks:
    print(f"{check.status} {check.path}")

if not report["valid"] or not checks or any(check.status != "verified" for check in checks):
    raise SystemExit(1)
PY
)
```

The report producer writes its three review files before returning 0 for a
structurally valid descriptor or 2 for an invalid descriptor. If the report
was written, the example reads it back, prints any structural findings and
reports the file verification results. That readback exits with status 1
when the descriptor is invalid, there are no file checks, or any declared
file has a status other than `verified`.

- `descriptor_report.json` records validity, findings, and a schema fingerprint.
- `field_constraints.json` summarizes declared units, bounds, enumerations,
  and patterns.
- `release_bundle_manifest.json` records release metadata and checksums.

The [file verifier](../src/data_descriptor/verification.py) compares SHA-256
digests and data-row counts. It resolves file paths relative to the descriptor
directory and supports CSV, JSON arrays, JSON objects with a `rows`, `data`,
or `records` list, and newline-delimited JSON. JSON Lines uses one JSON value
per nonblank line. Serialize Unicode line separators inside string values
using JSON escapes such as `\u2028` and `\u2029`. A literal separator is
treated as a line boundary by the current reader. The
[existing tests](../tests/test_verification.py) cover absent files and checksum
and row-count mismatches. Use the [forking guide](forking.md) for your own
dataset.

## Read the retained 2026 reports

The retained [artifact manifest][manifest] and [evidence registry][registry]
match the report files in the [pinned Template export source][export]. The
export establishes where these copies came from. The original command and run
environment are unrecorded in these reports.

The artifact manifest records the size and SHA-256 digest of each listed file.
Every entry matches the pinned Template export. Use that revision to verify
the snapshot. The frozen standalone tree and the standalone revision linked
here both contain a different `output/figures/figure_registry.json`, so check
standalone output bytes separately. In this manifest, `current-output-snapshot`
and `stage_num: 0` identify a snapshot of stable output files. The snapshot
collector sets `contract_match: true` generically,
and the retained timestamps are blank. These fields carry no per-stage verdict
or producer time. Template excludes the manifest itself and control reports
such as the evidence registry, validation, diagnostics, and output statistics
from this inventory. [Template snapshot implementation][snapshot-source]

The retained evidence registry uses the
`template-evidence-registry-report-v1` schema. Its `schema` and
`source_tiers` fields follow the sample in the complete JSON file.
`fact_count`, `kind_counts`, and `source_tiers` describe the full registry.
The compact report records the first 200 entries in the registry’s
serialization order, without sampling each kind separately. `omitted_fact_count` counts entries outside
that prefix. Neither the schema identifier nor the per-fact timestamps
identify the generating invocation. The linked Git revision identifies the
retained report bytes.

For a fresh local diagnostic, the pinned producer supports
`TEMPLATE_EVIDENCE_REGISTRY_FULL=1` to write a separate
`evidence_registry_full.json`. That file reports facts collected from the
inputs of the fresh run. The retained compact report supplies no values for
the omitted historical entries.

Numeric variants are alternate lookup forms of the
same source value, so the counts cannot be read as counts of independent
observations. The archived `stale` flag records the status supplied to the
registry when it was built. `stale: false` establishes neither the current age
of a source nor its custody. Some sample entries cite intermediates absent
even from the pinned public export, including telemetry, a pipeline checkpoint,
and stage snapshots. Those references preserve source paths without the
original file contents.
[Template evidence registry implementation][registry-source]

[manifest]: https://github.com/docxology/template_data_descriptor/blob/3db638b5431a72080fe17f4e5717b78dc134d567/output/reports/artifact_manifest.json
[registry]: https://github.com/docxology/template_data_descriptor/blob/3db638b5431a72080fe17f4e5717b78dc134d567/output/reports/evidence_registry.json
[export]: https://github.com/docxology/template/tree/68e49f0055f188f885a92cf890f91d8133c07999/projects/templates/template_data_descriptor/output/reports
[snapshot-source]: https://github.com/docxology/template/blob/68e49f0055f188f885a92cf890f91d8133c07999/infrastructure/core/pipeline/artifacts.py
[registry-source]: https://github.com/docxology/template/blob/68e49f0055f188f885a92cf890f91d8133c07999/infrastructure/validation/evidence_registry.py
