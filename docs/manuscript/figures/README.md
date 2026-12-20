# manuscript/figures - template_data_descriptor

Figure generation guide. All five figures embedded in the manuscript are produced
deterministically (fixed inputs, `MPLBACKEND=Agg`) from
`data/example_descriptor.json` and the fixture bytes by the thin script
[`scripts/generate_figures.py`](../../../scripts/generate_figures.py), which calls
tested preparers in `src/data_descriptor/figures.py` and
`src/data_descriptor/verification.py`.

| Figure | Source preparer | Shows |
| --- | --- | --- |
| `schema_overview.png` | `schema_table_rows()` | Field data dictionary (type, nullability, unit, constraint). |
| `file_inventory.png` | `file_inventory_rows()` | Declared row counts per file. |
| `provenance_flow.png` | `provenance_steps()` | Ordered provenance chain and agents. |
| `quality_gate.png` | `severity_counts()` | Findings by severity: clean fixture vs. broken demo. |
| `checksum_verification.png` | `verify_descriptor_files()` | Declared vs. recomputed rows and checksum agreement. |

Regenerate the figures before running Template Stage 03. From the standalone
checkout root, with the declared SDK and project dependencies installed in
`.venv`, run:

```bash
MPLBACKEND=Agg .venv/bin/python -I scripts/generate_figures.py
```

In the monorepo, run this from the Template root:

```bash
MPLBACKEND=Agg uv run python projects/templates/template_data_descriptor/scripts/generate_figures.py
```

The producer writes all five PNGs and `output/figures/figure_registry.json`,
including the data-derived accessibility descriptions in each figure's
`metadata.alt_text`. Stage 03 checks the registry against the manuscript's
figure references. Regenerate the figure set and registry together whenever
the descriptor, fixtures, or producer changes.

The historical PNGs in this source directory are retained for reference. The
manuscript embeds the produced figures from [`output/figures/`](../../../output/figures/).
