# Code

This folder contains the scripts used for the paper's experiments and figures. The defense itself is
the **gated repair defense**: ANP pruning → residual backdoor gate → post-pruning fine-tuning
(PPFT). `combo.py` is generated from BackdoorBench's `ft.py` by `make_combo.sh`; it is not shipped
as a standalone file because it must live inside the BackdoorBench tree.

| File | Purpose |
|---|---|
| `make_combo.sh` | build `defense/combo.py` (gated repair) from BackdoorBench's `ft.py` |
| `export_tables.py` | rebuild `results/*.csv` from raw `record/` run directories |
| `make_figures.py` | regenerate the figures (English labels, black-and-white) |
| `run_multi_dataset.sh` | run the cross-dataset study (CIFAR-10 / CIFAR-100 / GTSRB) |
| `prepare_datasets/` | rebuild CIFAR-100 and GTSRB from public mirrors |

## What `make_combo.sh` changes

1. copies `defense/ft.py` to `defense/combo.py`;
2. writes outputs under `record/<run>/defense/combo/`;
3. adds `--init_model` so fine-tuning starts from the ANP-pruned model instead of the poisoned model.

## Gate and repair

For a run directory `record/<run>/`:

1. run `defense/anp.py` → `defense/anp/defense_result.pt` and `anp_df_summary.csv`;
2. read `r_ANP = test_asr` from `anp_df_summary.csv`;
3. if `r_ANP > 0.10`, run `defense/combo.py --init_model record/<run>/defense/anp/defense_result.pt`;
   otherwise keep the ANP-pruned model.

The 10% threshold is an operating point: any threshold in 10%–27% gives the same decisions on the
matrix in `results/`. When the ANP sweep has no threshold satisfying its relative accuracy tolerance,
ANP returns the unpruned model; this is documented in the paper for LIRA.

## Running

All scripts except `make_figures.py` assume the BackdoorBench repository as the working directory.
See `docs/REPRODUCE.md` for the full sequence.
