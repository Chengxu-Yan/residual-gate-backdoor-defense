# Residual-Gated Pruning and Fine-Tuning for Backdoor Defense

Official code and results for the paper:

> **Residual-Gated Pruning and Fine-Tuning for Backdoor Defense**

This repository contains (i) the composite defense **D = A + b′ + c′** implemented on top of
[BackdoorBench](https://github.com/SCLBD/backdoorbench), (ii) the configuration scripts used for all
experiments, and (iii) the result tables reported in the paper.

## Method at a glance

| Component | Name | Role |
|---|---|---|
| A | Adversarial Neuron Pruning (ANP) | base defense: removes shared backdoor neurons |
| b′ | Post-Pruning Fine-Tuning (PPFT) | repairs accuracy damage and residual backdoor after pruning |
| c′ | Residual Backdoor Gate (RBG) | applies b′ only when `r_ANP = ASR_{D_p}(M_A) > τ` |

The gate reuses a quantity ANP already computes (the ASR of its pruned output on the poisoned
validation set), so **no extra prior or attacker information is required**. We use τ = 10%.

## Key results

Post-defense ASR (%) on CIFAR-10 with PreAct-ResNet18; lower is better.

| Attack | Baseline | ABL | FT | ANP (A) | NC | SAU | **D (ours)** |
|---|---|---|---|---|---|---|---|
| BadNets | 94.52 | 20.87 | 1.71 | 0.04 | 1.18 | 0.98 | **0.04** |
| Blended | 99.58 | 6.04 | 95.34 | 5.79 | 99.58 | 3.14 | **5.79** |
| SIG | 97.92 | 0.00 | 2.97 | 0.12 | 97.92 | 2.00 | **0.12** |
| WaNet | 90.58 | 1.31 | 5.59 | 0.22 | 0.40 | 0.97 | **0.22** |
| Input-aware | 94.07 | 92.49 | 45.56 | 0.79 | 96.08 | 0.43 | **0.79** |
| BPP | 99.91 | 99.99 | 2.34 | 0.46 | 1.40 | 1.70 | **0.46** |
| FTrojan | 100.00 | 0.34 | 100.00 | 0.01 | 0.91 | 2.09 | **0.01** |
| LIRA | 70.06 | — | 0.28 | 96.80 | 0.62 | 2.56 | **0.28** |
| **Average** | — | 31.58 | 31.72 | 13.03 | 37.26 | 1.73 | **0.96** |

Gate decisions (10 attack–model combinations, τ = 10%): only LIRA (96.80%) and MobileNetV3 (27.56%)
exceed τ; 10/10 decisions are correct.

Cross-architecture (BadNets): PreAct-ResNet18 94.52 → 0.04, ResNet34/50 and plain VGG19 are not
supported by ANP, VGG19_bn 96.26 → 0.08, MobileNetV3 94.40 → 3.90.

## Cross-dataset results (BadNets, 10% poisoning)

| Dataset | Attack ASR | A (ANP) ASR | D ASR |
|---|---|---|---|
| CIFAR-10 | 94.52 | 0.04 | **0.04** |
| CIFAR-100 | 86.12 | 0.00 | **0.00** |
| GTSRB | 94.87 | 0.53 | **0.53** |

## Results at a glance

| Dataset | Attack ASR | ANP (A) | D (ours) |
|---|---|---|---|
| CIFAR-10 | 94.52 | 0.04 | **0.04** |
| CIFAR-100 | 86.12 | 0.00 | **0.00** |
| GTSRB | 94.87 | 0.53 | **0.53** |

Averaged over eight attacks on CIFAR-10: ANP 13.03 -> gated D **0.96** (ungated A+b' 3.70).
Full tables: `results/` (see `results/README.md`). Gate rule: fine-tune iff `r_ANP > 10%`.


## Multi-seed results / 多随机种子结果

Attack ASR and post-ANP ASR over seeds (CIFAR-10, 10% poisoning, PreAct-ResNet18). In every run the
residual estimate stays below tau = 10%, so the gate closes and the proposed method coincides with ANP.

| Attack | Seeds | Attack ASR (%) | ANP ASR (%) | ANP BA (%) |
|---|---|---|---|---|
| BadNets | 0,1,2 | 94.93 +/- 0.41 | 0.02 +/- 0.02 | 85.14 +/- 1.88 |
| Blended | 0,1,2 | 99.79 +/- 0.18 | 4.09 +/- 1.49 | 86.21 +/- 1.57 |
| FTrojan | 0,1 | 100.00 +/- 0.00 | 0.12 +/- 0.11 | 88.18 +/- 0.52 |

Raw values / 原始数据：`results/seeds.csv`.

**中文说明**：在 CIFAR-10、10% 毒化率、PreAct-ResNet18 下，对 BadNets 与 Blended 各跑 3 个随机种子、FTrojan 跑 2 个种子。每次运行的残余估计 $r_{ANP}$ 都低于门控阈值 $\tau=10\%$，因此门控关闭、方法退化为 ANP，与论文表 8 一致。三种子间攻击 ASR 波动小于 0.5 个百分点，ANP 后 ASR 波动小于 2.2 个百分点，说明门控决策稳定；波动主要来自基座防御的残余，而不是决策本身。

## Adaptive attempt: mismatched audit trigger / 自适应攻击尝试：审计集触发器错配（负结果）

We trained a BadNets model with a bottom-right patch trigger B (attack ASR 95.33%, BA 91.43%) and ran the
defense with an audit set built from a different trigger A (top-left). ANP pruned with the A audit set and
the residual on A was 5.18% (below tau), so the gate closed and the pruned model (BA 87.24%) was returned.
The B trigger also stopped working (ASR 4.06%): neuron importance learned from one patch trigger transferred
to another patch position, so a simple audit-set mismatch did not evade the gate. A white-box search for a
trigger pair that survives the gate remains future work.

Raw values / 原始数据：`results/adaptive_attack.csv`.

**中文说明**：攻击者用右下角触发器 B 训练 BadNets 后门（攻击 ASR 95.33%、BA 91.43%），防御方审计到的样本却带左上角触发器 A。ANP 按 A 剪枝后，A 上残余 ASR 为 5.18%（低于 $\tau=10\%$），门控关闭并原样返回剪枝模型（BA 87.24%）。结果是 B 触发器也失效（ASR_B = 4.06%）：从一个 patch 触发器学到的神经元重要度可以迁移到另一个 patch 位置，因此“审计集换触发器”这种简单规避没有绕过门控。白盒搜索能同时存活于剪枝与门控的触发器对，仍留作未来工作。

## Repository layout

```
├── setup/
│   ├── backdoorbench_patch.diff   # patch for BackdoorBench (torch>=2.6 / numpy 2.x compatibility)
│   ├── pip_freeze.txt             # tested environment
│   ├── SETUP_NOTES.md             # environment notes
│   └── make_configs.sh            # exact sed commands used to generate all YAML configs
├── code/
│   ├── combo.py                   # composite defense D (ANP → gate → PPFT)
│   ├── export_tables.py           # rebuild result CSVs from raw run directories
│   └── make_figures.py            # regenerate all figures (English labels)
├── results/                       # result tables reported in the paper
├── figures/                       # figures (300 DPI)
└── docs/
    ├── DATA_SOURCES.md            # datasets, code sources, and provenance of every number
    └── REPRODUCE.md               # step-by-step reproduction
```

## Quick start

```bash
# 1. clone BackdoorBench and apply our compatibility patch
git clone https://github.com/SCLBD/backdoorbench.git
cd backdoorbench && git checkout f02e353
git apply ../setup/backdoorbench_patch.diff

# 2. install dependencies
pip install -r <(grep -v '^#' ../setup/pip_freeze.txt)   # or use your own env

# 3. generate the YAML configs used in the paper
bash ../setup/make_configs.sh

# 4. copy the composite defense into BackdoorBench
cp ../code/combo.py defense/

# 5. run one attack, then the composite defense
python attack/badnet.py --yaml_path config/attack/prototype/cifar10.yaml --save_folder_name badnet
python defense/anp.py  --result_file badnet --yaml_path config/defense/anp/cifar10_mid.yaml --dataset cifar10
python defense/combo.py --result_file badnet --yaml_path config/defense/ft/cifar10_mid.yaml \
    --dataset cifar10 --init_model record/badnet/defense/anp/defense_result.pt
```

See `docs/REPRODUCE.md` for the full pipeline (8 attacks × 6 defenses, gate analysis, poisoning
rate sweep, seeds, cross-architecture).

## Datasets

CIFAR-10 (main experiments), CIFAR-100 and GTSRB (cross-dataset validation).
The latter two are rebuilt from HuggingFace mirrors; see `docs/DATA_SOURCES.md` and
`code/prepare_datasets/` for the conversion scripts.

## Data and code sources

- Dataset: **CIFAR-10** (public, https://www.cs.toronto.edu/~kriz/cifar.html).
- Attacks and baseline defenses: **[BackdoorBench](https://github.com/SCLBD/backdoorbench)**, commit `f02e353` (SCLBD).
- Model architectures: PyTorch / torchvision implementations.
- Everything in `results/` and `figures/` is produced by our own training and evaluation;
  no numbers are copied from prior papers.

See `docs/DATA_SOURCES.md` for the provenance of each table.

## Ethics

This work studies backdoor attacks and defenses for defensive purposes. All experiments use public
benchmark data and locally trained models; no real system or user data is attacked. The attack
implementations are taken from published literature (via BackdoorBench); we do not propose a new
attack. Please use this code only in controlled, authorized environments.

## License

Our code (`code/`, `setup/`) is released under the MIT License (see `LICENSE`).
BackdoorBench is used as an external dependency and remains under its own license.

## Citation

```bibtex
@article{yan2026residual,
  title   = {Residual-Gated Pruning and Fine-Tuning for Backdoor Defense},
  author  = {Yan, Chengxu},
  journal = {Under review},
  year    = {2026}
}
```

## Contact

Chengxu Yan, Beijing Institute of Graphic Communication (e-mail: 1718195923@qq.com).
Please open an issue for questions about reproduction.

## Stronger LIRA configuration (300 epochs)

`results/lira300.csv` reports the official 300-epoch LIRA schedule (50 generator/model epochs
followed by 250 model-only epochs), a stronger attack than the 20/100-epoch runs:

| Stage | BA | ASR |
|---|---|---|
| Attack | 52.12 | 82.18 |
| ANP | 16.04 | **96.36** |
| D (ours) | **91.86** | **0.13** |

ANP still fails and the residual gate still triggers repair, so the failure mode and the remedy
are unchanged by attack strength.

## Evaluation budgets and benign accuracy

- ANP and PPFT use 20 epochs each; SAU and FT-SAM use the default BackdoorBench budgets
  (100 training epochs, 5% clean-data ratio), so the recent defenses are not budget-limited.
- `results/defense_ba.csv` reports post-defense benign accuracy (and ASR) for the defenses
  and attacks where our run completed; entries not listed were not measured.
- The main matrix is single-seed except for the BadNets seed check (Table 8 in the paper).
- The LIRA reproduction does not recover the high-accuracy regime of the original attack;
  the LIRA row is used as a failure case for the gate, not as a tuned attack baseline.
