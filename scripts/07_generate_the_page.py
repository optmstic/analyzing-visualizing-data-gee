"""
07_generate_the_page.py
Generates Chapter 5 — "The Page" (GC #7):
A single-screen (16:9) IBCS executive canvas tailored strictly to CEO Rui Mendes.
Layout A (KPI Strip First):
  - Top IBCS Header + Rule
  - Row 1: 4 Reconciled KPI Cards (Gross Total, #1 Sector, Non-CO2 Share, Off-Ledger Risk)
  - Row 2: 3 Harmonised Visuals (Treemap + 2005->2024 Audit Waterfall + 4-Slice Gas Pie)
  - Row 3: 3 Concrete Recommendations tied directly to findings above
  - Quiet Single-Line IBCS Audit Footer
"""
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D
import squarify

from chart_style import (
    NAVY, CHARCOAL, TEXT_DARK, GREY_DARK, GREY, GREY_MID, GREY_LIGHT, AMBER, WHITE,
    apply_ibcs_style, ibcs_ax, verify_reconciliation, save_chart,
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


def build_the_page():
    # --- Load & verify exact figures ---
    r05 = fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2005)].iloc[0]
    r24 = fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)].iloc[0]

    pt_05 = float(r05["gross_excl_lulucf_kt"] / 1000.0)
    pt_24 = float(r24["gross_excl_lulucf_kt"] / 1000.0)
    lulucf_24 = float(r24["lulucf_kt"] / 1000.0)
    bunkers_24 = float(r24["intl_bunkers_kt"] / 1000.0)
    full_24 = float(r24["net_plus_bunkers_kt"] / 1000.0)
    cut_pct = (pt_24 - pt_05) / pt_05 * 100.0

    # Q1 blocks (7 clean tiles summing to 51.51 Mt)
    gross_codes = dim_sector[dim_sector["accounting_scope"] == "Gross Territorial"]["src_crf"].tolist()
    s24 = fact_sector[
        (fact_sector["geo"] == "PT") & (fact_sector["year"] == 2024) & (fact_sector["src_crf"].isin(gross_codes))
    ].set_index("src_crf")["emissions_kt_co2e"]
    verify_reconciliation(float(s24.sum()), float(r24["gross_excl_lulucf_kt"]), "ThePage Gross")

    treemap_rows = [
        ("CRF1A3", "Domestic\nTransport", float(s24["CRF1A3"])),
        ("CRF3",   "Agriculture",         float(s24["CRF3"])),
        ("CRF1A2", "Manufacturing",       float(s24["CRF1A2"])),
        ("CRF5",   "Waste",               float(s24["CRF5"])),
        ("CRF2",   "IPPU",                float(s24["CRF2"])),
        ("CRF1A1", "Power",               float(s24["CRF1A1"])),
        ("OTHER",  "Buildings &\nOther",  float(s24["CRF1A4"] + s24["CRF1B"] + s24["CRF_INDCO2"] + s24["CRF1A5"])),
    ]
    df_tm = pd.DataFrame(treemap_rows, columns=["code", "name", "kt"]).sort_values("kt", ascending=False).reset_index(drop=True)
    df_tm["mt"] = df_tm["kt"] / 1000.0
    df_tm["share"] = df_tm["kt"] / df_tm["kt"].sum() * 100.0

    # Waterfall 6 clean bars summing to 86.0 -> 51.5 Mt
    wf = fact_wf.set_index("src_crf")["delta_mt"]
    d_power = float(wf["CRF1A1"])
    d_ind_bld = float(wf["CRF1A2"] + wf["CRF1A4"] + wf["CRF2"])
    d_trans = float(wf["CRF1A3"])
    d_other_net = float(wf["CRF5"] + wf["CRF3"] + wf["CRF_INDCO2"] + wf["CRF1A5"] + wf["CRF1B"])
    verify_reconciliation(pt_05 + d_power + d_ind_bld + d_trans + d_other_net, pt_24, "ThePage Waterfall", tol=0.002)

    # Gas mix (4 slices summing to 51.51 Mt)
    g_pt = fact_gas[(fact_gas["geo"] == "PT") & (fact_gas["year"] == 2024)].sort_values("gas_sort").copy()
    g_eu = fact_gas[(fact_gas["geo"] == "EU27_2020") & (fact_gas["year"] == 2024)].sort_values("gas_sort").copy()
    verify_reconciliation(float(g_pt["emissions_kt_co2e"].sum()), float(r24["gross_excl_lulucf_kt"]), "ThePage Gases")
    non_co2_share = 100.0 - float(g_pt.iloc[0]["share_pct"])
    non_co2_mt = float(g_pt.iloc[1:]["emissions_mt_co2e"].sum())
    non_co2_gap = non_co2_share - (100.0 - float(g_eu.iloc[0]["share_pct"]))

    # =========================================================================
    # CREATE 16:9 SINGLE-SCREEN EXECUTIVE CANVAS
    # =========================================================================
    fig = plt.figure(figsize=(16.0, 9.0), facecolor=WHITE)
    L, R = 0.038, 0.962

    # --- TOP IBCS HEADER ---
    fig.text(
        L, 0.958,
        "Portugal's Decarbonisation Ledger: Reallocate Capital from Power to Transport & Non-CO₂",
        fontsize=17.5, fontweight="bold", color=NAVY, ha="left", va="top",
    )
    fig.text(
        L, 0.912,
        "Portugal (vs. EU27)  ·  Greenhouse Gas Emissions in Mt CO₂e  ·  2005–2024 AC  ·  Executive Decision Canvas for Rui Mendes, CEO",
        fontsize=10.2, color=GREY_DARK, ha="left", va="top",
    )
    fig.add_artist(Line2D([L, R], [0.878, 0.878], transform=fig.transFigure, color=CHARCOAL, linewidth=1.3))

    # --- ROW 1: 4 RECONCILED IBCS KPI CARDS ---
    kpis = [
        ("2024 GROSS EMISSIONS", f"{pt_24:.1f} Mt", f"{cut_pct:.1f}% vs 2005  ·  #6 of 27 in EU27", NAVY),
        ("#1 REMAINING SECTOR",  "35.2%",          "Domestic Transport  ·  18.1 Mt CO₂e",    NAVY),
        ("NON-CO₂ GAS EXPOSURE", f"{non_co2_share:.1f}%", f"{non_co2_mt:.1f} Mt  ·  +{non_co2_gap:.1f} pp vs EU27", GREY_DARK),
        ("OFF-LEDGER RISK",      f"+{lulucf_24 + bunkers_24:.1f} Mt", f"+0.6 Forest + 6.8 Bunkers = {full_24:.1f} Mt", AMBER),
    ]
    card_w = (R - L - 3 * 0.018) / 4.0
    card_y, card_h = 0.725, 0.130

    for idx, (label, big_num, sub, accent) in enumerate(kpis):
        cx = L + idx * (card_w + 0.018)
        # Subtle pale card surface + crisp top IBCS accent bar
        fig.patches.append(patches.Rectangle(
            (cx, card_y), card_w, card_h,
            facecolor="#F8F9FB", edgecolor="#E6E8EC", linewidth=0.8,
            transform=fig.transFigure,
        ))
        fig.patches.append(patches.Rectangle(
            (cx, card_y + card_h - 0.007), card_w, 0.007,
            facecolor=accent, edgecolor="none",
            transform=fig.transFigure,
        ))
        fig.text(cx + 0.013, card_y + card_h - 0.022, label,
                 fontsize=8.5, fontweight="bold", color=GREY_DARK, ha="left", va="top")
        fig.text(cx + 0.013, card_y + card_h - 0.052, big_num,
                 fontsize=22.0, fontweight="bold", color=accent if accent != GREY_DARK else CHARCOAL, ha="left", va="top")
        fig.text(cx + 0.013, card_y + 0.016, sub,
                 fontsize=8.7, color=TEXT_DARK, ha="left", va="bottom")

    # --- ROW 2: 3 HARMONISED VISUALS (TREEMAP | WATERFALL | GAS PIE) ---
    # Panel titles aligned cleanly at y = 0.680
    panel_top = 0.678
    fig.text(L,     panel_top, "1. Where emissions sit today (2024 Gross = 51.5 Mt)",
             fontsize=11.0, fontweight="bold", color=CHARCOAL, ha="left", va="top")
    fig.text(0.365, panel_top, "2. What drove the −34.5 Mt cut (2005 → 2024)",
             fontsize=11.0, fontweight="bold", color=CHARCOAL, ha="left", va="top")
    fig.text(0.695, panel_top, "3. Why EVs alone are not enough (2024 Gas Mix)",
             fontsize=11.0, fontweight="bold", color=CHARCOAL, ha="left", va="top")

    # -- Visual 1: Treemap (Left) --
    ax1 = fig.add_axes([L, 0.285, 0.305, 0.365])
    W, H = 100.0, 62.0
    rects = squarify.squarify(squarify.normalize_sizes(df_tm["kt"].values, W, H), 0, 0, W, H)
    tm_cols = [NAVY, "#6B6B6B", "#808080", "#949494", "#A8A8A8", "#BCBCBC", "#D0D0D0"]
    for rect, (_, r), col in zip(rects, df_tm.iterrows(), tm_cols):
        x, y, dx, dy = rect["x"], rect["y"], rect["dx"], rect["dy"]
        ax1.add_patch(patches.Rectangle((x, y), dx, dy, facecolor=col, edgecolor=WHITE, linewidth=2.0))
        dark = col in (NAVY, "#6B6B6B", "#808080", "#949494")
        tc = WHITE if dark else CHARCOAL
        if r["code"] == "CRF1A3":
            ax1.text(x + dx / 2, y + dy / 2 + 4.0, r["name"], ha="center", va="center",
                     fontsize=11.5, fontweight="bold", color=WHITE)
            ax1.text(x + dx / 2, y + dy / 2 - 6.0, f"{r['share']:.1f}%\n({r['mt']:.1f} Mt)", ha="center", va="center",
                     fontsize=10.5, color="#E6ECF5")
        else:
            fs = 8.4 if dx > 20 else 7.8
            ax1.text(x + dx / 2, y + dy / 2 + 2.8, r["name"], ha="center", va="center",
                     fontsize=fs, fontweight="bold", color=tc)
            ax1.text(x + dx / 2, y + dy / 2 - 4.2, f"{r['share']:.1f}% ({r['mt']:.1f})", ha="center", va="center",
                     fontsize=fs - 0.3, color=tc)
    ax1.set_xlim(0, W)
    ax1.set_ylim(0, H)
    ax1.axis("off")

    # -- Visual 2: 6-Bar IBCS Waterfall Bridge (Center) --
    ax2 = fig.add_axes([0.365, 0.320, 0.305, 0.330])
    steps = [
        ("2005",     pt_05,       "total", CHARCOAL),
        ("Power",    d_power,     "delta", NAVY),
        ("Ind. &\nBld.", d_ind_bld, "delta", GREY),
        ("Transp.",  d_trans,     "delta", GREY_LIGHT),
        ("Other\nnet*", d_other_net, "delta", GREY_LIGHT),
        ("2024",     pt_24,       "total", NAVY),
    ]
    running = pt_05
    bw = 0.58
    for i, (lbl, val, kind, col) in enumerate(steps):
        if kind == "total":
            bot, h, nxt = 0.0, val, val
        else:
            bot = running + val if val < 0 else running
            h = abs(val)
            nxt = running + val
        ax2.bar(i, h, bottom=bot, width=bw, color=col, zorder=3)
        if i < len(steps) - 1:
            ax2.plot([i + bw / 2, i + 1 - bw / 2], [nxt, nxt], color=GREY_MID, linestyle=":", linewidth=0.9, zorder=2)

        if kind == "total":
            ax2.text(i, val + 2.4, f"{val:.1f}", ha="center", va="bottom",
                     fontsize=9.6, fontweight="bold", color=NAVY if i == len(steps) - 1 else CHARCOAL)
        elif lbl == "Power":
            ax2.text(i, bot + h / 2, f"{val:+.1f}", ha="center", va="center",
                     fontsize=8.8, fontweight="bold", color=WHITE)
            ax2.text(i, bot + h + 2.2, "61% of cut", ha="center", va="bottom",
                     fontsize=8.0, fontweight="bold", color=NAVY)
        else:
            ax2.text(i, bot + h + 2.0, f"{val:+.1f}", ha="center", va="bottom",
                     fontsize=8.8, fontweight="bold", color=TEXT_DARK)
        if kind == "delta":
            running = nxt

    ax2.set_xticks(np.arange(len(steps)))
    ax2.set_xticklabels([s[0] for s in steps], fontsize=8.5)
    for tl in ax2.get_xticklabels():
        if tl.get_text() in ("Power", "2024"):
            tl.set_color(NAVY)
            tl.set_fontweight("bold")
    ax2.set_ylim(0, 102)
    ibcs_ax(ax2, baseline_axis="bottom", show_x_ticks=True, show_y_ticks=False)
    ax2.tick_params(axis="x", length=0, pad=5)

    # -- Visual 3: Clean 4-Slice Gas Pie Chart (Right) --
    ax3 = fig.add_axes([0.695, 0.285, 0.268, 0.365])
    vals = g_pt["emissions_mt_co2e"].values
    shares = g_pt["share_pct"].values
    ax3.pie(
        vals, startangle=90, counterclock=False,
        colors=[NAVY, "#6E6E6E", "#A6A6A6", "#D9D9D9"],
        wedgeprops=dict(edgecolor=WHITE, linewidth=2.0),
        radius=0.98,
    )
    angles = []
    cur = 90.0
    for sh in shares:
        angles.append(cur - (sh / 100.0 * 360.0) / 2.0)
        cur -= sh / 100.0 * 360.0

    ax3.text(0.34, -0.26, f"CO₂\n{shares[0]:.1f}%\n({vals[0]:.1f} Mt)",
             ha="center", va="center", fontsize=10.0, fontweight="bold", color=WHITE)
    a1 = np.deg2rad(angles[1])
    ax3.text(0.60 * np.cos(a1), 0.60 * np.sin(a1), f"CH₄\n{shares[1]:.1f}%\n({vals[1]:.1f})",
             ha="center", va="center", fontsize=8.6, fontweight="bold", color=WHITE)
    for idx, lbl, xt, yt in [(2, "N₂O", -1.16, 0.72), (3, "F-gas", -0.78, 1.14)]:
        ang = np.deg2rad(angles[idx])
        ax3.annotate(
            f"{lbl} {shares[idx]:.1f}%",
            xy=(0.92 * np.cos(ang), 0.92 * np.sin(ang)), xytext=(xt, yt),
            ha="right", va="center", fontsize=8.4, fontweight="bold", color=CHARCOAL,
            arrowprops=dict(arrowstyle="-", color=GREY_MID, lw=0.8),
        )
    ax3.set_xlim(-1.62, 1.15)
    ax3.set_ylim(-1.12, 1.28)
    ax3.set_aspect("equal")
    ax3.axis("off")

    # Subtle divider line above Recommendations strip
    fig.add_artist(Line2D([L, R], [0.242, 0.242], transform=fig.transFigure, color=GREY_LIGHT, linewidth=1.0))

    # --- ROW 3: 3 ACTIONABLE DECISIONS FOR RUI MENDES (TIED TO FINDINGS 1–3 & KPI 4) ---
    fig.text(L, 0.224, "RECOMMENDED CAPITAL ALLOCATION & GOVERNANCE ACTIONS (2026–2030)",
             fontsize=9.2, fontweight="bold", color=NAVY, ha="left", va="top")

    recs = [
        (
            "A. Pivot CapEx to Transport  [Findings 1 & 2]",
            "Power fell −83% and can no longer carry national cuts.\n"
            "Redirect investment to fleet electrification & rail freight\n"
            "targeting Portugal's largest stalled block (18.1 Mt, 35.2%).",
            NAVY,
        ),
        (
            "B. Fund Non-CO₂ Abatement  [Finding 3]",
            f"Portugal carries +{non_co2_gap:.1f} pp more non-CO₂ share than EU27.\n"
            "Pair EV funding with landfill methane capture (Waste 10.9%)\n"
            "and livestock/soil N₂O programs (Agriculture 13.4%).",
            GREY_DARK,
        ),
        (
            "C. Ring-Fence Off-Ledger Risk  [KPI 4]",
            "Land/forests flipped to net emitter in 2022 & 2024 (+0.6 Mt)\n"
            "and excluded bunkers rose +76% (6.8 Mt). Never rely on\n"
            "forest sinks to offset hard sector cuts; track full 58.9 Mt.",
            AMBER,
        ),
    ]
    rec_w = (R - L - 2 * 0.022) / 3.0
    rec_y, rec_h = 0.068, 0.130

    for idx, (r_title, r_body, accent) in enumerate(recs):
        rx = L + idx * (rec_w + 0.022)
        fig.patches.append(patches.Rectangle(
            (rx, rec_y), 0.0045, rec_h,
            facecolor=accent, edgecolor="none",
            transform=fig.transFigure,
        ))
        fig.text(rx + 0.013, rec_y + rec_h - 0.005, r_title,
                 fontsize=9.6, fontweight="bold", color=accent if accent != GREY_DARK else CHARCOAL,
                 ha="left", va="top")
        fig.text(rx + 0.013, rec_y + rec_h - 0.036, r_body,
                 fontsize=8.6, color=TEXT_DARK, ha="left", va="top", linespacing=1.42)

    # --- QUIET SINGLE-LINE IBCS AUDIT FOOTER ---
    fig.text(
        L, 0.022,
        "Source: Eurostat env_air_gge (02/06/2026)  ·  *Other net = Waste (−1.2) + Agri/minor (−0.1) + Fugitive (+0.6) = −0.7 Mt  ·  "
        "Audit check: 10 Gross leaves = 51,507.1 kt (diff 0.01 kt); 4 gas groups = 51,507.1 kt (diff 0.00 kt); empty codes excluded (not zero).",
        fontsize=7.8, color=GREY, ha="left", va="bottom",
    )

    save_chart(fig, os.path.join(CHART_DIR, "the_page_executive_dashboard.png"))


if __name__ == "__main__":
    build_the_page()
    print("Chapter 5 — The Page generated successfully.")
