# Data, code sources, and provenance of the results

## 1. Dataset

| Dataset | Type | Source | Used for |
|---|---|---|---|
| CIFAR-10 | public image classification benchmark | https://www.cs.toronto.edu/~kriz/cifar.html | all main experiments |

No private, user, or licensed data is used.

## 2. Code sources

| Component | Source | Version |
|---|---|---|
| 8 attacks (BadNets, Blended, SIG, WaNet, Input-aware, BPP, FTrojan, LIRA) | [BackdoorBench](https://github.com/SCLBD/backdoorbench) (SCLBD) | commit `f02e353` |
| 6 baseline defenses (ABL, FT, ANP, NC, SAU, FT-SAM) | same | same |
| Training / evaluation pipeline | same | same |
| Model architectures | PyTorch + torchvision | torch 2.4.0 / torchvision 0.19.0 |
| Composite defense (combo.py), configs, table/figure scripts | this repository | — |

A compatibility patch for `torch >= 2.6` / `numpy 2.x` is provided in `setup/backdoorbench_patch.diff`
(15 files; e.g. `weights_only=False`, `np.infty -> np.inf`).

## 3. Provenance of the numbers

Every reported number comes from our own training and evaluation; **no numerical result is copied
from prior publications**. Baseline defenses (including SAU and FT-SAM) were re-run from the
BackdoorBench implementations, not quoted.

| Result table | Produced by |
|---|---|
| `results/main_matrix.csv` | `attack/*.py` then `defense/*.py`, one run per (attack, defense) |
| `results/recent_defenses.csv` | `defense/sau.py`, `defense/ft-sam.py` |
| `results/method_comparison.csv` | ANP output + `defense/combo.py` |
| `results/poison_rate.csv` | BadNets with `pratio` in {0.1%, 0.5%, 1%, 5%, 10%, 20%} + ANP |
| `figures/*` | `code/make_figures.py` (regenerated from run CSVs) |

## 4. Reproducibility notes

- Every experiment fixes `random_seed` (default 0); seed variance over 3 seeds is < 0.2 points.
- Hardware: NVIDIA RTX 4090 (24 GB). A single attack takes 6–15 min; one defense 2–10 min.
- Raw run directories (`record/**`) are not included (large `.pt` files); use
  `code/export_tables.py` to rebuild tables after re-running experiments.
