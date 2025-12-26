# src/viz.py
from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def plot_corr_heatmap(
    corr: pd.DataFrame,
    out_path: Path,
    title: str = "Correlation Heatmap (Static)",
    annot: bool = False, 
    figsize: tuple[int, int] = (10, 8),
) -> None:
    """
    Dibuja y guarda un heatmap de correlación.
    
    - annot=False: si True, escribe los número sen cada celda (puede ensuciar si hay muchos tickers)
    - figsize: tamaño de figura
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=figsize)

    # center=0 hace que el color esté "centrado" en 0
    ax = sns.heatmap(
        corr,
        vmin=-1,
        vmax=1,
        center=0,
        annot=annot,
        fmt=".2f",
        square=True,
        linewidths=0.5,
        cbar_kws={"shrink": 0.8},
    )

    ax.set_title(title)
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)

    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def plot_rolling_corr_lines(
    rolling_df: pd.DataFrame,
    out_path: Path,
    title: str,
    figsize: tuple[int, int] = (12, 6),
) -> None:
    
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=figsize)
    for col in rolling_df.columns:
        plt.plot(rolling_df.index, rolling_df[col], label=col)

    plt.axhline(0, linewidth=1)
    plt.ylim(-1, 1)
    plt.title(title)
    plt.legend(loc="best")
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def plot_rolling_corr_with_regime(
    rolling_series: pd.Series,
    regime: pd.Series,
    out_path: Path,
    title: str,
    figsize: tuple[int, int] = (12, 6),
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=figsize)

    plt.plot(rolling_series.index, rolling_series, label=rolling_series.name)
    plt.axhline(0, linewidth=1)

    # Sombrear risk-off
    in_risk_off = regime == "risk_off"
    plt.fill_between(
        rolling_series.index,
        -1,
        1,
        where=in_risk_off,
        color="red",
        alpha=0.15,
        label="Risk-Off",
    )

    plt.ylim(-1,1)
    plt.title(title)
    plt.legend(loc="best")
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()