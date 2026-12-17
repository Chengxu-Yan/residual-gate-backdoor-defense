# Results

| File | Content |
|---|---|
| `main_matrix.csv` | 8 attacks × 4 classical defenses: post-defense ASR / BA |
| `recent_defenses.csv` | SAU / FT-SAM results |
| `method_comparison.csv` | A (ANP), A+b′ (ungated), D (gated) |
| `poison_rate.csv` | BadNets under poisoning rates 0.1%–20% |

All values come from our own runs (see `docs/DATA_SOURCES.md`). Raw run directories are not
included because of their size; re-run the pipeline and use `code/export_tables.py` to rebuild.
