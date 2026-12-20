# Provenance {#sec:provenance}

The descriptor’s `provenance` list declares an ordered chain of steps for the
release. The synthetic example records a step name, agent and description for
each entry. A declared step describes the workflow. A run receipt records
what was executed.
[@fig:provenance_flow] renders that chain via `provenance_steps()` in
`src/data_descriptor/figures.py`.

![Provenance chain: four declared steps from collection to packaging, from `provenance_steps()`. Each box names a step and its agent. The diagram represents the declaration.](../../output/figures/provenance_flow.png){#fig:provenance_flow}

## Methods: the provenance chain

The shipped descriptor records these four steps for the demonstration
workflow.

1. **collect** — a synthetic fixture generator emits the deterministic
   measurement and subject tables.
2. **clean** — identifiers are normalized and the measurement range is bounded.
3. **validate** — `build_descriptor_report()` reports structural errors and
   warnings from the descriptor. Errors make the report invalid.
   `verify_descriptor_files()` separately returns digest and row-count results
   for the available files. The caller decides which results block release.
   The checksum and row-count negative controls in `tests/test_verification.py`
   exercise those outcomes with temporary data files.
4. **package** — the report producer writes the metadata-only release manifest
   from the descriptor. Use structural and file verification results together
   when determining whether to release the dataset.

## Why depth matters

The validator treats provenance shorter than two steps as a warning — a release
that records only “we have the data” but not “how it was produced and checked” is
thinner than a reusable descriptor should be. The four-step chain here pairs a
collection origin with declared validation and packaging steps. The structural
check does not define a complete step schema or verify execution. For a real
dataset, record concrete tool versions and operator identities with evidence
of the steps that actually ran.
