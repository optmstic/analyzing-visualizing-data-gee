"""
04_generate_exploratory_charts.py
Chapter 3 Exploratory View — 4 ultra-clean, single-focus IBCS charts:
  1. exp_01_pt_timeline_boundaries.png             (Time: PT Gross GHG 1990–2024)
  2. exp_02_eu27_distribution_skew.png             (Places & Skew: Top 5 + PT Median + Malta)
  3. exp_03_lulucf_volatility_and_missingness.png  (Data Audit: 166 Eurostat CRF codes, Empty != 0)
  4. exp_04_pt_sector_shift_small_multiples.png    (Time x Sector: Top 4 sectors, same scale)
"""
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from chart_style import (
    NAVY, CHARCOAL, TEXT_DARK, GREY_DARK, GREY, GREY_MID, GREY_LIGHT, AMBER, WHITE,
    apply_ibcs_style, ibcs_ax, add_ibcs_header, verify_reconciliation, save_chart,
)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data", "powerbi")
RAW_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "env_air_gge.csv.gz")
CHART_DIR = os.path.join(PROJECT_ROOT, "charts")

apply_ibcs_style()

fact_totals = pd.read_csv(os.path.join(DATA_DIR, "fact_emissions_totals.csv"))
fact_sector = pd.read_csv(os.path.join(DATA_DIR, "fact_emissions_sector.csv"))
dim_sector = pd.read_csv(os.path.join(DATA_DIR, "dim_sector.csv"))
dim_geo = pd.read_csv(os.path.join(DATA_DIR, "dim_geo.csv"))


