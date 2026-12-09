"""Consistent chart style for every figure in the project."""
import matplotlib.pyplot as plt
import seaborn as sns

NAVY, BLUE, TEAL, RED, AMBER, GREY = "#1F3A5F", "#2F80ED", "#2BB5A0", "#E4572E", "#F2A33A", "#8A94A6"
CHURN_COLORS = {"Stayed": BLUE, "Churned": RED}


def apply_style():
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight",
        "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlecolor": NAVY,
        "axes.labelcolor": "#333", "axes.spines.top": False, "axes.spines.right": False,
        "grid.color": "#E6E9EF", "font.family": "DejaVu Sans",
    })


def rate_bar(ax, data, x, title, order=None, horizontal=False, overall=None, fmt="{:.1f}%"):
    """Bar chart of churn rate (%) with value labels and an overall-average reference line."""
    d = data if order is None else data.loc[order]
    vals = d["churn_rate"].values
    colors = [RED if v > (overall or 0) else BLUE for v in vals]
    if horizontal:
        ax.barh(d.index.astype(str), vals, color=colors)
        ax.invert_yaxis()
        if overall:
            ax.axvline(overall, color=GREY, ls="--", lw=1, label=f"Overall {overall:.1f}%")
        for i, v in enumerate(vals):
            ax.text(v + 0.5, i, fmt.format(v), va="center", fontsize=9)
        ax.set_xlabel("Churn rate (%)")
    else:
        ax.bar(d.index.astype(str), vals, color=colors)
        if overall:
            ax.axhline(overall, color=GREY, ls="--", lw=1, label=f"Overall {overall:.1f}%")
        for i, v in enumerate(vals):
            ax.text(i, v + 0.6, fmt.format(v), ha="center", fontsize=9)
        ax.set_ylabel("Churn rate (%)")
    ax.set_title(title)
    if overall:
        ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.margins(y=0.0 if horizontal else 0.16, x=0.12 if horizontal else 0.05)
