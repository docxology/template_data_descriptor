"""Exercise the real export records and reject publication drift."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

from data_descriptor._release_identity import citation_version

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "docs/manuscript/config.yaml"
INVENTORY = ".template-publication-tree.json"
EXPORT = ".template-export.json"
SIDECARS = ("CITATION.cff", "codemeta.json", ".zenodo.json", "STANDALONE.md")
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


@pytest.fixture
def snapshot(tmp_path: Path) -> Path:
    for name in (CONFIG, INVENTORY, EXPORT, "CHANGELOG.md", *SIDECARS):
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    return tmp_path


def test_export_and_development_have_distinct_versions(snapshot: Path) -> None:
    config = yaml.safe_load((snapshot / CONFIG).read_bytes())
    release = config["publication"]["last_published_version"]
    assert citation_version(snapshot, VERSION) == release != VERSION
    assert json.loads((snapshot / "codemeta.json").read_bytes())["version"] == release
    assert json.loads((snapshot / ".zenodo.json").read_bytes())["version"] == release


@pytest.mark.parametrize("name", [EXPORT, *SIDECARS])
def test_changed_export_fails_even_for_whitespace(snapshot: Path, name: str) -> None:
    file = snapshot / name
    file.write_bytes(file.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Published bytes differ"):
        citation_version(snapshot, VERSION)


@pytest.mark.parametrize(
    "field,value",
    [
        ("release_status", "published"),
        ("release_status", "unknown"),
        ("intended_version", "2099.01.01"),
        ("last_published_version", "9.9.9"),
        ("doi", "10.5281/zenodo.1"),
        ("version_doi", "10.5281/zenodo.2"),
        ("version_record", "https://zenodo.org/records/1"),
        ("github_repository", "docxology/other"),
    ],
)
def test_wrong_publication_fails(snapshot: Path, field: str, value: str) -> None:
    file = snapshot / CONFIG
    data = yaml.safe_load(file.read_bytes())
    data["publication"][field] = value
    file.write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(ValueError):
        citation_version(snapshot, VERSION)


def test_missing_inventory_and_wrong_destination_fail(snapshot: Path) -> None:
    file = snapshot / INVENTORY
    inventory = json.loads(file.read_bytes())
    inventory["destination"]["branch"] = "other"
    file.write_text(json.dumps(inventory), encoding="utf-8")
    with pytest.raises(ValueError, match="repository disagree"):
        citation_version(snapshot, VERSION)
    file.unlink()
    with pytest.raises(ValueError, match="regular file"):
        citation_version(snapshot, VERSION)
    (snapshot / EXPORT).unlink()
    with pytest.raises(ValueError, match="Missing publication"):
        citation_version(snapshot, VERSION)


def test_ordinary_project_still_requires_current_citation(tmp_path: Path) -> None:
    config = tmp_path / CONFIG
    config.parent.mkdir(parents=True)
    config.write_text("paper: {}\n", encoding="utf-8")
    assert citation_version(tmp_path, VERSION) == VERSION


def test_release_heading_cannot_pass_as_a_plan(snapshot: Path) -> None:
    file = snapshot / "CHANGELOG.md"
    file.write_text(file.read_text(encoding="utf-8").replace("(planned)", ""), encoding="utf-8")
    with pytest.raises(ValueError, match="planned changelog"):
        citation_version(snapshot, VERSION)


def test_independent_fork_requires_its_own_citation(snapshot: Path) -> None:
    """Move the publisher records together and verify a real fork with the CLI."""
    original = citation_version(snapshot, VERSION)
    archive = snapshot / "upstream"
    archive.mkdir()
    for name in (CONFIG, "CHANGELOG.md", *SIDECARS):
        target = archive / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(snapshot / name, target)
    config = snapshot / CONFIG
    fields = yaml.safe_load(config.read_bytes())
    fields["publication"] = {
        "github_repository": "research/example-data",
        "repository_url": "https://github.com/research/example-data",
    }
    config.write_text(yaml.safe_dump(fields), encoding="utf-8")
    (snapshot / "pyproject.toml").write_text(
        f'[project]\nname = "example-data"\nversion = "{VERSION}"\n', encoding="utf-8"
    )
    package = snapshot / "src" / "example_data"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text(f'__version__ = "{VERSION}"\n', encoding="utf-8")

    def check() -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts/check_versioning.py"), "--root", str(snapshot)],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

    # A fork cannot use the old export to justify a stale citation.
    assert check().returncode == 1
    for name in (EXPORT, INVENTORY):
        (snapshot / name).rename(archive / name)
    stale = check()
    assert stale.returncode == 1 and "[FAIL] versioning.citation" in stale.stdout
    (snapshot / "CITATION.cff").write_text(
        f"cff-version: 1.2.0\ntitle: Example Data\nversion: {VERSION}\n", encoding="utf-8"
    )
    current = check()
    assert current.returncode == 0, current.stdout + current.stderr
    assert citation_version(archive, VERSION) == original


@pytest.mark.parametrize("update_citation", [False, True])
def test_claiming_publication_cannot_bypass_deposit_checks(
    snapshot: Path, update_citation: bool
) -> None:
    config = snapshot / CONFIG
    fields = yaml.safe_load(config.read_bytes())
    fields["publication"].update(release_status="published", last_published_version=VERSION)
    config.write_text(yaml.safe_dump(fields), encoding="utf-8")
    if update_citation:
        citation = snapshot / "CITATION.cff"
        data = yaml.safe_load(citation.read_bytes())
        data["version"] = VERSION
        citation.write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(ValueError, match="Published bytes differ|dated changelog heading"):
        citation_version(snapshot, VERSION)
