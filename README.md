# Failure Conditions of Backdoor Defenses: A Map and a Gated Repair Defense

Official code, configurations, figures, and result tables for the paper:

> **Failure Conditions of Backdoor Defenses: A Map and a Gated Repair Defense**
>
> Chengxu Yan, Junrui Liu, Bo Gao, Zichen Li
> School of Information Engineering, Beijing Institute of Graphic Communication

This repository contains (i) the **gated repair defense** implemented on top of
[BackdoorBench](https://github.com/SCLBD/BackdoorBench), (ii) the scripts used for all experiments,
and (iii) every result table and figure reported in the paper.

---

## Abstract

Backdoor defenses are usually applied unconditionally: a model is pruned, fine-tuned, or distilled,
and the result is assumed to be clean. We show that this assumption fails. Across eight attacks and
six defenses on one aligned pipeline, every classical defense breaks on the trigger family that
contradicts its assumption, and the failure region also depends on the model architecture. We turn
this failure map into a gated repair defense: prune, estimate the residual attack success rate on a
small audited set of poisoned samples, and run a short clean fine-tuning repair only when the
residual is high. The key observation is that repair is only safe when the residual risk is
measurable and high. Unconditional repair can revive a backdoor that pruning has already removed,
and Fine-Pruning, the closest prior work, restores the backdoor on FTrojan while the gated defense
does not. On seven of eight attacks the gate keeps the pruned model; the average reduction from
13.03% to 0.96% is driven by LIRA, which we use as a stress case. The decision is stable over a wide
threshold range.

---

## Method at a glance

| Stage | Component | Role |
|---|---|---|
| 1 | **Adversarial Neuron Pruning (ANP)** | prunes neurons that are sensitive to adversarial weight perturbation |
| 2 | **Residual Backdoor Gate (RBG)** | estimates `r_ANP = ASR_{D_p}(M_A)` on a small audited set and decides whether to repair |
| 3 | **Post-Pruning Fine-Tuning (PPFT)** | 20-epoch clean fine-tuning, executed only when `r_ANP > 蟿` |

**Repair-admission principle.** Run the repair step only when the residual backdoor risk exceeds the
risk that repair itself introduces; otherwise return the pruned model. The gate reuses a quantity
ANP already computes, so it needs no extra training and no knowledge of the attack type. We use
`蟿 = 10%`; any `蟿` between 10% and 27% gives the same decisions on our matrix.

![Framework](figures/fig3_1_framework.png)

---

## Key results (CIFAR-10, PreAct-ResNet18, 10% poisoning)

### Post-defense ASR (%), lower is better

| Attack | Baseline | ABL | FT | ANP | NC | SAU | FT-SAM | **Ours** |
|---|---|---|---|---|---|---|---|---|
| BadNets | 94.52 | 20.87 | 1.71 | 0.04 | 1.18 | 0.98 | 1.76 | **0.04** |
| Blended | 99.58 | 6.04 | 95.34 | 5.79 | 99.58 | 3.14 | 12.89 | **5.79** |
| SIG | 97.92 | 0.00 | 2.97 | 0.12 | 97.92 | 2.00 | 0.41 | **0.12** |
| WaNet | 90.58 | 1.31 | 5.59 | 0.22 | 0.40 | 0.97 | 0.64 | **0.22** |
| Input-aware | 94.07 | 92.49 | 45.56 | 0.79 | 96.08 | 0.43 | 2.58 | **0.79** |
| BPP | 99.91 | 99.99 | 2.34 | 0.46 | 1.40 | 1.70 | 1.87 | **0.46** |
| FTrojan | 100.00 | 0.34 | 100.00 | 0.01 | 0.91 | 2.09 | 18.78 | **0.01** |
| LIRA | 70.06 | 鈥?| 0.28 | 96.80 | 0.62 | 2.56 | 5.48 | **0.28** |
| **Average** | 93.33 | 31.58 | 31.72 | 13.03 | 37.26 | 1.73 | 5.55 | **0.96** |

SAU remains better on Blended and Input-aware; the average advantage of the gated defense is driven
by LIRA, which is used as a stress case rather than a faithful baseline. All numbers are re-runs on
one pipeline with aligned data splits and budgets.

### Comparison with the closest repair baselines (all eight attacks)

| Attack | FP ASR | FP BA | NAD ASR | NAD BA | Ours ASR | Ours BA |
|---|---|---|---|---|---|---|
| BadNets | 1.41 | 92.04 | 1.68 | 89.94 | **0.04** | 83.60 |
| Blended | 17.38 | 92.26 | 50.18 | 92.01 | **5.79** | 85.60 |
| SIG | 1.30 | 90.20 | 4.18 | 89.53 | **0.12** | 82.10 |
| WaNet | 0.66 | 93.09 | 1.54 | 93.03 | **0.22** | 85.10 |
| Input-aware | 13.21 | 93.01 | 98.59 | 93.18 | **0.79** | 90.70 |
| BPP | 6.96 | 93.25 | 2.16 | 93.02 | **0.46** | 83.90 |
| FTrojan | 100.00 | 92.64 | 55.90 | 91.73 | **0.01** | 88.70 |
| LIRA | 0.49 | 84.61 | 1.90 | 82.48 | **0.28** | 91.30 |

Fine-Pruning (unconditional prune + fine-tune) restores the backdoor on FTrojan (100%), while the
gated defense keeps 0.01%. The price of the gate is lower benign accuracy on attacks where the gate
keeps the pruned model; we report it rather than hide it.

### Repair-stage comparison (route-1 ablation)

| Attack | ANP | + Fine-tuning (ours) | + SAU repair |
|---|---|---|---|
| Blended | 5.79 | 5.79 | **1.10** |
| FTrojan | 0.01 | **0.01** | 10.80 |
| LIRA | 96.80 | **0.28** | 8.48 |

SAU repair helps Blended but hurts FTrojan and LIRA, so fine-tuning is kept as the repair stage.
The average improvement is driven by LIRA; this is reported explicitly in the paper.

### Comparison with a 2025 repair baseline (ULRL, TIFS 2025)

ULRL is the closest recent repair method: it uses 1% clean data and no audited poisoned set. We re-run
it on four attacks with its official code.

| Attack | Attack ASR | Attack BA | ULRL ASR | ULRL BA | Ours ASR | Ours BA |
|---|---|---|---|---|---|---|
| BadNets | 94.57 | 91.74 | 1.63 | 88.42 | **0.04** | 83.60 |
| Blended | 99.71 | 93.36 | **0.38** | 91.10 | 5.79 | 85.60 |
| FTrojan | 100.00 | 93.34 | 99.54 | 90.65 | **0.01** | 88.70 |
| LIRA | 84.70 | 38.26 | **0.19** | 82.51 | 0.28 | 91.30 |

ULRL is stronger on Blended and LIRA; the gated defense is stronger on BadNets and FTrojan, where
ULRL fails on the frequency-domain trigger (99.54%). Neither method dominates: the gate needs a small
audited poisoned set, while ULRL needs only clean data.

### Why other 2024–2026 methods are not in the matrix

The matrix is restricted to defenses that take one trained model and return a repaired model.

| Method | Year / venue | Setting | Why not in the matrix |
|---|---|---|---|
| VIBE | ICCV 2025 | training-time sealing | requires retraining from scratch |
| PSBD | CVPR 2025 | inference-time detection | returns a flag, not a repaired model |
| DISTIL | ICCV 2025 | inference-time detection | returns a flag, not a repaired model |
| Fed-LSAE | 2024 | federated learning | multiple clients, no single trained model |
| WeiDetect | 2025 | federated learning | multiple clients, no single trained model |
| SAB | 2026 | attack | not a defense |
| DBD | 2022 | training-time decoupling | retraining from scratch |
| Isolate Trigger | 2025 | detection + unlearning repair | detection stage not integrated |
| Invertible pruning masks | 2025 | pruning-based repair | bi-level procedure not integrated |
| TAC reconstruction | 2025 | latent-representation repair | implementation not integrated |
| ULRL | TIFS 2025 | clean-data repair | re-run on four attacks |

### Gate sensitivity

`蟿 鈭?[10%, 27%]` gives identical decisions. The lower edge is the observed maximum non-triggered
residual (5.79%, Blended), which varies with the seed; `蟿 = 10%` is therefore an operating point, not
a universal constant. See `results/tau_sensitivity.csv` and `figures/fig_tau_sensitivity.png`.

### Multi-seed summary

| Attack | Seeds | Attack ASR (%) | ANP ASR (%) | ANP BA (%) |
|---|---|---|---|---|
| BadNets | 0,1,2 | 94.93 卤 0.41 | 0.02 卤 0.02 | 85.14 卤 1.88 |
| Blended | 0,1,2 | 99.79 卤 0.18 | 4.09 卤 1.49 | 86.21 卤 1.57 |
| FTrojan | 0,1 | 100.00 卤 0.00 | 0.12 卤 0.11 | 88.18 卤 0.52 |
| SIG | 0,2 | 97.75 卤 0.25 | 0.80 卤 0.96 | 80.22 卤 2.66 |
| WaNet | 0,2 | 94.56 卤 5.63 | 0.63 卤 0.58 | 85.46 卤 0.51 |

### Adaptive attempt (negative result)

BadNets trained with trigger B (bottom-right patch, ASR 95.33%, BA 91.43%) and audited with a
different trigger A (top-left): ANP pruned with the A audit set, the residual on A was 5.18% (below
`蟿`), the gate closed, and the pruned model was returned (BA 87.24%). Trigger B also stopped working
(ASR 4.06%). A white-box search for a trigger pair that survives the gate is future work.

---

## Repository layout

```
setup/        BackdoorBench patch, environment notes, generated configs
code/         gated repair defense, table export, figure generation
results/      every result table (CSV) + index
figures/      paper figures (black-and-white, 600 dpi)
docs/         data sources and step-by-step reproduction
```

## Quick start

```bash
# 1. BackdoorBench at commit f02e353
git clone https://github.com/SCLBD/BackdoorBench.git
cd BackdoorBench && git checkout f02e353
git apply ../setup/backdoorbench_patch.diff

# 2. environment
pip install -r requirements.txt

# 3. run one attack, then the defense
python attack/badnet.py --yaml_path config/attack/prototype/cifar10.yaml \
  --patch_mask_path resource/badnet/trigger_image.png --save_folder_name badnet_base
python defense/anp.py --result_file badnet_base \
  --yaml_path config/defense/anp/cifar10.yaml --dataset cifar10
```

The gate and the repair stage are documented in `code/README.md` and `docs/REPRODUCE.md`.

## Data and code availability

All experiments use public benchmarks (CIFAR-10, CIFAR-100, GTSRB). Result tables are in `results/`;
raw run directories are not included because of size, but `code/export_tables.py` rebuilds every CSV
from the `record/` tree.

## Citation

If you use this code or these results, please cite the paper (see `CITATION.cff`):

```bibtex
@article{yan2026gatedrepair,
  title   = {Failure Conditions of Backdoor Defenses: A Map and a Gated Repair Defense},
  author  = {Yan, Chengxu and Liu, Junrui and Gao, Bo and Li, Zichen},
  year    = {2026},
  note    = {Manuscript}
}
```

## License

MIT License. See `LICENSE`.

---

## 涓枃璇存槑

- 鏂规硶锛欰NP 鍓灊 鈫?鍦ㄥ皬鍨嬪璁￠泦涓婁及璁℃畫浣欐敾鍑绘垚鍔熺巼 `r_ANP` 鈫?浠呭綋 `r_ANP > 蟿` 鏃舵墽琛?20 杞共鍑€寰皟銆?- 鏍稿績缁撹锛氭棤鏉′欢淇浼氭妸宸插壀闄ょ殑鍚庨棬鈥滀慨鍥炴潵鈥濓紙FTrojan 浠?0.01% 鍗囧埌 10.87%锛夛紱闂ㄦ帶鍚庝繚鎸?0.01%銆?- 璇氬疄璇存槑锛歀IRA 鏄帇鍔涙祴璇曟渚嬶紝骞冲潎鎻愬崌涓昏鐢卞畠椹卞姩锛汼AU 鍦?Blended/Input-aware 涓婃洿濂斤紱鐧界洅鑷€傚簲鏀诲嚮鏈仛锛屼粎鎶ュ憡涓€娆″璁¤Е鍙戝櫒閿欓厤鐨勮礋缁撴灉銆?- 鏁版嵁涓庣粨鏋滐細`results/` 涓嬪叏閮?CSV 鍙洿鎺ュ鐜拌鏂囪〃鏍硷紱鍥惧湪 `figures/`銆?