"""
05_generate_explanatory_charts.py
Chapter 4 Explanatory View (5 core charts) + GC #8 Out-of-the-Box Extra Credit (2 charts),
redesigned in ultra-clean minimalist IBCS + Rui Mendes style (1 visual = 1 idea, zero clutter):
  - Q1 Plain:  fig_01_treemap_pt_2024_sectors.png
  - Q2 Plain:  fig_02_waterfall_pt_2005_2024.png
  - Q2 OOTB 1: fig_02b_ootb_slopegraph_pt_2005_2024.png     (Minimalist Rank-Crossover Slopegraph)
  - Q3 Plain:  fig_03_pie_pt_2024_gases.png
  - Q3 OOTB 2: fig_03b_ootb_waffle_pt_vs_eu27_gases.png     (Paired 10x10 Audit Waffle Grids)
  - Q4 Plain:  fig_04_boundary_reconciliation_lulucf_bunkers.png
  - Q5 Plain:  fig_05_eu27_benchmark_pt_ranking.png
"""
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import squarify

from chart_style import (
    NAVY, CHARCOAL, TEXT_DARK, GREY_DARK, GREY, GREY_MID, GREY_LIGHT, AMBER, WHITE,
    apply_ibcs_style, ibcs_ax, add_ibcs_header, verify_reconciliation, save_chart,
)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data", "powerbi")
CHART_DIR = os.path.join(PROJECT_ROOT, "charts")

apply_ibcs_style()

fact_totals = pd.read_csv(os.path.join(DATA_DIR, "fact_emissions_totals.csv"))
fact_sector = pd.read_csv(os.path.join(DATA_DIR, "fact_emissions_sector.csv"))
fact_gas = pd.read_csv(os.path.join(DATA_DIR, "fact_emissions_gas.csv"))
fact_wf = pd.read_csv(os.path.join(DATA_DIR, "fact_waterfall_pt_2005_2024.csv"))
dim_sector = pd.read_csv(os.path.join(DATA_DIR, "dim_sector.csv"))
dim_geo = pd.read_csv(os.path.join(DATA_DIR, "dim_geo.csv"))


def largest_remainder_round(pcts: np.ndarray, total_units: int = 100) -> np.ndarray:
    exact = np.asarray(pcts, dtype=float) / np.sum(pcts) * total_units
    floors = np.floor(exact).astype(int)
    remainders = exact - floors
    shortfall = total_units - int(floors.sum())
    if shortfall > 0:
        floors[np.argsort(-remainders)[:shortfall]] += 1
    assert int(floors.sum()) == total_units
    return floors


def get_q1_blocks() -> pd.DataFrame:
    """7 clean, mutually exclusive PT 2024 Gross Territorial blocks summing to 51.51 Mt (100%)."""
    gross_codes = dim_sector[dim_sector["accounting_scope"] == "Gross Territorial"]["src_crf"].tolist()
    s24 = fact_sector[
        (fact_sector["geo"] == "PT")
        & (fact_sector["year"] == 2024)
        & (fact_sector["src_crf"].isin(gross_codes))
    ].set_index("src_crf")["emissions_kt_co2e"]

    pt_rep_gross = float(fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)]["gross_excl_lulucf_kt"].values[0])
    verify_reconciliation(float(s24.sum()), pt_rep_gross, "Q1 PT 2024 Gross")

    rows = [
        ("CRF1A3", "Domestic Transport", float(s24["CRF1A3"])),
        ("CRF3",   "Agriculture",        float(s24["CRF3"])),
        ("CRF1A2", "Manufacturing",      float(s24["CRF1A2"])),
        ("CRF5",   "Waste",              float(s24["CRF5"])),
        ("CRF2",   "Industrial Processes", float(s24["CRF2"])),
        ("CRF1A1", "Power & Refining",   float(s24["CRF1A1"])),
        ("OTHER",  "Buildings & Other*", float(s24["CRF1A4"] + s24["CRF1B"] + s24["CRF_INDCO2"] + s24["CRF1A5"])),
    ]
    df = pd.DataFrame(rows, columns=["code", "name", "kt"])
    df["mt"] = df["kt"] / 1000.0
    df["share"] = df["kt"] / df["kt"].sum() * 100.0
    df = df.sort_values("kt", ascending=False).reset_index(drop=True)
    verify_reconciliation(float(df["kt"].sum()), pt_rep_gross, "Q1 7 Blocks")
    return df


