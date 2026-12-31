# Getting started — template_data_descriptor

Python >= 3.14 and uv; run `uv sync --locked --no-build --no-install-project --extra dev` as in CI. The prepared standalone `.venv` workflow is described in `docs/verification.md`.

## Repository layout

- `docs/` — documentation, guides, manuscript, API notes, release notes
- `tests/` — test suite
- `.github/workflows/` — continuous integration
- stack manifest: `pyproject.toml`

## First checks

```bash
uv run --locked --extra dev pytest -q --cov=src --cov-fail-under=90
uv run --locked --extra dev python scripts/check_versioning.py --root .
python scripts/render_manuscript.py --root . --validate-only
```

See [../verification.md](../verification.md) for what each command proves and
[../repository-standard.md](../repository-standard.md) for the standard.
