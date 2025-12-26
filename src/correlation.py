# src/correlation.py
from __future__ import annotations

import pandas as pd


def corr_matrix(returns: pd.DataFrame, method: str = "pearson") -> pd.DataFrame:
    return returns.corr(method=method)


def order_tickers_by_universe(universe: dict[str, list[str]]) -> list[str]:
    ordered: list[str] = []
    for _, tickers in universe.items():
        ordered.extend(tickers)
    return ordered


def reorder_square_matrix(mat: pd.DataFrame, ordered_tickers: list[str]) -> pd.DataFrame:
    present = [t for t in ordered_tickers if t in mat.columns]
    return mat.loc[present, present]


def rolling_corr_pair(
    returns: pd.DataFrame,
    x: str,
    y: str,
    window: int,
) -> pd.Series:
    """
    Rolling correlation entre dos columnas concretas (x e y).
    Devuelve una Serie indexada por fecha.
    """
    if x not in returns.columns or y not in returns.columns:
        missing = [c for c in [x, y] if c not in returns.columns]
        raise KeyError(f"Columnas no encontradas en returns: {missing}")

    return returns[x].rolling(window=window).corr(returns[y])


def rolling_corr_pairs(
    returns: pd.DataFrame,
    pairs: list[tuple[str, str]],
    window: int,
) -> pd.DataFrame:
    """
    Rolling correlations para varios pares.
    Devuelve DataFrame con una columna por par: 'X__Y'.
    """
    out = {}
    for x, y in pairs:
        col = f"{x}__{y}"
        out[col] = rolling_corr_pair(returns, x, y, window)
    return pd.DataFrame(out).dropna(how="all")


def rolling_corr_snapshot(
    returns: pd.DataFrame,
    date: str | pd.Timestamp,
    window: int,
    method: str = "pearson",
) -> pd.DataFrame:
    """
    Matriz de correlación para un "snapshot":
    calcula correlación usando SOLO los últimos 'window' días hasta 'date'.
    """
    date = pd.Timestamp(date)
    returns_up_to = returns.loc[:date]

    if len(returns_up_to) < window:
        raise ValueError(
            f"No hay suficientes datos hasta {date.date()} para window={window}. "
            f"Filas disponibles: {len(returns_up_to)}"
        )

    window_slice = returns_up_to.tail(window)
    return corr_matrix(window_slice, method=method)