# =============================================================================
# EXP 1: TIME — ONE CLEAN LINE (PT GROSS GHG, 1990–2024)
# =============================================================================
def build_exp_01():
    pt = fact_totals[fact_totals["geo"] == "PT"].sort_values("year").copy()
    yrs = pt["year"].values
    gross = pt["gross_excl_lulucf_kt"].values / 1000.0

    g90 = float(gross[0])
    g05 = float(pt.loc[pt["year"] == 2005, "gross_excl_lulucf_kt"].values[0] / 1000.0)
    g24 = float(gross[-1])

    fig, ax = plt.subplots(figsize=(10.4, 5.2))
    fig.subplots_adjust(left=0.07, right=0.93, top=0.75, bottom=0.16)

    ax.plot(yrs, gross, color=NAVY, linewidth=2.8, zorder=3)
    ax.scatter([1990, 2005, 2024], [g90, g05, g24], color=NAVY, s=52, zorder=4)

    ax.text(1990, g90 + 4.5, f"{g90:.1f}", ha="center", va="bottom", fontsize=10.5, fontweight="bold", color=GREY_DARK)
    ax.text(2005, g05 + 4.5, f"{g05:.1f}  (2005)", ha="center", va="bottom", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.text(2024.8, g24, f"{g24:.1f}\n(−40%)", ha="left", va="center", fontsize=10.2, fontweight="bold", color=NAVY)

    ax.set_xlim(1989, 2029.5)
    ax.set_ylim(0, 102)
    ax.set_xticks([1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024])
    ibcs_ax(ax, baseline_axis="bottom", show_x_ticks=True, show_y_ticks=False)

    add_ibcs_header(
        fig,
        message="Portugal cut gross emissions 40% between 2005 and 2024",
        subtitle="Portugal  ·  Gross GHG emissions (Mt CO₂e)  ·  1990–2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  Excludes land use (LULUCF) and international bunkers; scale starts at 0.",
    )
    save_chart(fig, os.path.join(CHART_DIR, "exp_01_pt_timeline_boundaries.png"))


# =============================================================================
# EXP 2: COUNTRIES & SKEW — 7 BENCHMARK COUNTRIES + MEAN LINE (2024)
# =============================================================================
def build_exp_02():
    eu = fact_totals.merge(dim_geo, on="geo")
    eu24 = eu[(eu["geo_role"] != "Benchmark") & (eu["year"] == 2024)].copy()
    eu24["mt"] = eu24["gross_excl_lulucf_kt"] / 1000.0

    eu_agg = fact_totals[(fact_totals["geo"] == "EU27_2020") & (fact_totals["year"] == 2024)]["gross_excl_lulucf_kt"].values[0]
    verify_reconciliation(eu24["gross_excl_lulucf_kt"].sum(), eu_agg, "Exp02 EU27 Sum")

    mean_mt = float(eu24["mt"].mean())
    sel = eu24[eu24["geo"].isin(["DE", "FR", "IT", "PL", "ES", "PT", "MT"])].sort_values("mt", ascending=True).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(10.4, 5.4))
    fig.subplots_adjust(left=0.17, right=0.88, top=0.72, bottom=0.12)

    colors = [NAVY if g == "PT" else (GREY_DARK if g in ["DE", "FR", "IT", "PL"] else GREY_LIGHT) for g in sel["geo"]]
    y_pos = np.arange(len(sel))
    ax.barh(y_pos, sel["mt"], color=colors, height=0.58, zorder=2)

    # Single clean vertical reference line for EU27 Mean
    ax.axvline(mean_mt, color=AMBER, linestyle="--", linewidth=1.3, alpha=0.85, zorder=1)
    ax.text(mean_mt + 8, len(sel) - 0.35, f"EU27 Mean: {mean_mt:.1f} Mt",
            fontsize=9.2, fontweight="bold", color=AMBER, va="bottom", ha="left")

    halo = dict(facecolor=WHITE, edgecolor="none", pad=0.3)
    for i, r in sel.iterrows():
        if r["geo"] == "PT":
            lbl = f"{r['mt']:.1f}  (EU27 median)"
            ax.text(r["mt"] + 10, i, lbl, va="center", fontsize=10.0, fontweight="bold", color=NAVY, bbox=halo, zorder=4)
        else:
            ax.text(r["mt"] + 10, i, f"{r['mt']:.1f}", va="center", fontsize=9.8,
                    fontweight="bold" if r["geo"] in ["DE", "FR", "IT", "PL"] else "normal",
                    color=CHARCOAL if r["geo"] in ["DE", "FR", "IT", "PL"] else GREY_DARK, bbox=halo, zorder=4)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(sel["country_name"], fontsize=10.2)
    for tl, g in zip(ax.get_yticklabels(), sel["geo"]):
        if g == "PT":
            tl.set_color(NAVY)
            tl.set_fontweight("bold")

    ax.set_xlim(0, 760)
    ax.set_ylim(-0.6, len(sel) - 0.1)
    ibcs_ax(ax, baseline_axis="left", show_x_ticks=False, show_y_ticks=True)

    add_ibcs_header(
        fig,
        message="Four states emit 57% of EU27 emissions; Portugal sits at the median",
        subtitle="Selected EU27 Member States  ·  Gross GHG emissions (Mt CO₂e)  ·  2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  All 27 EU states total 3,017.2 Mt; Top 4 shown + Spain, Portugal (#14), Malta (#27).",
    )
    save_chart(fig, os.path.join(CHART_DIR, "exp_02_eu27_distribution_skew.png"))


