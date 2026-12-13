"""
chart_style.py
Minimalist IBCS + Rui Mendes visual system for NOVA IMS AVD (2026/2027).

Design ethos:
- 3-second readability: ONE chart = ONE message = ZERO visual clutter.
- Clean 2-line IBCS header (plain-English message + calm identification line) + thin rule.
- Zero gridlines, zero floating text boxes, zero callout arrows, zero redundant axes.
- House palette: Navy (#1F3864), Charcoal (#262626), Grey (#7F7F7F / #D9D9D9), Amber (#D95F02).
"""
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

NAVY = "#1F3864"
CHARCOAL = "#262626"
TEXT_DARK = "#333333"
GREY_DARK = "#595959"
GREY = "#7F7F7F"
GREY_MID = "#A6A6A6"
GREY_LIGHT = "#D9D9D9"
AMBER = "#D95F02"
WHITE = "#FFFFFF"


def apply_ibcs_style() -> None:
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans"],
        "axes.edgecolor": CHARCOAL,
        "axes.linewidth": 1.0,
        "axes.facecolor": WHITE,
        "figure.facecolor": WHITE,
        "savefig.facecolor": WHITE,
        "savefig.dpi": 300,
        "text.color": TEXT_DARK,
        "axes.labelcolor": GREY_DARK,
        "xtick.color": GREY_DARK,
        "ytick.color": CHARCOAL,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 10.0,
        "axes.grid": False,
        "legend.frameon": False,
    })


def ibcs_ax(
    ax: plt.Axes,
    baseline_axis: str = "none",
    show_x_ticks: bool = False,
    show_y_ticks: bool = False,
) -> None:
    for side in ("top", "right", "bottom", "left"):
        ax.spines[side].set_visible(False)

    if baseline_axis in ("bottom", "both"):
        ax.spines["bottom"].set_visible(True)
        ax.spines["bottom"].set_color(CHARCOAL)
        ax.spines["bottom"].set_linewidth(1.1)
    if baseline_axis in ("left", "both"):
        ax.spines["left"].set_visible(True)
        ax.spines["left"].set_color(CHARCOAL)
        ax.spines["left"].set_linewidth(1.1)

    ax.tick_params(
        axis="x",
        bottom=show_x_ticks,
        labelbottom=show_x_ticks,
        length=3 if show_x_ticks else 0,
        color=CHARCOAL,
        pad=6,
    )
    ax.tick_params(
        axis="y",
        left=show_y_ticks,
        labelleft=show_y_ticks,
        length=0,
        color=CHARCOAL,
        pad=8,
    )


def add_ibcs_header(
    fig: plt.Figure,
    message: str,
    subtitle: str,
    footer: str = "Source: Eurostat env_air_gge (02/06/2026)",
    left_x: float = 0.07,
    right_x: float = 0.93,
    msg_y: float = 0.935,
    sub_y: float = 0.865,
    rule_y: float = 0.818,
    footer_y: float = 0.030,
) -> None:
    """Minimalist IBCS title block: bold message, calm subtitle, crisp rule, quiet footer."""
    fig.text(left_x, msg_y, message, fontsize=14.0, fontweight="bold", color=NAVY, ha="left", va="top")
    fig.text(left_x, sub_y, subtitle, fontsize=10.0, color=GREY_DARK, ha="left", va="top")
    fig.add_artist(Line2D([left_x, right_x], [rule_y, rule_y], transform=fig.transFigure,
                          color=CHARCOAL, linewidth=1.0))
    fig.text(left_x, footer_y, footer, fontsize=8.0, color=GREY, ha="left", va="bottom")


def verify_reconciliation(parts_sum: float, reported_total: float, label: str, tol: float = 0.05) -> None:
    diff = abs(parts_sum - reported_total)
    assert diff <= tol, f"RECONCILIATION FAILED [{label}]: diff={diff:.4f}"


def save_chart(fig: plt.Figure, out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fig.savefig(out_path, dpi=300, facecolor=WHITE)
    plt.close(fig)
    print(f"Saved: {out_path}")
