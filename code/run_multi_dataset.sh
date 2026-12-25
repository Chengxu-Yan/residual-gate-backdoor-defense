#!/usr/bin/env bash
# Run the gated repair defense on CIFAR-100 and GTSRB (used for the cross-dataset table).
# Assumes BackdoorBench is at ./backdoorbench and datasets are prepared as documented.
set -e
cd "$(dirname "$0")/../.."   # -> BackdoorBench root
export PATH=/root/miniconda3/envs/myconda/bin:$PATH

# CIFAR-100: ANP and FT with a 20-epoch budget
sed 's/^epochs: 100/epochs: 20/' config/defense/anp/cifar100.yaml > config/defense/anp/cifar100_mid.yaml
sed 's/^epochs: 100/epochs: 20/' config/defense/ft/cifar100.yaml  > config/defense/ft/cifar100_mid.yaml
# GTSRB: 100-epoch attack, 20-epoch ANP/FT; dataset_path stays ./data (BB appends the dataset name)
sed -e 's/^epochs: 50/epochs: 100/' config/attack/prototype/gtsrb.yaml > config/attack/prototype/gtsrb100.yaml
sed -e 's/^epochs: 100/epochs: 20/' config/defense/anp/gtsrb.yaml > config/defense/anp/gtsrb_mid.yaml
sed -e 's/^epochs: 100/epochs: 20/' config/defense/ft/gtsrb.yaml  > config/defense/ft/gtsrb_mid.yaml

for DS in cifar100 gtsrb; do
  echo "===== $DS attack ====="
  if [ "$DS" = "cifar100" ]; then ATK_CFG=config/attack/prototype/cifar100.yaml; ANP_CFG=config/defense/anp/cifar100_mid.yaml; FT_CFG=config/defense/ft/cifar100_mid.yaml;
  else ATK_CFG=config/attack/prototype/gtsrb100.yaml; ANP_CFG=config/defense/anp/gtsrb_mid.yaml; FT_CFG=config/defense/ft/gtsrb_mid.yaml; fi
  python attack/badnet.py --yaml_path $ATK_CFG --save_folder_name badnet_$DS
  python defense/anp.py  --result_file badnet_$DS --yaml_path $ANP_CFG --dataset $DS
  python defense/combo.py --result_file badnet_$DS --yaml_path $FT_CFG --dataset $DS \
      --init_model record/badnet_$DS/defense/anp/defense_result.pt
done
