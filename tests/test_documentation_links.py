"""Regression checks for local links in documentation and the web bundle."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

PROJECT_ROOT = Path(__file__).resolve().parents[1]
_MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
_HTML_ATTR = re.compile(r'(?:src|href)="([^"]+)"')
_REMOTE_PREFIXES = ("http://", "https://", "mailto:", "data:", "javascript:")


def _local_targets(paths: list[Path]) -> list[tuple[Path, str]]:
    targets: list[tuple[Path, str]] = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".md":
            raw_targets = [match.group(1) for match in _MARKDOWN_LINK.finditer(text)]
        else:
            raw_targets = [match.group(1) for match in _HTML_ATTR.finditer(text)]
        for raw in raw_targets:
            target = unquote(raw.strip().split()[0].strip("<>"))
            if not target or target.startswith(("#", *_REMOTE_PREFIXES)):
                continue
            target = target.split("#", 1)[0]
            if target:
                targets.append((path, target))
    return targets


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def _missing_targets(paths: list[Path]) -> list[str]:
    missing: list[str] = []
    for source, target in _local_targets(paths):
        resolved = (source.parent / target).resolve()
        if not resolved.exists():
            missing.append(f"{_display_path(source)} -> {target}")
    return missing


def test_documentation_and_web_local_links_resolve() -> None:
    paths = sorted([*(PROJECT_ROOT / "docs").rglob("*.md"), *(PROJECT_ROOT / "output" / "web").glob("*.html")])
    paths.append(PROJECT_ROOT / "output" / "web" / "_combined_manuscript.md")

    assert _missing_targets(paths) == []


def test_link_checker_detects_a_missing_target(tmp_path: Path) -> None:
    page = tmp_path / "index.html"
    page.write_text('<img src="missing.png" />', encoding="utf-8")

    assert _missing_targets([page]) == [f"{page} -> missing.png"]
