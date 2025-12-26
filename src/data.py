# src/data.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import pandas as pd
import yfinance as yf


@dataclass(frozen=True)
class DataQualityReport:
    """Reporte simple para saber si los datos son fiables."""
    missing_pct: pd.Series          # % de missing por ticker
    start_date: pd.Timestamp        # primera fecha del dataset
    end_date: pd.Timestamp          # última fecha del dataset
    n_rows: int                     # nº de filas (días)
    n_cols: int                     # nº de columnas (tickers)


def download_adj_close(
    tickers: list[str],
    start: str,
    end: str | None = None,
    auto_adjust: bool = False,
) -> pd.DataFrame:
    """
    Descarga precios ajustados (Adj Close) para una lista de tickers.

    Nota:
    - yf.download puede devolver columnas 'multiindex' si pides varios tickers.
    - Aquí nos aseguramos de quedarnos con una tabla simple: filas=fechas, columnas=tickers
    """
    df = yf.download(
        tickers=tickers,
        start=start,
        end=end,
        auto_adjust=auto_adjust,
        progress=False,
        group_by="column",
    )

    # Caso típico con múltiples tickers:
    # df.columns puede ser MultiIndex: (PriceField, Ticker) -> ("Adj Close", "SPY")
    if isinstance(df.columns, pd.MultiIndex):
        if "Adj Close" in df.columns.get_level_values(0):
            df = df["Adj Close"]  # nos quedamos solo con Adj Close
        else:
            # fallback: si por alguna razón no existe "Adj Close"
            raise ValueError("No se encontró 'Adj Close' en los datos descargados.")

    # Si pides un solo ticker, a veces viene como Series o como DF con columnas normales.
    # Forzamos DataFrame con nombre de columna = ticker.
    if isinstance(df, pd.Series):
        df = df.to_frame(name=tickers[0])

    # Aseguramos orden de columnas como el input
    df = df.reindex(columns=tickers)

    # Aseguramos índice tipo datetime
    df.index = pd.to_datetime(df.index)
    df.sort_index(inplace=True)

    return df


def clean_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Limpieza básica:
    - quitar filas sin ningún dato
    - rellenar huecos pequeños (forward fill) de forma prudente
    - eliminar columnas completamente vacías (ticker sin datos)
    """
    # 1) Quitamos días donde TODOS son NaN (por ejemplo festivos sin datos)
    prices = prices.dropna(how="all")

    # 2) Eliminamos tickers sin nada de data
    prices = prices.dropna(axis=1, how="all")

    # 3) Relleno hacia delante:
    # Si un activo no cotiza un día pero el resto sí, forward-fill evita agujeros pequeños.
    # Esto es una decisión: es razonable para ETFs líquidos, pero lo vigilamos con el reporte.
    prices = prices.ffill()

    # 4) Si un ticker empieza más tarde, seguirá teniendo NaNs al inicio (ffill no puede inventar).
    # Decidimos cortar el dataset a partir del primer día donde TODOS tienen valor.
    prices = prices.dropna(how="any")

    return prices


def build_quality_report(prices_raw: pd.DataFrame) -> DataQualityReport:
    """
    Calcula % de missing por ticker en el raw.
    OJO: lo hacemos en raw para ver el problema real antes de ffill/cortes.
    """
    missing_pct = prices_raw.isna().mean().sort_values(ascending=False) * 100

    return DataQualityReport(
        missing_pct=missing_pct,
        start_date=prices_raw.index.min(),
        end_date=prices_raw.index.max(),
        n_rows=prices_raw.shape[0],
        n_cols=prices_raw.shape[1],
    )


def save_parquet(df: pd.DataFrame, path: Path) -> None:
    """Guarda un DataFrame en parquet (rápido y compacto)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path)


def load_or_download_prices(
    tickers: list[str],
    start: str,
    end: str | None,
    raw_path: Path,
    force_download: bool = False,
) -> pd.DataFrame:
    """
    Si existe raw_path y force_download=False, carga de disco.
    Si no, descarga y guarda.
    """
    if raw_path.exists() and not force_download:
        return pd.read_parquet(raw_path)

    prices_raw = download_adj_close(tickers=tickers, start=start, end=end)
    save_parquet(prices_raw, raw_path)
    return prices_raw


def get_prices_pipeline(
    tickers: list[str],
    start: str,
    end: str | None,
    raw_path: Path,
    clean_path: Path,
    force_download: bool = False,
) -> Tuple[pd.DataFrame, pd.DataFrame, DataQualityReport]:
    """
    Pipeline completo de Paso 2:
    - raw (descarga o carga)
    - quality report (sobre raw)
    - clean (limpieza)
    - guardado clean
    """
    prices_raw = load_or_download_prices(
        tickers=tickers,
        start=start,
        end=end,
        raw_path=raw_path,
        force_download=force_download,
    )

    report = build_quality_report(prices_raw)

    prices_clean = clean_prices(prices_raw)
    save_parquet(prices_clean, clean_path)

    return prices_raw, prices_clean, report
