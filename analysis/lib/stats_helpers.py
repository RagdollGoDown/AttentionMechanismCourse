"""Plotting and effect-size helpers.

Adapted from the CS-411 statistics session (P. Jermann, `shared/stats_helpers.py` and
`shared/course_style.py`, themselves adapted from C. Hardebolle, P. Jermann, R. Tormey, CC BY-NC-SA 4.0).
Only the pieces our analysis uses are kept; `partial_eta_sq_ci` and `plot_pre_post` are ours.
"""
from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import optimize, stats

COLS = {"ink": "#1F2A44", "teal": "#1F7A8C", "ochre": "#E2A23B", "rust": "#B5443A",
        "sage": "#6B8E4E", "mist": "#D8D4C7", "paper": "#FBFAF7"}
# Same colours as the lecture: AI = teal, control (the lecture's noAI) = ochre.
COND_COLS = {"ai": COLS["teal"], "control": COLS["ochre"]}
COND_ORDER = ["control", "ai"]


def use_course_style(base_size: int = 11) -> None:
    mpl.rcParams.update({
        "figure.figsize": (7, 4.2), "figure.dpi": 110,
        "figure.facecolor": COLS["paper"], "axes.facecolor": COLS["paper"],
        "axes.edgecolor": COLS["ink"], "axes.labelcolor": COLS["ink"], "axes.titlecolor": COLS["ink"],
        "xtick.color": COLS["ink"], "ytick.color": COLS["ink"], "text.color": COLS["ink"],
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": COLS["mist"], "grid.linewidth": 0.6,
        "font.size": base_size, "axes.titlesize": base_size + 1, "axes.titleweight": "bold",
        "savefig.bbox": "tight", "savefig.facecolor": COLS["paper"],
    })


# ---------------------------------------------------------------------------
# Descriptives and plots (from the lecture)
# ---------------------------------------------------------------------------
def mean_ci(df, dv, group, conf=0.95):
    """Mean, SD, n and confidence interval of `dv` for each level of `group`."""
    def _one(x):
        x = x.dropna()
        n, m, sd = len(x), x.mean(), x.std(ddof=1)
        half = stats.t.ppf(0.5 + conf / 2, n - 1) * sd / np.sqrt(n) if n > 1 else np.nan
        return pd.Series({"n": n, "mean": m, "sd": sd, "median": x.median(), "ci_low": m - half, "ci_high": m + half})
    return df.groupby(group, observed=True)[dv].apply(_one).unstack()


def plot_box_strip(df, dv, group, ax=None, title=None, ylabel=None, order=COND_ORDER, seed=1):
    """Boxplot with every participant drawn on top (small n: show the points)."""
    rng = np.random.default_rng(seed)
    ax = ax or plt.gca()
    levels = [lvl for lvl in order if lvl in set(df[group])]
    data = [df.loc[df[group] == lvl, dv].dropna() for lvl in levels]
    ax.boxplot(data, positions=range(len(levels)), widths=0.45, showfliers=False,
               medianprops={"color": COLS["ink"], "lw": 2}, boxprops={"color": COLS["ink"]},
               whiskerprops={"color": COLS["ink"]}, capprops={"color": COLS["ink"]})
    for i, (lvl, y) in enumerate(zip(levels, data)):
        ax.scatter(i + rng.uniform(-0.12, 0.12, len(y)), y, s=28, alpha=0.75, color=COND_COLS.get(lvl, COLS["teal"]), zorder=3)
    ax.set_xticks(range(len(levels)), [f"{lvl}\n(n = {len(y)})" for lvl, y in zip(levels, data)])
    ax.set_ylabel(ylabel or dv)
    ax.set_title(title or f"{dv} by {group}")
    return ax


def qq_plot(x, ax=None, color=None, title=None):
    """Normal Q-Q plot: observed values against normal quantiles, with reference line."""
    ax = ax or plt.gca()
    (osm, osr), (slope, intercept, _) = stats.probplot(pd.Series(x).dropna(), dist="norm")
    ax.scatter(osm, osr, s=18, color=color or COLS["teal"], alpha=0.85)
    ax.plot(osm, slope * osm + intercept, color=COLS["rust"], lw=1.5)
    ax.set(xlabel="Normal quantiles", ylabel="Observed values", title=title or "Normal Q-Q plot")
    return ax


def plot_pre_post(df, pre, post, group="condition", ax_pair=None, ylabel="Score (%)", marked=None, marked_label=None):
    """One line per participant from pre-test to post-test, one panel per condition (M4: individual scores).

    `marked`: a boolean column; those participants are drawn dashed (e.g. a rule-based tutor reply).
    """
    axes = ax_pair if ax_pair is not None else plt.subplots(1, 2, figsize=(8, 3.8), sharey=True)[1]
    for ax, lvl in zip(axes, COND_ORDER):
        sub = df[df[group] == lvl]
        shown = False
        for _, r in sub.iterrows():
            dashed = bool(marked and r[marked])
            ax.plot([0, 1], [r[pre], r[post]], "--o" if dashed else "-o", color=COND_COLS[lvl], alpha=0.55, ms=4,
                    mfc="white" if dashed else COND_COLS[lvl],
                    label=marked_label if dashed and not shown else None)
            shown = shown or dashed
        ax.plot([0, 1], [sub[pre].mean(), sub[post].mean()], "-o", color=COLS["ink"], lw=3, ms=7, label="mean")
        ax.set_xticks([0, 1], ["pre-test", "post-test"])
        ax.set_xlim(-0.25, 1.25)
        ax.set_title(f"{lvl} (n = {len(sub)})")
        ax.legend(loc="lower right", fontsize=9)
    axes[0].set_ylabel(ylabel)
    return axes


# ---------------------------------------------------------------------------
# Effect sizes
# ---------------------------------------------------------------------------
def cohens_d(x, y):
    """Cohen's d for two independent groups (pooled SD)."""
    x, y = pd.Series(x).dropna(), pd.Series(y).dropna()
    nx, ny = len(x), len(y)
    sp = np.sqrt(((nx - 1) * x.var(ddof=1) + (ny - 1) * y.var(ddof=1)) / (nx + ny - 2))
    return (x.mean() - y.mean()) / sp


def cohens_d_ci(x, y, conf=0.95):
    """Cohen's d with an approximate confidence interval (normal approximation)."""
    x, y = pd.Series(x).dropna(), pd.Series(y).dropna()
    n1, n2 = len(x), len(y)
    d = cohens_d(x, y)
    se = np.sqrt((n1 + n2) / (n1 * n2) + d ** 2 / (2 * (n1 + n2)))
    z = stats.norm.ppf(0.5 + conf / 2)
    return d, d - z * se, d + z * se


def partial_eta_sq_ci(F, df1, df2, conf=0.95):
    """Partial eta squared of an effect and its confidence interval.

    The interval inverts the noncentral F distribution (Steiger, 2004): find the noncentrality
    lambda whose distribution puts the observed F at the upper and lower tail, then
    eta_p^2 = lambda / (lambda + df1 + df2 + 1).
    """
    eta = F * df1 / (F * df1 + df2)
    alpha = 1 - conf

    def lam_for(p):
        f = lambda lam: stats.ncf.cdf(F, df1, df2, lam) - p
        if f(0) < 0:          # even lambda = 0 puts F below this quantile: bound is 0
            return 0.0
        return optimize.brentq(f, 0, 1000)

    lo, hi = lam_for(1 - alpha / 2), lam_for(alpha / 2)
    to_eta = lambda lam: lam / (lam + df1 + df2 + 1)
    return eta, to_eta(lo), to_eta(hi)
