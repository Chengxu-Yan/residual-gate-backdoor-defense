# Results

All values come from our own runs on one aligned pipeline (BackdoorBench, commit f02e353).
Raw run directories are not included because of size; `code/export_tables.py` rebuilds every CSV
from the `record/` tree.

| File | Content |
|---|---|
| `main_matrix.csv` | Eight attacks × four classical defenses + proposed gated repair (post-defense ASR; BA for ANP/D), CIFAR-10 |
| `ablation_gate.csv` | ANP vs ungated repair vs gated repair, with residual `r_ANP` and gate decision (τ = 10%) |
| `recent_defenses.csv` | SAU (NeurIPS 2023) and FT-SAM (ICCV 2023), re-run on all eight attacks |
| `fp_nad.csv` | Fine-Pruning and NAD re-run on all eight attacks, with post-defense ASR/BA |
| `sau_repair.csv` | Repair-stage comparison: ANP vs fine-tuning vs SAU repair (Blended, FTrojan, LIRA) |
| `cross_dataset.csv` | BadNets on CIFAR-10 / CIFAR-100 / GTSRB |
| `cross_architecture.csv` | BadNets across six backbones |
| `defense_ba.csv` | Post-defense benign accuracy of every defense |
| `lira300.csv` | LIRA with the official 300-epoch schedule: attack, ANP, ours |
| `poison_rate.csv` | BadNets over poisoning rates 0.1%–20% |
| `seeds.csv` | Multi-seed study: BadNets/Blended (3 seeds), FTrojan/SIG/WaNet (2 seeds) |
| `adaptive_attack.csv` | Audit-set mismatch attempt: BadNets trained with trigger B, audited with trigger A |
| `ulrl.csv` | ULRL (TIFS 2025) re-run on four attacks (BadNets, Blended, FTrojan, LIRA) |
| `tau_sensitivity.csv` | Average post-defense ASR as a function of the gate threshold τ |

## Notes

- Gate rule: fine-tuning runs iff `r_ANP > 10%`, where `r_ANP` is the ASR of the ANP-pruned model on
  the audited poisoned set `D_p` (500 samples).
- The average improvement over eight attacks (13.03% → 0.96%) is driven by LIRA; on the other seven
  attacks the gate keeps the pruned model, so the result coincides with ANP. This is reported
  explicitly in the paper.
- SAU remains better on Blended and Input-aware; the gated defense is not uniformly better.
- DBD is a training-time defense and falls outside the post-hoc fixed-model threat model, so it was
  not included.
- Fine-Pruning restores the backdoor on FTrojan (100%); the gated defense keeps 0.01%. This is the
  clearest evidence that the gate is necessary.
