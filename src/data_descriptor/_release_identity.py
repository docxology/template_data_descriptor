"""Check the citation identity of a standalone export."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from pathlib import Path

import yaml


def citation_version(root: Path, version: str) -> str:
    """Return the required citation version, rejecting a mixed publication."""
    export_file = root / ".template-export.json"
    inventory_file = root / ".template-publication-tree.json"

    def read(name: str) -> bytes:
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected a regular file for {name}")
        return path.read_bytes()

    config = yaml.safe_load(read("docs/manuscript/config.yaml"))
    publication = config.get("publication", {})
    if not any(p.exists() or p.is_symlink() for p in (export_file, inventory_file)):
        if (
            publication.get("github_repository") == "docxology/template_data_descriptor"
            or publication.get("repository_url") == "https://github.com/docxology/template_data_descriptor"
        ):
            raise ValueError("Missing publication inventory")
        return version
    if config["paper"]["version"] != version or publication["intended_version"] != version:
        raise ValueError("Package, manuscript and intended version must agree")
    status = publication["release_status"]
    if status not in ("published", "unreleased"):
        raise ValueError("Unknown publication status")
    published = status == "published"
    previous = publication["last_published_version"]
    if (previous == version) != published:
        raise ValueError("Publication status and versions disagree")
    headings = re.findall(r"^## \[\d.*$", read("CHANGELOG.md").decode(), re.MULTILINE)
    if not published:
        if not re.fullmatch(r"[0-9]{4}\.[0-9]{2}\.[0-9]{2}(?:\.[1-9][0-9]*)?", version):
            raise ValueError("Expected a planned calendar version")
        date(*map(int, version.split(".")[:3]))
        if headings[:1] != [f"## [{version}] (planned)"]:
            raise ValueError("Missing planned changelog heading")

    export = json.loads(read(export_file.name))
    inventory = json.loads(read(inventory_file.name))
    name = export["exported_project"]
    slug = f"docxology/{name}"
    url = f"https://github.com/{slug}"
    if (
        export["schema_version"] != 2
        or name != "template_data_descriptor"
        or export["source_project"] != f"templates/{name}"
        or not re.fullmatch(r"[a-f0-9]{40}", export["source_commit"])
        or inventory["schema_version"] != "template-publication-tree/1"
        or inventory["destination"] != {"branch": "main", "repository": url}
        or publication["github_repository"] != slug
        or publication["repository_url"] != url
    ):
        raise ValueError("Publication inventory and repository disagree")

    records = {}
    for key in (export_file.name, "CITATION.cff", "codemeta.json", ".zenodo.json", "STANDALONE.md"):
        records[key] = read(key)
        digest = hashlib.sha256(records[key]).hexdigest()
        if inventory["files"][key] != {"mode": 0o644, "sha256": digest}:
            raise ValueError(f"Published bytes differ for {key}")
        if key != export_file.name and export["files"][key] != digest:
            raise ValueError(f"Exported bytes differ for {key}")

    citation = yaml.safe_load(records["CITATION.cff"])
    metadata = json.loads(records["codemeta.json"])
    archive = json.loads(records[".zenodo.json"])
    released = date.fromisoformat(str(citation["date-released"]))
    if published and headings[:1] != [f"## [{version}] - {released.isoformat()}"]:
        raise ValueError("Published edition requires a dated changelog heading")
    concept = publication["doi"]
    deposited = publication["version_doi"]
    if (
        not previous
        or previous != citation["version"] or previous != metadata["version"]
        or previous != archive["version"]
        or citation["repository-code"] != url or metadata["codeRepository"] != url
        or concept != citation["doi"] or concept != metadata["identifier"]
        or {"scheme": "doi", "identifier": concept, "relation": "isVersionOf"}
        not in archive["related_identifiers"]
        or not re.fullmatch(r"10\.5281/zenodo\.[0-9]+", concept)
        or not re.fullmatch(r"10\.5281/zenodo\.[0-9]+", deposited)
        or deposited == concept
        or publication["version_record"] != "https://zenodo.org/records/" + deposited.split(".")[-1]
    ):
        raise ValueError("Inconsistent deposit, version or DOI")
    guide = records["STANDALONE.md"].decode()
    edition = (
        f"- Intended / published version: `{previous}`"
        if published
        else f" pending; last published {previous}`"
    )
    if (
        edition not in guide
        or f"[{deposited}]({publication['version_record']})" not in guide
        or f"[{concept}](https://doi.org/{concept})" not in guide
    ):
        raise ValueError("Deposit disagrees with the exported publication guide")
    return previous
