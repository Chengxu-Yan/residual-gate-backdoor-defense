# -*- coding: utf-8 -*-
"""把 HuggingFace parquet 转成 BackdoorBench / torchvision 需要的格式"""
import os, io, pickle
import numpy as np
import pandas as pd
from PIL import Image

DIR = r"C:\Users\Administrator\Desktop\工作总和\_work\data_prep"
OUT = os.path.join(DIR, "converted")
os.makedirs(OUT, exist_ok=True)


def to_array(img_field):
    """HF image 字段可能是 bytes 或 {'bytes':..., 'path':...}"""
    if isinstance(img_field, dict):
        img_field = img_field["bytes"]
    im = Image.open(io.BytesIO(img_field)).convert("RGB")
    return np.array(im, dtype=np.uint8)


# ---------------- CIFAR-100 ----------------
def convert_cifar100():
    root = os.path.join(OUT, "cifar100", "cifar-100-python")
    os.makedirs(root, exist_ok=True)
    out = {}
    for split, fname in [("train", "c100_train.parquet"), ("test", "c100_test.parquet")]:
        df = pd.read_parquet(os.path.join(DIR, fname))
        n = len(df)
        data = np.zeros((n, 3072), dtype=np.uint8)
        fine, coarse = [], []
        for i in range(n):
            arr = to_array(df.iloc[i]["img"])
            data[i] = arr.transpose(2, 0, 1).reshape(-1)  # R plane, G plane, B plane
            fine.append(int(df.iloc[i]["fine_label"]))
            coarse.append(int(df.iloc[i]["coarse_label"]))
            if i % 5000 == 0:
                print(f"  {split}: {i}/{n}")
        out[split] = {
            "batch_label": f"{split} batch 1 of 1",
            "fine_labels": fine,
            "coarse_labels": coarse,
            "filenames": [f"{fname}_{i:05d}.png" for i in range(n)],
            "data": data,
        }
        print(f"{split} 完成: {data.shape}")
    meta = {
        "fine_label_names": [f"class_{i:02d}" for i in range(100)],
        "coarse_label_names": [f"superclass_{i:02d}" for i in range(20)],
    }
    for name, obj in out.items():
        with open(os.path.join(root, name), "wb") as f:
            pickle.dump(obj, f)
    with open(os.path.join(root, "meta"), "wb") as f:
        pickle.dump(meta, f)
    print("CIFAR-100 已生成:", root)
    print("  文件:", os.listdir(root))


if __name__ == "__main__":
    convert_cifar100()
