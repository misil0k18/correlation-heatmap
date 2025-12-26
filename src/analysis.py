# src/analysis.py
from __future__ import annotations

import pandas as pd


def split_returns_by_regime(
    returns: pd.DataFrame,
    regime: pd.Series,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    if not returns.index.equals(regime.index):
        raise ValueError("Index de returns y remie no coincide")
    
    calm = returns[regime == "risk_on"]
    stress = returns[regime == "risk_off"]

    return calm, stress
    