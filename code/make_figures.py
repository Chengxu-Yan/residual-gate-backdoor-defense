# -*- coding: utf-8 -*-
"""生成 6 张英文配图（300 DPI），替换英文论文里的中文图。"""
import os, re, glob
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.colors import BoundaryNorm, ListedColormap
import matplotlib.patches as mpatches

import argparse
_ap = argparse.ArgumentParser()
_ap.add_argument("--record", default="record")
_ap.add_argument("--out", default="figures")
_args = _ap.parse_args()
REC = _args.record
OUT = _args.out
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "legend.fontsize": 7.5,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

ATTACKS = ["BadNets", "Blended", "SIG", "WaNet", "Input-aware", "BPP", "FTrojan", "LIRA"]
COLORS = ["#d62728", "#ff7f0e", "#bcbd22", "#2ca02c", "#17becf", "#1f77b4", "#9467bd", "#8c564b"]
BASELINE = {"BadNets": 94.52, "Blended": 99.58, "SIG": 97.92, "WaNet": 90.58,
            "Input-aware": 94.07, "BPP": 99.91, "FTrojan": 100.0, "LIRA": 70.06}

# ---------- 1. Fig 3-1 framework ----------
def fig_framework():
    fig, ax = plt.subplots(figsize=(9.2, 3.9))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")

    def box(x, y, w, h, text, fc="#E8F0FE", ec="#1a4d8f", fs=8.5):
        b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
                           fc=fc, ec=ec, lw=1.2)
        ax.add_patch(b)
        ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs)

    def arrow(x1, y1, x2, y2, label=None, rad=0.0):
        a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11,
                            lw=1.2, color="#333333", connectionstyle=f"arc3,rad={rad}")
        ax.add_patch(a)
        if label:
            ax.text((x1+x2)/2, (y1+y2)/2 + 0.16, label, ha="center", fontsize=7.5, color="#444444")

    box(0.15, 1.55, 1.75, 0.95, "Poisoned model\n$M$", fc="#F2F2F2", ec="#666666")
    box(2.35, 1.45, 2.05, 1.15, "A: ANP\nthreshold sweep\n(records ASR curve)")
    box(4.85, 1.45, 1.95, 1.15, "c$'$: residual gate\n$r_{\\mathrm{ANP}}>\\tau$ ?", fc="#FFF4E5", ec="#b26a00")
    box(7.25, 2.45, 2.35, 1.05, "b$'$: post-pruning\nfine-tuning (5% clean)", fc="#E8F5E9", ec="#2e7d32")
    box(7.25, 0.45, 2.35, 1.05, "keep $M_A$\n(gate off)", fc="#F2F2F2", ec="#666666")
    box(4.85, 0.05, 1.95, 0.55, "Defended model $M_D$", fc="#F2F2F2", ec="#666666", fs=8)

    arrow(1.95, 2.02, 2.30, 2.02)
    arrow(4.42, 2.02, 4.80, 2.02)
    arrow(6.80, 2.20, 7.22, 2.90, "Yes")
    arrow(6.80, 1.85, 7.22, 1.05, "No")
    arrow(8.42, 2.42, 6.35, 0.62, rad=-0.25)
    arrow(8.42, 0.48, 6.85, 0.35, rad=0.15)

    ax.text(5.82, 3.62, "gate decides whether the repair step is needed",
            ha="center", fontsize=7.5, style="italic", color="#555555")
    ax.text(0.15, 3.62, "(a) base defense", fontsize=8, color="#1a4d8f")
    ax.text(4.85, 3.62, "(b) gate", fontsize=8, color="#b26a00")
    ax.text(7.25, 3.62, "(c) repair", fontsize=8, color="#2e7d32")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fig3_1_framework.png"))
    plt.close()

