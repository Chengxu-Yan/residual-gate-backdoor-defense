# Results

All values come from our own runs (raw logs in `docs/DATA_SOURCES.md`).

| File | Content |
|---|---|
| `main_matrix.csv` | Eight attacks x four classical defenses + proposed `D` (post-defense ASR, BA for ANP/D), CIFAR-10 |
| `ablation_gate.csv` | A (ANP) vs ungated A+b' vs gated D, with residual estimate `r_ANP` and gate decision (tau = 10%) |
| `cross_dataset.csv` | BadNets on CIFAR-10 / CIFAR-100 / GTSRB |
| `cross_architecture.csv` | BadNets across five backbones |
| `recent_defenses.csv` | SAU (NeurIPS 2023) and FT-SAM (ICCV 2023) comparison |
| `poison_rate.csv` | BadNets over poisoning rates 0.1%-20% |

Notes:
- Gate rule: fine-tuning runs iff `r_ANP > 10%`, where `r_ANP` is the ASR of the ANP output on the poisoned validation set.
- DBD was not included (a single run exceeded 30 minutes on our hardware).
- Raw run directories are not included because of size; re-run the pipeline and use `code/export_tables.py`.
