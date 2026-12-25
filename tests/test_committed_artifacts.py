"""Regression tests keeping committed generated artifacts bound to their producer."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, cast

from data_descriptor import (
    FIGURE_REGISTRY_SCHEMA,
    build_descriptor_report,
    descriptor_figure_specs_for_data,
    verify_descriptor_files,
    write_generated_figure_registry,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = PROJECT_ROOT / "output" / "figures" / "figure_registry.json"
MANIFEST_PATH = PROJECT_ROOT / "output" / "reports" / "artifact_manifest.json"


def _load_descriptor() -> dict[str, Any]:
    return cast(
        "dict[str, Any]",
        json.loads((PROJECT_ROOT / "data" / "example_descriptor.json").read_text(encoding="utf-8")),
    )


def _manifest_mismatches(root: Path, manifest: dict[str, Any]) -> list[str]:
    mismatches: list[str] = []
    for entry in manifest["entries"]:
        path = root / entry["path"]
        if not path.is_file():
            mismatches.append(entry["path"])
            continue
        payload = path.read_bytes()
        if (
            hashlib.sha256(payload).hexdigest() != entry["sha256"]
            or len(payload) != entry["size_bytes"]
        ):
            mismatches.append(entry["path"])
    return mismatches


def test_committed_registry_is_byte_identical_to_current_producer(tmp_path: Path) -> None:
    descriptor = _load_descriptor()
    checks = verify_descriptor_files(descriptor, PROJECT_ROOT / "data")
    report = build_descriptor_report(descriptor)
    specs = descriptor_figure_specs_for_data(
        descriptor,
        checks,
        readiness_score=report.readiness_score,
    )
    generated = [PROJECT_ROOT / "output" / "figures" / spec.filename for spec in specs]

    rebuilt = write_generated_figure_registry(
        tmp_path / "figure_registry.json",
        specs,
        generated,
        schema_version=FIGURE_REGISTRY_SCHEMA,
    )

    assert rebuilt.read_bytes() == REGISTRY_PATH.read_bytes()
    payload = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    assert all(record["metadata"]["alt_text"].strip() for record in payload["figures"])
    assert {record["generated_by"] for record in payload["figures"]} == {
        "scripts.generate_figures.generate_figures"
    }


def test_committed_artifact_manifest_hashes_match_files_on_disk() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    assert _manifest_mismatches(PROJECT_ROOT, manifest) == []


def test_committed_artifact_manifest_separates_historical_reports_and_local_regeneration() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    entry_paths = {entry["path"] for entry in manifest["entries"]}
    historical_paths = {entry["path"] for entry in manifest["historical"]}

    assert {"output/reports/test_results.json", "output/reports/test_results.md"} <= historical_paths
    assert entry_paths.isdisjoint(historical_paths)
    assert manifest["provenance"]["pinned_export_commit"] == "68e49f0055f188f885a92cf890f91d8133c07999"
    assert "output/figures/schema_overview.png" in manifest["provenance"]["locally_regenerated"]
    assert "output/web/index.html" in manifest["provenance"]["locally_regenerated"]


def test_manifest_checker_rejects_a_drifted_file(tmp_path: Path) -> None:
    drifted = tmp_path / "drifted.json"
    drifted.write_text("changed bytes\n", encoding="utf-8")
    manifest = {
        "entries": [
            {
                "path": "drifted.json",
                "sha256": hashlib.sha256(b"expected bytes\n").hexdigest(),
                "size_bytes": len(b"expected bytes\n"),
            }
        ]
    }

    assert _manifest_mismatches(tmp_path, manifest) == ["drifted.json"]
