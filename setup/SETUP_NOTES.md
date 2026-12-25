# Environment notes (tested)

## Hardware / OS

- NVIDIA RTX 4090 (24 GB) and A100-PCIE-40GB
- Ubuntu 22.04, conda env `myconda`, Python 3.12
- PyTorch 2.4.0 + CUDA 12.1, torchvision 0.19.0, numpy 2.2
- BackdoorBench commit `f02e353`

## Compatibility fixes

BackdoorBench was written for older PyTorch/NumPy. We apply `backdoorbench_patch.diff`:

1. `torch.load(...)` calls in 15 files get `weights_only=False` (PyTorch 2.6+ defaults to `True`).
2. NumPy 2.0 removed aliases are replaced: `np.infty -> np.inf`, `np.float -> np.float64`,
   `np.int -> np.int64`, `np.round_ -> np.round`, `np.product -> np.prod`.
3. `kornia.io` requires `kornia_rs`; installing `kornia==0.7.4` plus `kornia_rs` is sufficient.

## Data

- CIFAR-10: place `cifar-10-python.tar.gz` under `data/cifar10/` (torchvision unpacks it), or let
  torchvision download it on the first run.
- CIFAR-100 / GTSRB: see `docs/DATA_SOURCES.md` and `code/prepare_datasets/`.

## Verified commands

```bash
# attack (100 epochs)
python attack/badnet.py --yaml_path config/attack/prototype/cifar10.yaml \
    --patch_mask_path resource/badnet/trigger_image.png --save_folder_name badnet_base

# defense (ANP), then gate and gated repair
python defense/anp.py --result_file badnet_base \
    --yaml_path config/defense/anp/cifar10.yaml --dataset cifar10
python defense/combo.py --result_file badnet_base \
    --yaml_path config/defense/ft/cifar10.yaml --dataset cifar10 \
    --init_model record/badnet_base/defense/anp/defense_result.pt
```

## Known issues

- **cuDNN mismatch**: if you see `CUDNN_STATUS_NOT_INITIALIZED`, install a torch build whose CUDA
  major version matches the driver (e.g. `torch==2.2.2+cu121` with cuDNN 8.9 on older drivers).
- **Slow training**: if cuDNN is disabled, an epoch drops from ~9 s to >70 s; check
  `torch.backends.cudnn.enabled`.
- **Empty `attack_df.csv`**: some attack runs write only summary files; `code/export_tables.py`
  skips empty CSVs.
