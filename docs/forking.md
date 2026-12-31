# Adapt the exemplar

Start with a checkout or fork of this standalone repository. If you maintain
the project inside the shared template, its
[copy helper](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/scripts/audit/copy_exemplar.py)
can create an exemplar-based workspace from a template checkout containing
the source project.

1. Update [the descriptor](../data/example_descriptor.json) with your dataset
   identity, license, file paths, media types, SHA-256 digests, row counts, field
   constraints, primary key, and provenance. Resolve file paths relative to the
   descriptor directory. Keep restricted bytes outside the public repository.
2. Keep this repository's export evidence together when you create an independent
   project. Save the exact upstream commit and retain its license and attribution.
   In your fork, archive both `.template-export.json` and
   `.template-publication-tree.json` outside the repository root alongside the
   matching `STANDALONE.md`, `pyproject.toml`, citation sidecars, changelog
   and configuration.
   Preserve their original bytes. Leave both records in place for a maintained
   publisher mirror.
3. Adapt [the live configuration](manuscript/config.yaml). Keep the manuscript
   directory and ordered files. The [example](manuscript/config.yaml.example)
   lists fields and omits the active standalone file list and pending version.
   Set your own authors, repository name and URL, and use your planned calendar
   version for the paper, package, changelog and citation. Update CodeMeta, Zenodo,
   the [domain profile](../domain_profile.yaml) and
   [experiment plan](../experiment_plan.yaml). Remove inherited deposition
   claims and use only identifiers issued to your project.
4. Adapt the fixture-specific tests and their negative controls to your records.
   In [the identity tests](../tests/test_release_identity.py), the `snapshot`
   fixture exercises the original publisher. Point that fixture and its version
   at the archived example for those regression tests. Keep the repository
   standard checks pointed at your live fork and verify that the
   [version command](guides/versioning-and-releases.md#check-consistency)
   rejects a stale citation. Run the [validation and regeneration commands](../README.md#tests)
   and follow the [manuscript guide](manuscript/README.md).

The metadata-only release manifest is a review artifact. A publication receipt
requires explicit owner attestation and an artifact digest matching the owner's
approval. The sample descriptor and the exemplar's DOI document the published
template. Your fork needs its own publication evidence.
