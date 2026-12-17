# -*- coding: utf-8 -*-
"""Rebuild the result tables from raw BackdoorBench run directories.

Usage (inside the BackdoorBench repository root, after running experiments):

    python ../code/export_tables.py --record record --out ../results

It scans `record/` for `*_df_summary.csv` files and produces:
  - results/main_matrix.csv        : attack x defense post-defense ASR/BA
  - results/gate.csv               : ANP output ASR (r_ANP) and gate decision
"""
import argparse
import os
import re
import pandas as pd

ATTACKS = ["badnet", "blended", "sig", "wanet", "inputaware", "bpp", "ftrojan", "lira"]
DEFENSES = ["abl", "ft", "anp", "nc", "sau", "ft-sam"]


def read_summary(path):
    """Read a BackdoorBench *_df_summary.csv (header + one row)."""
    if not os.path.exists(path):
        return None
    try:
        df = pd.read_csv(path)
    except Exception:
        return None
    if df.empty:
        return None
    row = df.iloc[0].to_dict()
    return row


def first_record(record_dir, attack):
    """Find the most recent run directory for an attack."""
    cands = [d for d in os.listdir(record_dir) if attack in d.lower() and "attack" in d.lower()]
    cands = [d for d in cands if os.path.isdir(os.path.join(record_dir, d))]
    if not cands:
        return None
    cands.sort(key=lambda d: os.path.getmtime(os.path.join(record_dir, d)))
    return cands[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", default="record")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    rows = []
    for atk in ATTACKS:
        run = first_record(args.record, atk)
        if run is None:
            continue
        run_dir = os.path.join(args.record, run)
        base = read_summary(os.path.join(run_dir, "attack_df_summary.csv"))
        # LIRA writes two stages; use stage 2 (attack model)
        if base is None:
            base = read_summary(os.path.join(run_dir, "attack_df_summary_atk_stg2.csv"))
        rec = {"attack": atk}
        if base:
            rec["baseline_ba"] = round(float(base.get("test_acc", "nan")), 4)
            rec["baseline_asr"] = round(float(base.get("test_asr", "nan")), 4)
        for d in DEFENSES:
            s = read_summary(os.path.join(run_dir, "defense", d, f"{d}_df_summary.csv"))
            if s:
                rec[f"{d}_asr"] = round(float(s.get("test_asr", "nan")), 4)
                rec[f"{d}_ba"] = round(float(s.get("test_acc", "nan")), 4)
        rows.append(rec)

    df = pd.DataFrame(rows)
    out = os.path.join(args.out, "main_matrix.csv")
    df.to_csv(out, index=False)
    print(f"wrote {out} ({df.shape[0]} attacks)")

    # Gate: r_ANP is the ASR of the ANP output on the poisoned validation set
    # (approximated here by ANP's reported test_asr; see paper Section 3.5)
    gate_rows = []
    for atk in ATTACKS:
        run = first_record(args.record, atk)
        if run is None:
            continue
        s = read_summary(os.path.join(args.record, run, "defense", "anp", "anp_df_summary.csv"))
        if s:
            r = float(s.get("test_asr", "nan"))
            gate_rows.append({"attack": atk, "r_anp": r,
                              "gate": "on" if r > 0.10 else "off",
                              "final_asr": r})
    if gate_rows:
        g = pd.DataFrame(gate_rows)
        gout = os.path.join(args.out, "gate.csv")
        g.to_csv(gout, index=False)
        print(f"wrote {gout} ({len(g)} attacks)")


if __name__ == "__main__":
    main()
