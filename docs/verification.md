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
