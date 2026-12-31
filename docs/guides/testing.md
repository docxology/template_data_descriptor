# Testing — template_data_descriptor

## Main test command

```bash
uv run --locked --extra dev pytest -q --cov=src --cov-fail-under=90
```

CI runs `uv run --locked --extra dev pytest -q --cov=src --cov-fail-under=90`, covering descriptor validation, figures, documentation links, and committed-artifact checks. The compliance job also runs the standard scripts and `tests/test_repository_standard.py`.

## Additional repository gates

```bash
python scripts/build_api_docs.py --check
```

```bash
uv run --locked --extra dev python scripts/check_versioning.py --root .
```


## Repository-standard test

`tests/test_repository_standard.py` reads real tracked files and verifies the
required standard surfaces, manuscript section contract (no unresolved
placeholders), version consistency across manifests/citation/changelog, and
README/CI/docs presence. Run it with:

```bash
python -m pytest --noconftest tests/test_repository_standard.py -q
```

CI in `.github/workflows/` invokes this test in a `compliance` job alongside
version, manuscript, and API-doc checks.