# =============================================================================
# FIG 01 (Q1 PLAIN): CLEAN 7-TILE TREEMAP
# =============================================================================
def build_fig_01():
    df = get_q1_blocks()

    fig, ax = plt.subplots(figsize=(10.4, 5.6))
    fig.subplots_adjust(left=0.07, right=0.93, top=0.77, bottom=0.10)

    W, H = 100.0, 60.0
    rects = squarify.squarify(squarify.normalize_sizes(df["kt"].values, W, H), 0, 0, W, H)
    colors = [NAVY, "#6B6B6B", "#808080", "#949494", "#A8A8A8", "#BCBCBC", "#D0D0D0"]

    for rect, (_, r), col in zip(rects, df.iterrows(), colors):
        x, y, dx, dy = rect["x"], rect["y"], rect["dx"], rect["dy"]
        ax.add_patch(patches.Rectangle((x, y), dx, dy, facecolor=col, edgecolor=WHITE, linewidth=2.6))
        dark = col in (NAVY, "#6B6B6B", "#808080", "#949494")
        tc = WHITE if dark else CHARCOAL

        if r["code"] == "CRF1A3":
            ax.text(x + dx / 2, y + dy / 2 + 3.2, r["name"], ha="center", va="center",
                    fontsize=13.5, fontweight="bold", color=WHITE)
            ax.text(x + dx / 2, y + dy / 2 - 4.0, f"{r['share']:.0f}%  ({r['mt']:.1f} Mt)", ha="center", va="center",
                    fontsize=13.0, color="#E6ECF5")
        else:
            fs = 10.2 if dx > 20 else 9.2
            ax.text(x + dx / 2, y + dy / 2 + 2.5, r["name"], ha="center", va="center",
                    fontsize=fs, fontweight="bold", color=tc)
            ax.text(x + dx / 2, y + dy / 2 - 3.5, f"{r['share']:.0f}%  ({r['mt']:.1f} Mt)", ha="center", va="center",
                    fontsize=fs - 0.4, color=tc)

    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    add_ibcs_header(
        fig,
        message="Domestic Transport drives 35% of Portugal's gross emissions",
        subtitle="Portugal  ·  Share of gross GHG emissions (Total: 51.5 Mt CO₂e)  ·  2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  *Buildings (4.2 Mt) + Fugitive & minor (1.4 Mt); parts sum to 51.51 Mt (100%).",
    )
    save_chart(fig, os.path.join(CHART_DIR, "fig_01_treemap_pt_2024_sectors.png"))


