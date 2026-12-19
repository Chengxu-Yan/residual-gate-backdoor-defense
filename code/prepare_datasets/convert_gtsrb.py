# -*- coding: utf-8 -*-
"""把 bazyl/GTSRB 的 parquet 转成 BackdoorBench 需要的 Train/Test 目录结构"""
import os, csv
import pandas as pd

DIR = r"C:\Users\Administrator\Desktop\工作总和\_work\data_prep"
ROOT = os.path.join(DIR, "converted", "gtsrb")

TRAIN_PQ = os.path.join(DIR, "train-00000-of-00001-dc762c064c221993.parquet")
TEST_PQ = os.path.join(DIR, "test-00000-of-00001-747a54d4a6461a97.parquet")


def img_bytes(field):
    return field["bytes"] if isinstance(field, dict) else field


def convert_train():
    df = pd.read_parquet(TRAIN_PQ)
    print("训练集行数:", len(df), "| 列:", list(df.columns))
    base = os.path.join(ROOT, "Train")
    os.makedirs(base, exist_ok=True)
    counters = {}
    files = {c: open(os.path.join(base, f"{c:05d}", f"GT-{c:05d}.csv"), "w", newline="", encoding="utf-8")
             for c in range(43)} if False else {}
    # 先建目录与 CSV
    csv_writers = {}
    csv_files = {}
    for c in range(43):
        d = os.path.join(base, f"{c:05d}")
        os.makedirs(d, exist_ok=True)
        f = open(os.path.join(d, f"GT-{c:05d}.csv"), "w", newline="", encoding="utf-8")
        w = csv.writer(f, delimiter=";")
        w.writerow(["Filename", "Width", "Height", "Roi.X1", "Roi.Y1", "Roi.X2", "Roi.Y2", "ClassId"])
        csv_files[c] = f
        csv_writers[c] = w
        counters[c] = 0
    for i in range(len(df)):
        row = df.iloc[i]
        c = int(row["ClassId"])
        idx = counters[c]
        counters[c] += 1
        name = f"{c:05d}_{idx:05d}.png"
        with open(os.path.join(base, f"{c:05d}", name), "wb") as fh:
            fh.write(img_bytes(row["Path"]))
        csv_writers[c].writerow([name, int(row["Width"]), int(row["Height"]),
                                 int(row["Roi.X1"]), int(row["Roi.Y1"]),
                                 int(row["Roi.X2"]), int(row["Roi.Y2"]), c])
        if i % 5000 == 0:
            print(f"  train {i}/{len(df)}")
    for f in csv_files.values():
        f.close()
    print("训练集各类数量:", dict(list(counters.items())[:5]), "...", sum(counters.values()))


def convert_test():
    df = pd.read_parquet(TEST_PQ)
    print("测试集行数:", len(df))
    base = os.path.join(ROOT, "Test")
    os.makedirs(base, exist_ok=True)
    f = open(os.path.join(base, "GT-final_test.csv"), "w", newline="", encoding="utf-8")
    w = csv.writer(f, delimiter=";")
    w.writerow(["Filename", "Width", "Height", "Roi.X1", "Roi.Y1", "Roi.X2", "Roi.Y2", "ClassId"])
    for i in range(len(df)):
        row = df.iloc[i]
        c = int(row["ClassId"])
        name = f"test_{i:05d}.png"
        with open(os.path.join(base, name), "wb") as fh:
            fh.write(img_bytes(row["Path"]))
        w.writerow([name, int(row["Width"]), int(row["Height"]),
                    int(row["Roi.X1"]), int(row["Roi.Y1"]),
                    int(row["Roi.X2"]), int(row["Roi.Y2"]), c])
        if i % 3000 == 0:
            print(f"  test {i}/{len(df)}")
    f.close()
    print("测试集完成")


if __name__ == "__main__":
    convert_train()
    convert_test()
    print("GTSRB 输出:", ROOT)