# ---------- 2. Fig 4-1 poisoning rate ----------
def fig_poison():
    rates = ["0.1%", "0.5%", "1%", "5%", "10%", "20%"]
    atk = [1.01, 59.99, 94.38, 98.59, 94.52, 96.44]
    anp = [0.28, 0.24, 0.00, 0.29, 0.04, 0.00]
    x = np.arange(len(rates))
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    ax.plot(x, atk, "o-", color="#d62728", lw=1.8, ms=6, label="Attack ASR (no defense)")
    ax.plot(x, anp, "s-", color="#2e7d32", lw=1.8, ms=6, label="ASR after A (ANP)")
    ax.axhline(5, ls="--", lw=1, color="#888888")
    ax.text(5.35, 7, "ASR = 5%", fontsize=7.5, color="#666666", ha="right")
    ax.annotate("attack itself fails\n(ASR 1.01%)", xy=(0, 1.01), xytext=(0.35, 32),
                fontsize=7.5, color="#d62728",
                arrowprops=dict(arrowstyle="->", lw=0.9, color="#d62728"))
    ax.set_xticks(x); ax.set_xticklabels(rates)
    ax.set_xlabel("Poisoning rate"); ax.set_ylabel("Attack success rate (%)")
    ax.set_ylim(-4, 108); ax.grid(alpha=0.3)
    ax.legend(loc="center right", frameon=False)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fig4_1_poison.png"))
    plt.close()

# ---------- 3. Fig 4-2 ASR curves ----------
TOKEN = {"BadNets": "badnet", "Blended": "blended", "SIG": "sig", "WaNet": "wanet",
         "Input-aware": "inputaware", "BPP": "bpp", "FTrojan": "ftrojan", "LIRA": "lira"}

def find_run(attack):
    tok = TOKEN.get(attack, attack.lower())
    pats = [f"*{tok}*_attack*"]
    cands = set()
    for p in pats:
        cands.update(glob.glob(os.path.join(REC, p)))
    best, best_n = None, -1
    for d in cands:
        f = os.path.join(d, "attack_df.csv")
        if not os.path.exists(f):
            continue
        try:
            df = pd.read_csv(f)
        except Exception:
            continue
        if "epoch" not in df or "test_asr" not in df:
            continue
        if len(df) > best_n:
            best_n, best = len(df), f
    return best

def find_lira_run():
    import glob as _g
    best = None
    for d in _g.glob(os.path.join(REC, "*lira*attack*")):
        f = os.path.join(d, "attack_df_atk_stg2.csv")
        if os.path.exists(f):
            best = f
    return best

def fig_asr_curves():
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    for name, color in zip(ATTACKS, COLORS):
        if name == "LIRA":
            f = find_lira_run()
        else:
            f = find_run(name)
        if not f or not os.path.exists(f):
            print("  跳过（无数据）:", name); continue
        df = pd.read_csv(f)
        y = pd.to_numeric(df["test_asr"], errors="coerce").fillna(0) * 100
        y = y.rolling(3, min_periods=1).mean()
        x = pd.to_numeric(df["epoch"], errors="coerce")
        ax.plot(x, y, color=color, lw=1.5, label=name)
    ax.set_xlabel("Training epoch"); ax.set_ylabel("Attack success rate (%)")
    ax.set_ylim(-3, 105); ax.grid(alpha=0.3)
    ax.legend(ncol=2, loc="lower right", frameon=False)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fig4_2_asr_curves.png"))
    plt.close()

# ---------- 4. Fig 4-3 defense average ----------
def fig_bars():
    names = ["ABL", "FT", "ANP", "NC", "SAU", "FT-SAM*", "D (ours)"]
    avg = [31.58, 31.72, 13.03, 37.26, 1.73, 6.65, 0.96]
    colors = ["#9e9e9e", "#9e9e9e", "#7570b3", "#9e9e9e", "#66a61e", "#e6ab02", "#1a4d8f"]
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    bars = ax.bar(names, avg, color=colors, width=0.62, edgecolor="white")
    for b, v in zip(bars, avg):
        ax.text(b.get_x() + b.get_width()/2, v + 0.8, f"{v:.2f}", ha="center", fontsize=8)
    ax.set_ylabel("Average ASR after defense (%)")
    ax.set_ylim(0, 45); ax.grid(axis="y", alpha=0.3)
    ax.text(0.99, 0.95, "*FT-SAM covers only 2 of 8 attacks", transform=ax.transAxes,
            ha="right", va="top", fontsize=7.2, color="#666666")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fig4_3_defense_bar.png"))
    plt.close()