# =============================================================================
# FIG 02B (Q2 OOTB #1): MINIMALIST RANK-CROSSOVER SLOPEGRAPH (2005 -> 2024)
# =============================================================================
def build_fig_02b_ootb():
    wf = fact_wf.set_index("src_crf")
    groups = [
        ("Industry & Buildings", float(wf.loc[["CRF1A2", "CRF1A4", "CRF2"], "kt_2005"].sum() / 1000.0),
                                 float(wf.loc[["CRF1A2", "CRF1A4", "CRF2"], "kt_2024"].sum() / 1000.0), GREY_MID, 1.8),
        ("Power & Refining",     float(wf.loc["CRF1A1", "kt_2005"] / 1000.0),
                                 float(wf.loc["CRF1A1", "kt_2024"] / 1000.0), NAVY, 3.0),
        ("Domestic Transport",   float(wf.loc["CRF1A3", "kt_2005"] / 1000.0),
                                 float(wf.loc["CRF1A3", "kt_2024"] / 1000.0), CHARCOAL, 2.8),
        ("Waste & Agriculture",  float(wf.loc[["CRF5", "CRF3", "CRF_INDCO2", "CRF1A5"], "kt_2005"].sum() / 1000.0),
                                 float(wf.loc[["CRF5", "CRF3", "CRF_INDCO2", "CRF1A5"], "kt_2024"].sum() / 1000.0), GREY_LIGHT, 1.8),
        ("Fugitive Fuels",       float(wf.loc["CRF1B", "kt_2005"] / 1000.0),
                                 float(wf.loc["CRF1B", "kt_2024"] / 1000.0), AMBER, 2.2),
    ]
    pt_05 = float(fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2005)]["gross_excl_lulucf_kt"].values[0] / 1000.0)
    pt_24 = float(fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)]["gross_excl_lulucf_kt"].values[0] / 1000.0)
    verify_reconciliation(sum(g[1] for g in groups), pt_05, "Fig02b Slopegraph 2005", tol=0.01)
    verify_reconciliation(sum(g[2] for g in groups), pt_24, "Fig02b Slopegraph 2024", tol=0.01)

    fig, ax = plt.subplots(figsize=(10.4, 5.6))
    fig.subplots_adjust(left=0.07, right=0.93, top=0.75, bottom=0.11)

    # Subtle vertical anchor rails for 2005 and 2024
    ax.plot([0, 0], [0, 28.5], color=GREY_LIGHT, linewidth=1.0, zorder=1)
    ax.plot([1, 1], [0, 28.5], color=GREY_LIGHT, linewidth=1.0, zorder=1)
    ax.text(0, 29.4, "2005  (86.0 Mt)", ha="center", va="bottom", fontsize=11.0, fontweight="bold", color=CHARCOAL)
    ax.text(1, 29.4, "2024  (51.5 Mt)", ha="center", va="bottom", fontsize=11.0, fontweight="bold", color=NAVY)

    # Slight visual separation on left for 25.9 vs 25.5 labels only
    left_nudge = {"Industry & Buildings": +0.85, "Power & Refining": -0.85}

    for name, v05, v24, col, lw in groups:
        is_bold = name in ("Power & Refining", "Domestic Transport", "Fugitive Fuels")
        ax.plot([0, 1], [v05, v24], color=col, linewidth=lw, zorder=4 if is_bold else 2)
        ax.scatter([0, 1], [v05, v24], color=col, s=56 if is_bold else 40, zorder=5 if is_bold else 3)

        y_l = v05 + left_nudge.get(name, 0.0)
        lbl_col = col if col in (NAVY, CHARCOAL, AMBER) else GREY_DARK
        ax.text(-0.04, y_l, f"{name}   {v05:.1f}", ha="right", va="center",
                fontsize=9.8, fontweight="bold" if is_bold else "normal", color=lbl_col)

        tag = "  (#1)" if name == "Domestic Transport" else ("  (−83%)" if name == "Power & Refining" else ("  (+99%)" if name == "Fugitive Fuels" else ""))
        ax.text(1.04, v24, f"{v24:.1f}   {name}{tag}", ha="left", va="center",
                fontsize=9.8, fontweight="bold" if is_bold else "normal", color=lbl_col)

    ax.set_xlim(-0.78, 1.88)
    ax.set_ylim(-0.5, 31.2)
    ax.axis("off")

    add_ibcs_header(
        fig,
        message="Power plunged from top emitter to 4th, leaving Transport as #1",
        subtitle="Portugal  ·  Sector emissions ranking shift (Mt CO₂e)  ·  2005 to 2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  Out-of-the-Box #1 (same Q2 data as Waterfall); 5 groups sum to 86.0 → 51.5 Mt.",
    )
    save_chart(fig, os.path.join(CHART_DIR, "fig_02b_ootb_slopegraph_pt_2005_2024.png"))


