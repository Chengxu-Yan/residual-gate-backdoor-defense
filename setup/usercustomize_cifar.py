"""Place this file in site-packages as `usercustomize.py` so that torchvision
CIFAR10/CIFAR100 skip MD5 verification and auto-download (the datasets we ship are
re-built from HuggingFace parquet files and therefore do not match the official MD5s)."""
import os, pickle
import torchvision.datasets.cifar as _cif

def _no_verify(self):
    return True

def _no_download(self):
    return None

def _load_meta_safe(self):
    path = os.path.join(self.root, self.base_folder, self.meta["filename"])
    if not os.path.isfile(path):
        raise RuntimeError("meta file missing: " + path)
    with open(path, "rb") as f:
        data = pickle.load(f, encoding="latin1")
    self.classes = data[self.meta["key"]]
    self.class_to_idx = {c: i for i, c in enumerate(self.classes)}

for _cls in (_cif.CIFAR10, _cif.CIFAR100):
    _cls._check_integrity = _no_verify
    _cls.download = _no_download
    _cls._load_meta = _load_meta_safe
    _cls.meta = {k: (None if k == "md5" else v) for k, v in _cls.meta.items()}
