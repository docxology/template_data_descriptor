# Versioning and releases

## Development

Use calendar versions `YYYY.MM.DD[.N]` for the package, paper, intended
version and first planned changelog heading. Cite the commit used. The
[README](../../README.md) reports the current intended edition. The
[standalone guide](../../STANDALONE.md) records the exported snapshot
and its earlier development version.

The [0.2.0 notes](../releases/v0.2.0.md) describe the repository-standard
update. The most recent deposit is [0.1.0](https://zenodo.org/records/21298884).
Its [citation](../../CITATION.cff), [CodeMeta](../../codemeta.json) and
[Zenodo record](../../.zenodo.json) keep that edition's version.
The [concept DOI](https://doi.org/10.5281/zenodo.21298883) identifies the series.

## Check consistency

```bash
uv run --locked --extra dev python scripts/check_versioning.py --root .
```

A planned version can differ from the citation only with matching,
unchanged publication evidence. The check compares the exported records,
destination, repository and both DOIs. It verifies the local evidence
offline. Confirm any new deposit independently.

## Release checklist

1. Refresh the generated documentation, validate the manuscript and run the
   full test suite. Check the API reference with `python scripts/build_api_docs.py --check`.
2. Obtain maintainer approval for a release. Use the Template publisher to
   refresh the export and citation records together. Preserve existing tags
   and DOI records.
3. Record the actual release date and add release notes under `docs/releases/`.
   Confirm the package, citation and published versions agree.
