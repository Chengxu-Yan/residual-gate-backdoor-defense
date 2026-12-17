# Reproduction guide

Tested on: RTX 4090 (24 GB), PyTorch 2.4.0 + CUDA 12.1, torchvision 0.19.0, numpy 2.2.x,
Python 3.12. BackdoorBench commit `f02e353`.

## 0. Environment

```bash
git clone https://github.com/SCLBD/backdoorbench.git
cd backdoorbench
git checkout f02e353

# from this repository
git apply /path/to/setup/backdoorbench_patch.diff
pip install -r <(grep -v '^#' /path/to/setup/pip_freeze.txt)   # or install manually:
pip install kornia==0.8.3 pytorch_wavelets PyWavelets scikit-image pyyaml tqdm matplotlib \
            opencv-python pandas scipy scikit-learn tensorboard seaborn timm thop tabulate
```

CIFAR-10 is downloaded automatically by torchvision on the first run (place it under `data/cifar10`
if your network is slow).

## 1. Generate configs and the composite defense

```bash
bash /path/to/setup/make_configs.sh     # inside the BackdoorBench root
bash /path/to/code/make_combo.sh        # creates defense/combo.py
```

## 2. Main matrix: 8 attacks × 4 classical defenses

```bash
# attacks (each writes record/<name>/)
for a in badnet blended sig wanet inputaware bpp ftrojan; do
  python attack/$a.py --yaml_path config/attack/prototype/cifar10.yaml --save_folder_name ${a}
done
python attack/lira.py --yaml_path config/attack/lira/cifar10.yaml     # sample-bound trigger

# defenses (ABL, FT, ANP, NC)
python defense/abl.py  --result_file badnet --yaml_path config/defense/abl/cifar10.yaml  --dataset cifar10
python defense/ft.py   --result_file badnet --yaml_path config/defense/ft/cifar10_mid.yaml  --dataset cifar10
python defense/anp.py  --result_file badnet --yaml_path config/defense/anp/cifar10_mid.yaml --dataset cifar10
python defense/nc.py   --result_file badnet --yaml_path config/defense/nc/cifar10.yaml   --dataset cifar10
```

## 3. Composite defense D (A + b′ + c′)

```bash
# 1) ANP first (gives record/<run>/defense/anp/defense_result.pt)
python defense/anp.py --result_file badnet --yaml_path config/defense/anp/cifar10_mid.yaml --dataset cifar10

# 2) gate: read r_ANP from the ANP output
python - <<'EOF'
import pandas as pd
r = pd.read_csv("record/badnet/defense/anp/anp_df_summary.csv").iloc[0]["test_asr"]
print("r_ANP =", r, "-> gate", "ON" if r > 0.10 else "OFF")
EOF

# 3) apply PPFT only if the gate is ON (LIRA, MobileNetV3); otherwise keep M_A
python defense/combo.py --result_file badnet --yaml_path config/defense/ft/cifar10_mid.yaml \
    --dataset cifar10 --init_model record/badnet/defense/anp/defense_result.pt
```

## 4. Gate analysis

Run ANP for every attack (and for VGG19_bn / MobileNetV3, which ANP supports) and read
`anp_df_summary.csv`:

| attack-model | r_ANP | gate | final ASR |
|---|---|---|---|
| BadNets, Blended, SIG, WaNet, Input-aware, BPP, FTrojan | ≤ 5.79% | off | = ANP |
| LIRA | 96.80% | on | 0.28% |
| VGG19_bn | 0.08% | off | 0.08% |
| MobileNetV3 | 27.56% | on | 3.90% |

## 5. Poisoning-rate sweep (BadNets)

```bash
for r in 0.001 0.005 0.01 0.05 0.1 0.2; do
  sed "s/^pratio: .*/pratio: $r/" config/attack/prototype/cifar10.yaml \
      > config/attack/prototype/cifar10_p${r}.yaml
  python attack/badnet.py --yaml_path config/attack/prototype/cifar10_p${r}.yaml \
      --save_folder_name badnet_p${r}
done
```

## 6. Cross-architecture

```bash
# VGG19 / VGG19_bn / MobileNetV3 / ResNet34 / ResNet50 (configs created by make_configs.sh)
python attack/badnet.py --yaml_path config/attack/prototype/cifar10_vgg19bn.yaml --save_folder_name badnet_vgg19bn
python defense/ft.py  --result_file badnet_vgg19bn --yaml_path config/defense/ft/cifar10_vgg19bn.yaml  --dataset cifar10
python defense/anp.py --result_file badnet_vgg19bn --yaml_path config/defense/anp/cifar10_mid_vgg19bn.yaml --dataset cifar10
```

Note: ANP supports `preactresnet18`, `vgg19_bn`, `densenet161`, `mobilenet_v3_large`,
`efficientnet_b3`, `convnext_*`, `vit_b_16`. It does **not** support `resnet34/50` or plain `vgg19`;
for those models only attack + FT are reported.

## 7. Tables and figures

```bash
python code/export_tables.py --record record --out results
python code/make_figures.py            # writes 6 figures (English labels, 300 DPI)
```

## 8. Runtime

On one RTX 4090: attacks 6–15 min each, defenses 2–10 min each. The full 8×6 matrix plus sweeps
runs in about one day.