# =============================================================================
# FIG 02 (Q2): CLEAN 7-BAR IBCS WATERFALL BRIDGE (2005 -> 2024)
# =============================================================================
def build_fig_02():
    wf = fact_wf.set_index("src_crf")["delta_mt"]
    pt_05 = float(fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2005)]["gross_excl_lulucf_kt"].values[0] / 1000.0)
    pt_24 = float(fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)]["gross_excl_lulucf_kt"].values[0] / 1000.0)

    d_power = float(wf["CRF1A1"])
    d_ind_bld = float(wf["CRF1A2"] + wf["CRF1A4"] + wf["CRF2"])
    d_trans = float(wf["CRF1A3"])
    d_waste_ag = float(wf["CRF5"] + wf["CRF3"] + wf["CRF_INDCO2"] + wf["CRF1A5"])
    d_fug = float(wf["CRF1B"])

    steps = [
        ("2005\nTotal",      pt_05,      "total", CHARCOAL),
        ("Power &\nRefining", d_power,    "delta", NAVY),
        ("Industry &\nBuildings", d_ind_bld, "delta", GREY),
        ("Domestic\nTransport", d_trans,   "delta", GREY_LIGHT),
        ("Waste &\nAgri.",   d_waste_ag, "delta", GREY_LIGHT),
        ("Fugitive\nFuels",  d_fug,      "delta", AMBER),
        ("2024\nTotal",      pt_24,      "total", NAVY),
    ]
    verify_reconciliation(pt_05 + d_power + d_ind_bld + d_trans + d_waste_ag + d_fug, pt_24, "Fig02 7-bar Waterfall", tol=0.001)

    fig, ax = plt.subplots(figsize=(10.4, 5.4))
    fig.subplots_adjust(left=0.07, right=0.93, top=0.75, bottom=0.17)

    running = pt_05
    w = 0.56
    for i, (lbl, val, kind, col) in enumerate(steps):
        if kind == "total":
            bot, h, nxt = 0.0, val, val
        else:
            bot = running + val if val < 0 else running
            h = abs(val)
            nxt = running + val

        ax.bar(i, h, bottom=bot, width=w, color=col, zorder=3)
        if i < len(steps) - 1:
            ax.plot([i + w / 2, i + 1 - w / 2], [nxt, nxt], color=GREY_MID, linestyle=":", linewidth=1.0, zorder=2)

        if kind == "total":
            ax.text(i, val + 2.2, f"{val:.1f}", ha="center", va="bottom",
                    fontsize=11.0, fontweight="bold", color=NAVY if i == len(steps) - 1 else CHARCOAL)
        elif lbl.startswith("Power"):
            ax.text(i, bot + h / 2, f"{val:+.1f}", ha="center", va="center",
                    fontsize=10.5, fontweight="bold", color=WHITE)
            ax.text(i, bot + h + 2.2, "61% of cut", ha="center", va="bottom",
                    fontsize=9.2, fontweight="bold", color=NAVY)
        elif val > 0:
            ax.text(i, bot + h + 2.2, f"{val:+.1f}", ha="center", va="bottom",
                    fontsize=10.0, fontweight="bold", color=AMBER)
        else:
            ax.text(i, bot + h + 2.0, f"{val:+.1f}", ha="center", va="bottom",
                    fontsize=10.0, fontweight="bold", color=TEXT_DARK)

        if kind == "delta":
            running = nxt

    ax.set_xticks(np.arange(len(steps)))
    ax.set_xticklabels([s[0] for s in steps], fontsize=9.6)
    for tl in ax.get_xticklabels():
        if "Power" in tl.get_text() or "2024" in tl.get_text():
            tl.set_color(NAVY)
            tl.set_fontweight("bold")
        elif "Fugitive" in tl.get_text():
            tl.set_color(AMBER)
            tl.set_fontweight("bold")

    ax.set_ylim(0, 99)
    ibcs_ax(ax, baseline_axis="bottom", show_x_ticks=True, show_y_ticks=False)
    ax.tick_params(axis="x", length=0, pad=8)

    add_ibcs_header(
        fig,
        message="Coal phase-out drove 61% of Portugal's 34.5 Mt cut since 2005",
        subtitle="Portugal  ·  Gross GHG change (Mt CO₂e)  ·  2005 to 2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  Industry & Buildings = Manuf (−4.8), Buildings (−3.0), IPPU (−3.0); starts at 0.",
    )
    save_chart(fig, os.path.join(CHART_DIR, "fig_02_waterfall_pt_2005_2024.png"))


