#!/usr/bin/env bash
# Generate all YAML configs used in the paper.
# Run this script INSIDE the BackdoorBench repository root.
#
# Environment: PyTorch 2.4.0 + CUDA 12.1, torchvision 0.19.0, numpy 2.2.x, RTX 4090 (24 GB)
# BackdoorBench commit: f02e353

set -e
cd "$(dirname "$0")/../.."   # -> BackdoorBench root

# ---------- CIFAR-10, PreAct-ResNet18 (main experiments) ----------
# ANP with a short threshold-sweep budget (middle setting used in the paper)
sed 's/^epochs: 100/epochs: 20/' config/defense/anp/cifar10.yaml > config/defense/anp/cifar10_mid.yaml
# Fine-tuning (b') used after pruning
sed 's/^epochs: 100/epochs: 20/' config/defense/ft/cifar10.yaml  > config/defense/ft/cifar10_mid.yaml

# ---------- Cross-architecture attack configs (30 epochs) ----------
# VGG19 (plain, for attack-transfer experiments)
sed -e 's/^model: preactresnet18/model: vgg19/' \
    -e 's/^epochs: 100/epochs: 30/' \
    -e 's/^batch_size: 128/batch_size: 64/' \
    config/attack/prototype/cifar10.yaml > config/attack/prototype/cifar10_vgg19.yaml

# VGG19_bn (ANP supports this model)
sed -e 's/^model: preactresnet18/model: vgg19_bn/' \
    -e 's/^batch_size: 128/batch_size: 64/' \
    config/attack/prototype/cifar10.yaml > config/attack/prototype/cifar10_vgg19bn.yaml

# MobileNetV3-Large (ANP supports this model)
sed -e 's/^model: preactresnet18/model: mobilenet_v3_large/' \
    config/attack/prototype/cifar10.yaml > config/attack/prototype/cifar10_mobilenet.yaml

# ResNet34 / ResNet50 (ANP does NOT support these; attack + FT only)
sed -e 's/^model: preactresnet18/model: resnet34/' \
    config/attack/prototype/cifar10.yaml > config/attack/prototype/cifar10_resnet34.yaml
sed -e 's/^model: preactresnet18/model: resnet50/' \
    config/attack/prototype/cifar10.yaml > config/attack/prototype/cifar10_resnet50.yaml

# ---------- Cross-architecture defense configs ----------
sed -e "s/^model: 'preactresnet18'/model: 'vgg19'/" \
    -e 's/^epochs: 100/epochs: 20/' -e 's/^batch_size: 256/batch_size: 64/' \
    config/defense/ft/cifar10.yaml > config/defense/ft/cifar10_vgg19.yaml
sed -e "s/^model: 'preactresnet18'/model: 'vgg19_bn'/" \
    -e 's/^epochs: 100/epochs: 20/' -e 's/^batch_size: 256/batch_size: 64/' \
    config/defense/ft/cifar10.yaml > config/defense/ft/cifar10_vgg19bn.yaml
sed -e "s/^model: 'preactresnet18'/model: 'mobilenet_v3_large'/" \
    -e 's/^epochs: 100/epochs: 20/' \
    config/defense/ft/cifar10.yaml > config/defense/ft/cifar10_mobilenet.yaml
sed -e "s/^model: 'preactresnet18'/model: 'resnet34'/" \
    -e 's/^epochs: 100/epochs: 20/' -e 's/^batch_size: 256/batch_size: 128/' \
    config/defense/ft/cifar10.yaml > config/defense/ft/cifar10_r34.yaml
sed -e "s/^model: 'preactresnet18'/model: 'resnet50'/" \
    -e 's/^epochs: 100/epochs: 20/' -e 's/^batch_size: 256/batch_size: 128/' \
    config/defense/ft/cifar10.yaml > config/defense/ft/cifar10_r50.yaml

# ANP configs for the two supported extra architectures
sed -e "s/^model: 'preactresnet18'/model: 'vgg19_bn'/" \
    -e 's/^epochs: 100/epochs: 20/' -e 's/^batch_size: 256/batch_size: 64/' \
    config/defense/anp/cifar10.yaml > config/defense/anp/cifar10_mid_vgg19bn.yaml
sed -e "s/^model: 'preactresnet18'/model: 'mobilenet_v3_large'/" \
    -e 's/^epochs: 100/epochs: 20/' \
    config/defense/anp/cifar10.yaml > config/defense/anp/cifar10_mid_mobilenet.yaml

# ---------- LIRA (sample-bound trigger) ----------
# The paper reports: 20-epoch quick version and a 100-epoch version; both saturate at ~70.06% ASR.
{
  cat config/attack/prototype/cifar10.yaml; echo
  cat config/attack/lira/default.yaml;      echo
  echo "epochs: 100"
  echo "both_train_epochs: 50"
} > config/attack/lira/cifar10_100.yaml

echo "All configs generated."
