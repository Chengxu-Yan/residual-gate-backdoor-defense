# Reproduction guide

Verified on NVIDIA RTX 4090 (24 GB) and A100 (40 GB), Python 3.12, PyTorch 2.4.0 + CUDA 12.1,
torchvision 0.19.0, numpy 2.2. BackdoorBench commit `f02e353`.

## 0. Environment

```bash
git clone https://github.com/SCLBD/BackdoorBench.git
cd BackdoorBench
git checkout f02e353

# from this repository
git apply /path/to/setup/backdoorbench_patch.diff
pip install -r /path/to/requirements.txt
```

CIFAR-10 is downloaded by torchvision on the first run; if your network is slow, place
`cifar-10-python.tar.gz` under `data/cifar10/`.

## 1. Configs and the gated repair defense

```bash
bash /path/to/setup/make_configs.sh     # inside the BackdoorBench root
bash /path/to/code/make_combo.sh        # creates defense/combo.py (gated repair)
```

## 2. Main matrix: 8 attacks × 4 classical defenses

```bash
# attacks (each writes record/<name>/)
for a in badnet blended sig wanet inputaware bpp ftrojan; do
  python attack/$a.py --yaml_path config/attack/prototype/cifar10.yaml --save_folder_name ${a}
done
python attack/lira.py --yaml_path config/attack/lira/cifar10.yaml

# defenses (ABL, FT, ANP, NC)
python defense/abl.py --result_file badnet --yaml_path config/defense/abl/cifar10.yaml --dataset cifar10
python defense/ft.py  --result_file badnet --yaml_path config/defense/ft/cifar10_mid.yaml --dataset cifar10
python defense/anp.py --result_file badnet --yaml_path config/defense/anp/cifar10_mid.yaml --dataset cifar10
python defense/nc.py  --result_file badnet --yaml_path config/defense/nc/cifar10.yaml --dataset cifar10
```

## 3. Gated repair defense (ANP → gate → PPFT)

```bash
# 1) ANP first (writes record/<run>/defense/anp/defense_result.pt)
python defense/anp.py --result_file badnet --yaml_path config/defense/anp/cifar10_mid.yaml --dataset cifar10

# 2) gate: read r_ANP from the ANP output
python - <<'EOF'
import pandas as pd
r = pd.read_csv("record/badnet/defense/anp/anp_df_summary.csv").iloc[0]["test_asr"]
print("r_ANP =", r, "-> gate", "ON" if r > 0.10 else "OFF")
EOF

# 3) run PPFT only if the gate is ON; otherwise keep the ANP-pruned model
python defense/combo.py --result_file badnet --yaml_path config/defense/ft/cifar10_mid.yaml \
    --dataset cifar10 --init_model record/badnet/defense/anp/defense_result.pt
```

The gate is a decision, not a new network: if `r_ANP <= 10%`, the defended model is the ANP output.
On the main matrix this happens for seven of eight attacks; only LIRA (96.80%) and MobileNetV3
(27.56%) exceed the threshold.

## 4. Baselines on all eight attacks

```bash
# Fine-Pruning (unconditional prune + fine-tune)
python defense/fp.py --result_file badnet \
    --yaml_path config/defense/fp/cifar10.yaml --dataset cifar10

# NAD
python defense/nad.py --result_file badnet \
    --yaml_path config/defense/nad/cifar10.yaml --dataset cifar10

# SAU and FT-SAM (recent defenses)
python defense/sau.py    --result_file badnet --yaml_path config/defense/sau/cifar10.yaml --dataset cifar10
python defense/ft-sam.py --result_file badnet --yaml_path config/defense/ft-sam/cifar10.yaml --dataset cifar10
```

Results for these runs are in `results/fp_nad.csv` and `results/recent_defenses.csv`.

## 5. Repair-stage ablation (SAU repair variant)

The paper compares fine-tuning with an SAU-style unlearning repair on three attacks. The SAU repair
is run from the ANP-pruned model by adding an `--init_from` option to `defense/sau.py`, analogous to
`--init_model` in `code/make_combo.sh`. Results are in `results/sau_repair.csv`:
fine-tuning wins on FTrojan/LIRA, SAU repair wins on Blended, so fine-tuning is kept as the repair
stage.

## 6. Gate analysis

Run ANP for every attack (and for VGG19_bn / MobileNetV3, which ANP supports) and read
`anp_df_summary.csv`:

| attack–model | r_ANP | gate | final ASR |
|---|---|---|---|
| BadNets, Blended, SIG, WaNet, Input-aware, BPP, FTrojan | ≤ 5.79% | off | = ANP |
| LIRA | 96.80% | on | 0.28% |
| VGG19_bn | 0.08% | off | 0.08% |
| MobileNetV3 | 27.56% | on | 3.90% |

`results/ablation_gate.csv` contains the full table; `results/tau_sensitivity.csv` gives the average
ASR as a function of τ.

## 7. Poisoning-rate sweep (BadNets)

```bash
for r in 0.001 0.005 0.01 0.05 0.1 0.2; do
  sed "s/^pratio: .*/pratio: $r/" config/attack/prototype/cifar10.yaml \
      > config/attack/prototype/cifar10_p${r}.yaml
  python attack/badnet.py --yaml_path config/attack/prototype/cifar10_p${r}.yaml \
      --save_folder_name badnet_p${r}
done
```

## 8. Cross-architecture

```bash
# VGG19_bn / MobileNetV3 / ResNet34 / ResNet50 (configs created by make_configs.sh)
python attack/badnet.py --yaml_path config/attack/prototype/cifar10_vgg19bn.yaml --save_folder_name badnet_vgg19bn
python defense/ft.py  --result_file badnet_vgg19bn --yaml_path config/defense/ft/cifar10_vgg19bn.yaml --dataset cifar10
python defense/anp.py --result_file badnet_vgg19bn --yaml_path config/defense/anp/cifar10_mid_vgg19bn.yaml --dataset cifar10
```

ANP supports `preactresnet18`, `vgg19_bn`, `densenet161`, `mobilenet_v3_large`, `efficientnet_b3`,
`convnext_*`, and `vit_b_16`. It does **not** support `resnet34/50` or plain `vgg19`; for those we
report attack + FT only.

## 9. Multi-seed and adaptive attempt

```bash
# seeds 1 and 2 for BadNets / Blended / FTrojan / SIG / WaNet
python attack/badnet.py --yaml_path config/attack/prototype/cifar10.yaml \
    --save_folder_name badnet_s1 --random_seed 1
# then ANP on badnet_s1, etc.
```

The adaptive attempt (audit trigger A, deployed trigger B) is described in the paper and summarised in
`results/adaptive_attack.csv`; it is a negative result, not a full white-box evaluation.

## 10. Tables and figures

```bash
python code/export_tables.py --record record --out results
python code/make_figures.py            # writes figures (English labels, black-and-white)
```

## 11. Runtime

On one RTX 4090: attacks 6–15 min each, defenses 2–10 min each. The full 8×6 matrix plus sweeps fits
in about one day.