# =============================================================================
# FIG 03 (Q3 PLAIN): PURE, CENTERED 4-SLICE PIE CHART
# =============================================================================
def build_fig_03():
    g_pt = fact_gas[(fact_gas["geo"] == "PT") & (fact_gas["year"] == 2024)].sort_values("gas_sort").copy()
    pt_rep = float(fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)]["gross_excl_lulucf_kt"].values[0])
    verify_reconciliation(float(g_pt["emissions_kt_co2e"].sum()), pt_rep, "Fig03 PT Gas Sum")

    vals = g_pt["emissions_mt_co2e"].values
    shares = g_pt["share_pct"].values

    fig, ax = plt.subplots(figsize=(10.4, 5.5))
    fig.subplots_adjust(left=0.08, right=0.92, top=0.77, bottom=0.09)

    ax.pie(
        vals,
        startangle=90,
        counterclock=False,
        colors=[NAVY, "#6E6E6E", "#A6A6A6", "#D9D9D9"],
        wedgeprops=dict(edgecolor=WHITE, linewidth=2.4),
        radius=1.02,
    )

    angles = []
    cur = 90.0
    for sh in shares:
        angles.append(cur - (sh / 100.0 * 360.0) / 2.0)
        cur -= sh / 100.0 * 360.0

    # CO2 inside Navy wedge
    ax.text(0.36, -0.28, f"CO₂\n{shares[0]:.0f}%\n({vals[0]:.1f} Mt)",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color=WHITE)

    # CH4 inside Grey wedge (compact label with generous padding)
    a1 = np.deg2rad(angles[1])
    ax.text(0.62 * np.cos(a1), 0.62 * np.sin(a1), f"CH₄\n{shares[1]:.0f}%\n({vals[1]:.1f} Mt)",
            ha="center", va="center", fontsize=10.2, fontweight="bold", color=WHITE)

    # Clean external labels for the 2 smaller slices
    for idx, lbl, xt, yt in [(2, "Nitrous Oxide (N₂O)", -1.25, 0.72), (3, "F-gases", -0.82, 1.15)]:
        ang = np.deg2rad(angles[idx])
        ax.annotate(
            f"{lbl}   {shares[idx]:.0f}%  ({vals[idx]:.1f} Mt)",
            xy=(0.94 * np.cos(ang), 0.94 * np.sin(ang)), xytext=(xt, yt),
            ha="right", va="center", fontsize=9.8, fontweight="bold", color=CHARCOAL,
            arrowprops=dict(arrowstyle="-", color=GREY_MID, lw=1.0),
        )

    ax.set_xlim(-2.4, 1.8)
    ax.set_ylim(-1.18, 1.32)
    ax.set_aspect("equal")
    ax.axis("off")

    add_ibcs_header(
        fig,
        message="Non-CO₂ gases make up 30% of Portugal's gross emissions",
        subtitle="Portugal  ·  Gross GHG emissions by gas (Total: 51.5 Mt CO₂e)  ·  2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  4 mutually exclusive gas groups summing to 51.51 Mt (diff = 0.00 kt).",
    )
    save_chart(fig, os.path.join(CHART_DIR, "fig_03_pie_pt_2024_gases.png"))


