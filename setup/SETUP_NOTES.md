# 环境与修复记录（2026-12-13，供下次直接复用）

## 机器与版本
- RTX 4090 24G / Ubuntu 22.04 / conda env myconda / Python 3.12.4
- torch 2.15.0+cu132 / torchvision 0.29.2+cu132 / kornia 0.9.2 / numpy 2.2.6
- 代码：SCLBD/BackdoorBench main @ f02e353

## 已做的兼容性修复（代码已改，勿回滚）
1. `utils/`、`defense/`、`attack/`、`analysis/` 下 15 个文件的 `torch.load(...)` 加了 `weights_only=False`（torch 2.6+ 默认 True）。
2. 全仓 6 个文件把 numpy 旧别名替换：`np.infty -> np.inf`、`np.float -> np.float64`、`np.int -> np.int64` 等（numpy 2.0 已移除）。

## 已安装的包
kornia 0.9.2、pytorch_wavelets 1.3.0、PyWavelets 1.10.0、scikit-image 0.26.0、setuptools 69.5.1（提供 pkg_resources）、numpy 2.2.6。

## 数据
- CIFAR-10 已放在 `data/cifar10/cifar-10-python.tar.gz`（md5 c58f30108f718f92721af3b95e74349a），训练时会自动解压。

## 已验证可跑的命令
```
# 攻击（10 轮快速版）
python attack/badnet.py --yaml_path config/attack/prototype/cifar10_quick.yaml

# 防御（基于上一步的输出目录）
python defense/abl.py --result_file <攻击输出目录名> --yaml_path config/defense/abl/cifar10_quick.yaml --dataset cifar10
```

## 已知结果
- badnet 10 轮：ACC 83.3% / ASR 95.9%（峰值 96.2%），单轮约 8 秒。
- ABL 5/2/3/2 轮缩放版：ACC 75.8% / ASR 94.9%——轮数不足，防御未生效，属预期。

## 待办
- 跑完整轮数的 ABL（100/20/60/20）或其它防御（NC/STRIP/FT），得到真实的 ASR 下降表。
- 记录训练显存峰值（watch -n 5 nvidia-smi）。