# =============================================================================
# EXP 3: DATA AUDIT — 3 CLEAN BARS ("EMPTY IS NOT ZERO")
# =============================================================================
def build_exp_03():
    raw = pd.read_csv(RAW_PATH, compression="gzip", usecols=["unit", "geo", "airpol", "TIME_PERIOD", "OBS_VALUE"], low_memory=False)
    pt24 = raw[(raw["unit"] == "THS_T") & (raw["geo"] == "PT") & (raw["airpol"] == "GHG") & (raw["TIME_PERIOD"] == 2024)]
    pt24_total = len(pt24)
    pt24_null = int(pt24["OBS_VALUE"].isna().sum())
    pt24_zero = int((pt24["OBS_VALUE"] == 0).sum())
    pt24_nonzero = int((pt24["OBS_VALUE"].notna() & (pt24["OBS_VALUE"] != 0)).sum())
    assert pt24_nonzero + pt24_zero + pt24_null == pt24_total

    fig, ax = plt.subplots(figsize=(10.4, 4.8))
    fig.subplots_adjust(left=0.26, right=0.88, top=0.74, bottom=0.14)

    labels = ["Reported non-zero", "Empty / missing", "Reported zero"]
    vals = [pt24_nonzero, pt24_null, pt24_zero]
    pcts = [v / pt24_total * 100.0 for v in vals]
    cols = [NAVY, AMBER, GREY_LIGHT]
    y_pos = np.arange(3)[::-1]

    ax.barh(y_pos, vals, color=cols, height=0.48, zorder=2)
    for y, v, p, c in zip(y_pos, vals, pcts, cols):
        ax.text(v + 3.0, y, f"{v}  ({p:.0f}%)", va="center", fontsize=10.5,
                fontweight="bold" if c != GREY_LIGHT else "normal",
                color=c if c != GREY_LIGHT else GREY_DARK)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=10.5)
    ax.set_xlim(0, 145)
    ax.set_ylim(-0.6, 2.6)
    ibcs_ax(ax, baseline_axis="left", show_x_ticks=False, show_y_ticks=True)

    add_ibcs_header(
        fig,
        message="Over a quarter of Eurostat category codes are empty, not zero",
        subtitle="Portugal  ·  Eurostat GHG category codes (Total: 166 codes)  ·  2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  Empty records are excluded rather than coerced to zero (9.8% empty in full dataset).",
    )
    save_chart(fig, os.path.join(CHART_DIR, "exp_03_lulucf_volatility_and_missingness.png"))


# =============================================================================
# EXP 4: TIME x SECTOR — CLEAN 2x2 TOP 4 SECTORS (SAME SCALE)
# =============================================================================
def build_exp_04():
    pt_sec = fact_sector[fact_sector["geo"] == "PT"].merge(dim_sector, on="src_crf")
    top4 = [
        ("CRF1A3", "Domestic Transport"),
        ("CRF1A1", "Power & Refining"),
        ("CRF3",   "Agriculture"),
        ("CRF1A2", "Manufacturing"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(10.4, 5.8), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.07, right=0.92, top=0.74, bottom=0.13, hspace=0.40, wspace=0.18)

    for idx, (ax, (code, label)) in enumerate(zip(axes.flat, top4)):
        d = pt_sec[pt_sec["src_crf"] == code].sort_values("year")
        yrs = d["year"].values
        mt = d["emissions_mt_co2e"].values
        v05 = float(d.loc[d["year"] == 2005, "emissions_mt_co2e"].values[0])
        v24 = float(d.loc[d["year"] == 2024, "emissions_mt_co2e"].values[0])

        col = NAVY if code == "CRF1A3" else (CHARCOAL if code == "CRF1A1" else GREY)
        lw = 2.6 if code in ("CRF1A3", "CRF1A1") else 2.0

        ax.plot(yrs, mt, color=col, linewidth=lw, zorder=3)
        ax.scatter([2005, 2024], [v05, v24], color=col, s=34, zorder=4)

        ax.set_title(label, fontsize=10.5, fontweight="bold",
                     color=NAVY if code == "CRF1A3" else CHARCOAL, loc="left", pad=8)
        ax.text(2025.0, v24, f"{v24:.1f}", fontsize=10.0, fontweight="bold",
                color=col, ha="left", va="center")

        ax.set_ylim(0, 28)
        ax.set_xlim(1989.5, 2029.0)
        ax.set_xticks([1990, 2005, 2024])
        ibcs_ax(ax, baseline_axis="bottom", show_x_ticks=(idx >= 2), show_y_ticks=False)

    add_ibcs_header(
        fig,
        message="Power emissions collapsed while Transport and Agriculture stayed flat",
        subtitle="Portugal (Top 4 sectors)  ·  GHG emissions in Mt CO₂e (same scale 0–28)  ·  1990–2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  Dots mark 2005 baseline and 2024 actual.",
    )
    save_chart(fig, os.path.join(CHART_DIR, "exp_04_pt_sector_shift_small_multiples.png"))


if __name__ == "__main__":
    build_exp_01()
    build_exp_02()
    build_exp_03()
    build_exp_04()
    print("All 4 minimalist IBCS Exploratory charts generated successfully.")
