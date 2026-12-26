#!/usr/bin/env python3
"""Ve do thi Speedup va Efficiency tu file CSV ket qua cua chuong trinh dot_product.c.

Dinh dang CSV (giong file chuong trinh C xuat ra):
    N,p,T_seq(s),T_par(s),Speedup,Efficiency

Cach dung:
    python scripts/plot_results.py
        -> ve ca hai kich ban tu data/ketqua_kichban1.csv va data/ketqua_kichban2.csv,
           luu vao figures/kichban1_dothi.png va figures/kichban2_dothi.png

    python scripts/plot_results.py <file.csv> <anh_dau_ra.png>
        -> ve mot file CSV bat ky
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

# --- Bang mau (che do sang) ---
SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e8e8e8"
AXIS = "#cfcfcf"
SERIES = "#257de0"   # du lieu thuc nghiem
IDEAL = "#9c9c9c"    # duong ly tuong (S = p, E = 1)

plt.rcParams["font.family"] = "DejaVu Sans"


def read_csv(path):
    """Doc CSV, tra ve (N, danh sach p, danh sach Speedup, danh sach Efficiency)."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError(f"File rong: {path}")
    rows.sort(key=lambda r: int(r["p"]))
    n = int(rows[0]["N"])
    p = [int(r["p"]) for r in rows]
    s = [float(r["Speedup"]) for r in rows]
    e = [float(r["Efficiency"]) for r in rows]
    return n, p, s, e


def style_axis(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(1)
    ax.grid(axis="y", color=GRID, linewidth=1, linestyle="-")
    ax.set_axisbelow(True)
    ax.tick_params(colors=TEXT_SECONDARY, labelsize=10, length=0, pad=6)


def plot(n, p, s, e, out_path):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.4), dpi=200)
    fig.patch.set_facecolor(SURFACE)
    pmax = max(p)

    marker = dict(marker="o", markersize=9, markerfacecolor=SERIES,
                  markeredgecolor=SURFACE, markeredgewidth=2)

    # Chi ghi nhan gia tri o diem cuoi va o (cac) diem dat Speedup lon nhat
    label_s = {len(p) - 1} | {i for i, v in enumerate(s) if v == max(s)}

    # --- Speedup ---
    style_axis(ax1)
    ax1.plot(p, p, color=IDEAL, linewidth=2, linestyle=(0, (5, 4)),
             solid_capstyle="round", zorder=2)
    ax1.plot(p, s, color=SERIES, linewidth=2, solid_capstyle="round",
             solid_joinstyle="round", zorder=3, **marker)
    ax1.set_title("Speedup theo số luồng", loc="left", fontsize=12,
                  color=TEXT_PRIMARY, pad=10)
    ax1.set_xlabel("Số luồng (p)", color=TEXT_SECONDARY, fontsize=10, labelpad=8)
    ax1.set_ylabel("Speedup S", color=TEXT_SECONDARY, fontsize=10, labelpad=8)
    ax1.set_xticks(p)
    ax1.set_xlim(0.6, pmax + 0.6)
    ax1.set_ylim(0, pmax + 1)
    for i in sorted(label_s):
        ax1.annotate(f"{s[i]:.2f}", (p[i], s[i]), textcoords="offset points",
                     xytext=(0, -20), ha="center", fontsize=10, color=TEXT_PRIMARY)
    ax1.annotate("Lý tưởng S = p", (pmax, pmax), textcoords="offset points",
                 xytext=(-8, 6), ha="right", fontsize=9, color=TEXT_SECONDARY)

    # --- Efficiency ---
    style_axis(ax2)
    ax2.axhline(1.0, color=IDEAL, linewidth=2, linestyle=(0, (5, 4)),
                zorder=2, solid_capstyle="round")
    ax2.plot(p, e, color=SERIES, linewidth=2, solid_capstyle="round",
             solid_joinstyle="round", zorder=3, **marker)
    ax2.set_title("Efficiency theo số luồng", loc="left", fontsize=12,
                  color=TEXT_PRIMARY, pad=10)
    ax2.set_xlabel("Số luồng (p)", color=TEXT_SECONDARY, fontsize=10, labelpad=8)
    ax2.set_ylabel("Efficiency E", color=TEXT_SECONDARY, fontsize=10, labelpad=8)
    ax2.set_xticks(p)
    ax2.set_xlim(0.6, pmax + 0.6)
    ax2.set_ylim(0, 1.2)
    ax2.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax2.annotate(f"{e[-1]:.2f}", (p[-1], e[-1]), textcoords="offset points",
                 xytext=(0, -20), ha="center", fontsize=10, color=TEXT_PRIMARY)
    ax2.annotate("Lý tưởng E = 1", (pmax, 1.0), textcoords="offset points",
                 xytext=(-2, 7), ha="right", fontsize=9, color=TEXT_SECONDARY)

    # --- Chu giai chung ---
    handles = [
        Line2D([0], [0], color=SERIES, linewidth=2, marker="o", markersize=8,
               markerfacecolor=SERIES, markeredgecolor=SURFACE,
               markeredgewidth=1.5, label="Thực nghiệm"),
        Line2D([0], [0], color=IDEAL, linewidth=2, linestyle=(0, (5, 4)),
               label="Lý tưởng"),
    ]
    leg = fig.legend(handles=handles, loc="upper right", ncol=2, frameon=False,
                     fontsize=10, bbox_to_anchor=(0.98, 1.0))
    for t in leg.get_texts():
        t.set_color(TEXT_PRIMARY)

    fig.suptitle(f"Tích vô hướng với OpenMP, N = {n:,}", x=0.02, y=0.99,
                 ha="left", fontsize=13, color=TEXT_PRIMARY)
    fig.tight_layout(rect=(0, 0, 1, 0.93))

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor=SURFACE)
    plt.close(fig)
    print(f"Da luu: {out_path}")


def main():
    root = Path(__file__).resolve().parent.parent
    if len(sys.argv) == 3:
        jobs = [(Path(sys.argv[1]), Path(sys.argv[2]))]
    elif len(sys.argv) == 1:
        jobs = [
            (root / "data" / "ketqua_kichban1.csv", root / "figures" / "kichban1_dothi.png"),
            (root / "data" / "ketqua_kichban2.csv", root / "figures" / "kichban2_dothi.png"),
        ]
    else:
        print(__doc__)
        sys.exit(1)

    for csv_path, png_path in jobs:
        n, p, s, e = read_csv(csv_path)
        plot(n, p, s, e, png_path)


if __name__ == "__main__":
    main()