# =============================================================================
# FIG 03B (Q3 OOTB #2): CLEAN PAIRED 10x10 WAFFLE GRIDS (PT vs EU27)
# =============================================================================
def build_fig_03b_ootb():
    g_pt = fact_gas[(fact_gas["geo"] == "PT") & (fact_gas["year"] == 2024)].sort_values("gas_sort").copy()
    g_eu = fact_gas[(fact_gas["geo"] == "EU27_2020") & (fact_gas["year"] == 2024)].sort_values("gas_sort").copy()

    pt_sq = largest_remainder_round(g_pt["share_pct"].values, 100)
    eu_sq = largest_remainder_round(g_eu["share_pct"].values, 100)
    palette = [NAVY, "#6E6E6E", "#A6A6A6", "#D9D9D9"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 5.4))
    fig.subplots_adjust(left=0.07, right=0.93, top=0.72, bottom=0.17, wspace=0.28)

    def draw_grid(ax, sq, title, is_pt):
        cells = [c for c, cnt in zip(palette, sq) for _ in range(int(cnt))]
        for idx, c in enumerate(cells):
            r, col = idx // 10, idx % 10
            ax.add_patch(patches.Rectangle((col + 0.08, r + 0.08), 0.84, 0.84, facecolor=c, edgecolor=WHITE, linewidth=0.9))

        split = sq[0] / 10.0
        ax.plot([-0.15, 10.15], [split, split], color=AMBER if is_pt else GREY, linestyle="--", linewidth=1.4)
        ax.text(10.5, split / 2.0, f"CO₂\n{sq[0]}%", va="center", ha="left", fontsize=10.5, fontweight="bold", color=NAVY)
        ax.text(10.5, split + (10 - split) / 2.0, f"Non-CO₂\n{100 - sq[0]}%", va="center", ha="left",
                fontsize=10.5, fontweight="bold", color=AMBER if is_pt else GREY_DARK)

        ax.set_xlim(-0.2, 13.0)
        ax.set_ylim(-0.2, 10.2)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=11.0, fontweight="bold", color=NAVY if is_pt else CHARCOAL, loc="left", pad=10)

    draw_grid(ax1, pt_sq, "Portugal (51.5 Mt)", True)
    draw_grid(ax2, eu_sq, "EU27 (3,017.2 Mt)", False)

    # Clean 4-item inline key
    for idx, (col, name) in enumerate([(NAVY, "CO₂"), ("#6E6E6E", "Methane (CH₄)"), ("#A6A6A6", "Nitrous Oxide (N₂O)"), ("#D9D9D9", "F-gases")]):
        x0 = 0.07 + idx * 0.21
        fig.patches.append(patches.Rectangle((x0, 0.092), 0.016, 0.026, facecolor=col, edgecolor=GREY_LIGHT, transform=fig.transFigure))
        fig.text(x0 + 0.022, 0.105, name, fontsize=9.2, color=TEXT_DARK, va="center")

    add_ibcs_header(
        fig,
        message="Portugal has 10 percentage points more non-CO₂ emissions than the EU27",
        subtitle="Portugal vs. EU27  ·  Gross GHG gas mix (1 square = 1%)  ·  2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  Out-of-the-Box #2 (same Q3 data as Pie Chart); 100 squares per grid.",
    )
    save_chart(fig, os.path.join(CHART_DIR, "fig_03b_ootb_waffle_pt_vs_eu27_gases.png"))


# =============================================================================
# FIG 04 (Q4): CLEAN 4-BAR FULL-SCOPE RECONCILIATION BRIDGE (2024)
# =============================================================================
def build_fig_04():
    r24 = fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)].iloc[0]
    gross = float(r24["gross_excl_lulucf_kt"] / 1000.0)
    lulucf = float(r24["lulucf_kt"] / 1000.0)
    bunkers = float(r24["intl_bunkers_kt"] / 1000.0)
    full = float(r24["net_plus_bunkers_kt"] / 1000.0)
    verify_reconciliation(gross + lulucf + bunkers, full, "Fig04 2024 Full Scope", tol=0.01)

    steps = [
        ("Headline\nGross",          gross,   "total", NAVY),
        ("Land &\nForests",          lulucf,  "delta", AMBER),
        ("Intl. Flights\n& Ships",   bunkers, "delta", AMBER),
        ("Full Scope\nTotal",        full,    "total", CHARCOAL),
    ]

    fig, ax = plt.subplots(figsize=(10.4, 5.2))
    fig.subplots_adjust(left=0.14, right=0.86, top=0.75, bottom=0.17)

    running = gross
    w = 0.48
    for i, (lbl, val, kind, col) in enumerate(steps):
        if kind == "total":
            bot, h, nxt = 0.0, val, val
        else:
            bot, h, nxt = running, val, running + val

        ax.bar(i, h, bottom=bot, width=w, color=col, zorder=3)
        if i < len(steps) - 1:
            ax.plot([i + w / 2, i + 1 - w / 2], [nxt, nxt], color=GREY_MID, linestyle=":", linewidth=1.0, zorder=2)

        if kind == "total":
            ax.text(i, val + 1.8, f"{val:.1f} Mt", ha="center", va="bottom",
                    fontsize=11.5, fontweight="bold", color=col)
        else:
            ax.text(i, bot + h + 1.8, f"+{val:.1f} Mt", ha="center", va="bottom",
                    fontsize=11.0, fontweight="bold", color=AMBER)

        if kind == "delta":
            running = nxt

    ax.set_xticks(np.arange(len(steps)))
    ax.set_xticklabels([s[0] for s in steps], fontsize=10.5)
    for tl in ax.get_xticklabels():
        if "Gross" in tl.get_text():
            tl.set_color(NAVY)
            tl.set_fontweight("bold")
        elif "Full" in tl.get_text():
            tl.set_color(CHARCOAL)
            tl.set_fontweight("bold")
        else:
            tl.set_color(AMBER)
            tl.set_fontweight("bold")

    ax.set_ylim(0, 69)
    ibcs_ax(ax, baseline_axis="bottom", show_x_ticks=True, show_y_ticks=False)
    ax.tick_params(axis="x", length=0, pad=8)

    add_ibcs_header(
        fig,
        message="Forest emissions and excluded flights add 7.4 Mt above Portugal's gross total",
        subtitle="Portugal  ·  Full-scope GHG reconciliation (Mt CO₂e)  ·  2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  Intl. flights (5.0 Mt) & ships (1.8 Mt) rose +76% since 2005; scale starts at 0.",
    )
    save_chart(fig, os.path.join(CHART_DIR, "fig_04_boundary_reconciliation_lulucf_bunkers.png"))


