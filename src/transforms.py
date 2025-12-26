# src/transforms.py
from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ReturnsReport:
    """Chequeos rápidos sobre retornos"""
    max_abs_return: pd.Series  # máximo retorno absoluto por ticker
    n_outliers: pd.Series      # nº de días con |return| > umbral
    start_date: pd.Timestamp   
    end_date: pd.Timestamp
    n_rows: int
    n_cols: int


def compute_log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Log returns:
        r_t = ln(P_t / P_{t-1})
        
    Ventajas: 
    - se suman en el tiempo (aprox) mejor que retornos simples
    - para cambios pequños, log return ~ return simple
    """
    # Ratio P_t / P_{t-1}
    ratio = prices / prices.shift(1)

    # log(ratio)
    log_returns = np.log(ratio)

    # Quitamos la primera fila (simepre sará NaN por el shift)
    log_returns = log_returns.dropna(how="all")

    return log_returns


def build_returns_report(
    returns: pd.DataFrame, 
    outlier_threshold: float = 0.05,
) -> ReturnsReport:
    """
    Reporte de outliers: 
    - outlier_threshold=0.05 significa 5% en log-returns (aprox).
    (en un día, 5% ya es movimiento grande para muchos activos)
    """
    max_abs = returns.abs().max().sort_values(ascending=False)    
    n_outliers = (returns.abs() > outlier_threshold).sum().sort_values(ascending=False)

    return ReturnsReport(
        max_abs_return=max_abs,
        n_outliers=n_outliers,
        start_date=returns.index.min(),
        end_date=returns.index.max(),
        n_rows=returns.shape[0],
        n_cols=returns.shape[1],
    )


def compute_simple_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Retorno simple:
        r_t = (P_t / P_{t-1}) - 1
        
    Lo dejamos por si quieres comparar con log returns.
    """
    simple = prices.pct_change()
    simple = simple.dropna(how="any")
    return simple


def total_return(log_returns: pd.DataFrame) -> pd.Series:
    """
    Retorno total en el periodo:
        r_total = r1 * r2 * ... * rT - 1
    """
    total_ret = log_returns.prod() - 1
    return total_ret