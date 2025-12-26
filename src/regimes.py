# src/regimes.py
from __future__ import annotations

import pandas as pd


def detect_risk_regime(
    returns: pd.DataFrame,
    equity: str = "SPY",
    safe_assets: list[str] | None = None,
    min_safe_up: int = 2,
) -> pd.Series:
    """
    Detecta régimen Risk-On / Risk-Off usando reglas simples.

    Regla:
    - Risk-Off si:
        equity return < 0
        y al menos 'min_safe_up' activos refugio tienen return > 0

    Devuelve:
    - Serie con valores: "risk_on" o "risk_off"
    """
    if safe_assets is None:
        safe_assets = ["TLT", "UUP", "GLD"]

    # Comprobaciones básicas
    needed = [equity] + safe_assets
    missing = [c for c in needed if c not in returns.columns]
    if missing:
        raise KeyError(f"Faltan columnas necesarias para regímenes: {missing}")

    # Equity cae
    equity_down = returns[equity] < 0

    # Cuántos refugios suben cada día
    safe_up_count = (returns[safe_assets] > 0).sum(axis=1)

    # Regla Risk-Off
    risk_off = equity_down & (safe_up_count >= min_safe_up)

    regime = pd.Series(
        data="risk_on",
        index=returns.index,
        name="regime",
    )
    regime[risk_off] = "risk_off"

    return regime