# =============================================================================
# FIG 05 (Q5): CLEAN 8-BAR EU27 CUT BENCHMARK (2005 -> 2024)
# =============================================================================
def build_fig_05():
    eu_t = fact_totals[fact_totals["year"].isin([2005, 2024])].pivot(
        index="geo", columns="year", values="gross_excl_lulucf_kt"
    ).reset_index().merge(dim_geo, on="geo")
    eu_t["cut"] = -(eu_t[2024] - eu_t[2005]) / eu_t[2005] * 100.0

    # Clean 8-item executive benchmark: Top 3 + PT (#6) + Spain + Germany + EU27 + Poland
    picks = ["EE", "EL", "DK", "PT", "ES", "DE", "EU27_2020", "PL"]
    sel = eu_t[eu_t["geo"].isin(picks)].sort_values("cut", ascending=True).reset_index(drop=True)
    sel["display_name"] = sel["country_name"].replace({"EU27 Aggregate": "EU27 Average"})

    fig, ax = plt.subplots(figsize=(10.4, 5.4))
    fig.subplots_adjust(left=0.20, right=0.88, top=0.75, bottom=0.11)

    y_pos = np.arange(len(sel))
    cols = [NAVY if g == "PT" else (CHARCOAL if g == "EU27_2020" else GREY_LIGHT) for g in sel["geo"]]
    ax.barh(y_pos, sel["cut"], color=cols, height=0.58, zorder=2)

    for i, r in sel.iterrows():
        lbl = f"−{r['cut']:.0f}%  (#6 of 27)" if r["geo"] == "PT" else f"−{r['cut']:.0f}%"
        ax.text(r["cut"] + 1.0, i, lbl, va="center", fontsize=10.2,
                fontweight="bold" if r["geo"] in ("PT", "EU27_2020") else "normal",
                color=NAVY if r["geo"] == "PT" else (CHARCOAL if r["geo"] == "EU27_2020" else GREY_DARK))

    ax.set_yticks(y_pos)
    ax.set_yticklabels(sel["display_name"], fontsize=10.4)
    for tl, g in zip(ax.get_yticklabels(), sel["geo"]):
        if g == "PT":
            tl.set_color(NAVY)
            tl.set_fontweight("bold")
        elif g == "EU27_2020":
            tl.set_color(CHARCOAL)
            tl.set_fontweight("bold")

    ax.set_xlim(0, 58)
    ax.set_ylim(-0.6, len(sel) - 0.3)
    ibcs_ax(ax, baseline_axis="left", show_x_ticks=False, show_y_ticks=True)

    add_ibcs_header(
        fig,
        message="Portugal cut gross emissions 40%, ranking 6th across the EU27",
        subtitle="Selected EU27 States  ·  Gross GHG reduction (%)  ·  2005 to 2024",
        footer="Source: Eurostat env_air_gge (02/06/2026)  ·  Shows Top 3 EU27 leaders, Portugal (#6), key peers, and EU27 average; starts at 0%.",
    )
    save_chart(fig, os.path.join(CHART_DIR, "fig_05_eu27_benchmark_pt_ranking.png"))


if __name__ == "__main__":
    build_fig_01()
    build_fig_02()
    build_fig_02b_ootb()
    build_fig_03()
    build_fig_03b_ootb()
    build_fig_04()
    build_fig_05()
    print("All 7 minimalist IBCS Explanatory + OOTB charts generated successfully.")