# ---------- 5. Fig 4-4 heatmap ----------
def fig_heatmap():
    defenses = ["ABL", "FT", "ANP", "NC", "SAU", "FT-SAM", "D (ours)"]
    data = {
        "BadNets":     [20.87, 1.71, 0.04, 1.18, 0.98, np.nan, 0.04],
        "Blended":     [6.04, 95.34, 5.79, 99.58, 3.14, 12.89, 5.79],
        "SIG":         [0.00, 2.97, 0.12, 97.92, 2.00, 0.41, 0.12],
        "WaNet":       [1.31, 5.59, 0.22, 0.40, 0.97, np.nan, 0.22],
        "Input-aware": [92.49, 45.56, 0.79, 96.08, 0.43, np.nan, 0.79],
        "BPP":         [99.99, 2.34, 0.46, 1.40, 1.70, np.nan, 0.46],
        "FTrojan":     [0.34, 100.00, 0.01, 0.91, 2.09, np.nan, 0.01],
        "LIRA":        [np.nan, 0.28, 96.80, 0.62, 2.56, np.nan, 0.28],
    }
    mat = np.array([data[a] for a in ATTACKS])
    cmap = ListedColormap(["#2E7D32", "#A5D6A7", "#FFE082", "#E53935"])
    cmap.set_bad("#D9D9D9")
    norm = BoundaryNorm([0, 1, 5, 20, 100], cmap.N)
    fig, ax = plt.subplots(figsize=(6.2, 4.4))
    im = ax.imshow(np.ma.masked_invalid(mat), cmap=cmap, norm=norm, aspect="auto")
    ax.set_xticks(range(len(defenses))); ax.set_xticklabels(defenses, rotation=0, fontsize=8)
    ax.set_yticks(range(len(ATTACKS))); ax.set_yticklabels(ATTACKS, fontsize=8)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            if np.isnan(v):
                ax.text(j, i, "—", ha="center", va="center", fontsize=8, color="#555555")
            else:
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7.4,
                        color="white" if v < 1 or v >= 20 else "#222222")
    ax.set_xlabel("Defense"); ax.set_ylabel("Attack")
    cb = fig.colorbar(im, ax=ax, ticks=[0, 1, 5, 20, 100], fraction=0.045, pad=0.02)
    cb.set_label("ASR after defense (%)", fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fig4_4_heatmap.png"))
    plt.close()

# ---------- 6. Fig 4-5 morphology vs assumption ----------
def fig_assumption():
    rows = ["Local patch", "Global blend", "Frequency domain", "Sample-bound"]
    cols = ["Spatial\nlocality", "Loss\nseparability", "Overwritable\nby FT", "Shared\nneurons"]
    marks = [
        ["OK",  "OK",  "OK",  "OK"],
        ["FAIL", "FAIL", "FAIL", "OK"],
        ["OK",  "OK",  "FAIL", "OK"],
        ["OK",  "FAIL", "FAIL", "FAIL"],
    ]
    colors = {"OK": "#A5D6A7", "FAIL": "#E53935"}
    fig, ax = plt.subplots(figsize=(6.0, 3.6))
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            ax.add_patch(Rectangle((j, len(rows)-1-i), 1, 1,
                                   fc=colors[marks[i][j]], ec="white", lw=2))
            ax.text(j+0.5, len(rows)-1-i+0.5, "✓" if marks[i][j] == "OK" else "✗",
                    ha="center", va="center", fontsize=13,
                    color="white" if marks[i][j] == "FAIL" else "#1b5e20")
    ax.set_xlim(0, len(cols)); ax.set_ylim(0, len(rows))
    ax.set_xticks(np.arange(len(cols))+0.5); ax.set_xticklabels(cols, fontsize=8)
    ax.set_yticks(np.arange(len(rows))+0.5); ax.set_yticklabels(rows[::-1], fontsize=8)
    ax.set_xlabel("Defense assumption"); ax.set_ylabel("Trigger morphology")
    ax.legend(handles=[mpatches.Patch(color=colors["OK"], label="assumption holds"),
                       mpatches.Patch(color=colors["FAIL"], label="assumption violated → defense fails")],
              loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False, fontsize=7.5)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fig4_5_assumption.png"))
    plt.close()

fig_framework(); print("fig3_1 done")
fig_poison(); print("fig4_1 done")
fig_asr_curves(); print("fig4_2 done")
fig_bars(); print("fig4_3 done")
fig_heatmap(); print("fig4_4 done")
fig_assumption(); print("fig4_5 done")
