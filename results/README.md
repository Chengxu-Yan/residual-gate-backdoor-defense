# Results

All values come from our own runs (raw logs in `docs/DATA_SOURCES.md`).

| File | Content |
|---|---|
| `main_matrix.csv` | Eight attacks x four classical defenses + proposed `D` (post-defense ASR, BA for ANP/D), CIFAR-10 |
| `ablation_gate.csv` | A (ANP) vs ungated A+b' vs gated D, with residual estimate `r_ANP` and gate decision (tau = 10%) |
| `cross_dataset.csv` | BadNets on CIFAR-10 / CIFAR-100 / GTSRB |
| `cross_architecture.csv` | BadNets across six backbones |
| `recent_defenses.csv` | SAU (NeurIPS 2023) and FT-SAM (ICCV 2023), both run on all eight attacks |
| `lira300.csv` | LIRA with the official 300-epoch schedule: attack, ANP, and ours |
| `poison_rate.csv` | BadNets over poisoning rates 0.1%-20% |
| `seeds.csv` | Multi-seed study: BadNets / Blended (3 seeds), FTrojan (2 seeds), attack ASR, ANP ASR, ANP BA |
| `adaptive_attack.csv` | Audit-set mismatch attempt: BadNets trained with trigger B, audited with trigger A |

Notes:
- Gate rule: fine-tuning runs iff `r_ANP > 10%`, where `r_ANP` is the ASR of the ANP output on the poisoned validation set.
- DBD is a training-time defense and falls outside the post-hoc fixed-model threat model, so it was not included.
- Raw run directories are not included because of size; re-run the pipeline and use `code/export_tables.py`.
