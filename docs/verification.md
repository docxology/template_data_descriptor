# Verify a data descriptor offline

Prepare the [locked environment](README.md#set-up-and-test) before running
the example. From the repository root, generate review artifacts for the
public synthetic fixtures in a temporary directory and check the file bytes.

```bash
descriptor=data/example_descriptor.json
review_dir=$(mktemp -d)
uv run --offline --no-sync python scripts/generate_release_artifacts.py \
  --descriptor "$descriptor" --output-dir "$review_dir" &&
uv run --offline --no-sync python - "$descriptor" "$review_dir" <<'PY'
import json
import sys
from pathlib import Path

from data_descriptor import verify_descriptor_files

descriptor_path = Path(sys.argv[1])
descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
report_path = Path(sys.argv[2]) / "descriptor_report.json"
report = json.loads(report_path.read_text(encoding="utf-8"))
checks = verify_descriptor_files(descriptor, descriptor_path.parent)

for check in checks:
    print(f"{check.status} {check.path}")

if not report["valid"] or not checks or any(check.status != "verified" for check in checks):
    raise SystemExit(1)
PY
```

The report producer can exit successfully after writing findings for an
invalid descriptor. The example exits with status 1 when the descriptor is
invalid, no files are declared, or a declared file fails verification.

- `descriptor_report.json` records validity, findings, and a schema fingerprint.
- `field_constraints.json` summarizes declared units, bounds, enumerations,
  and patterns.
- `release_bundle_manifest.json` records release metadata and checksums.

The [file verifier](../src/data_descriptor/verification.py) compares SHA-256
digests and data-row counts. It resolves file paths relative to the descriptor
directory and supports CSV, JSON arrays, JSON objects with a `rows`, `data`,
or `records` list, and newline-delimited JSON. Each physical JSON Lines record may contain UTF-8
text, including Unicode line separators inside quoted strings. The
[existing tests](../tests/test_verification.py) cover absent files and checksum
and row-count mismatches. Use the [forking guide](forking.md) for your own
dataset.
