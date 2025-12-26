# src/config.py
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class ProjectConfig:
    # Rango de fechas (lo ajustaremos luego)
    start: str = "2019-01-01"
    end: str = None # None = hasta hoy en yfinance

    # Ventanas rolling típicas (en días de mercado)
    windows: tuple[int, ...] = (20, 60, 120)

    # Universo inicial (proxies via ETFs y algunos FX)
    universe: dict[str, list[str]] = None

    # Paths del proyecto
    project_root: Path = Path(__file__).resolve().parents[1]
    data_raw: Path = project_root / "data" / "raw"
    data_processed: Path = project_root / "data" / "processed"
    out_figures: Path = project_root / "outputs" / "figures"
    out_reports: Path = project_root / "outputs" / "reports"

    @property
    def tickers_flat(self) -> list[str]:
        """Devuelve todos los ticker en un único listado, respetando el orden por categorias"""
        tickers: list[str] = []
        for _, lst in self.universe.items():
            tickers.extend(lst)
        return tickers
    

def get_config() -> ProjectConfig:
    universe = {
        "equities": [
            "SPY",  # S&P 500
            "EFA",  # MSCI EAFE
            "EEM",  # MSCI Emerging Markets
            "VNQ",  # Real Estate
            "LQD",  # Investment Grade Corporate Bonds
            "HYG",  # High Yield Corporate Bonds
            "BND",  # Total Bond Market
            "IAU",  # Gold
            "AGG",  # Aggregate Bonds
        ],
        "rates": [
            "DGS10",  # US 10-Year Treasury
            "DGS2",   # US 2-Year Treasury
            "IEF",   # 7-10 Year Treasury ETF
            "TLT",   # 20+ Year Treasury ETF
        ],
        "commodities": [
            "GLD",  # Gold ETF
            "SLV",  # Silver ETF
            "USO",  # Oil ETF
            "DBC",  # Commodities ETF
        ],
        "fx": [
            "EURUSD=X",  # Euro to US Dollar EURUSD=X a veces tiene gaps, lidiaremos con eso más tarde
            "JPY=X",     # Japanese Yen to US Dollar
            "GBPUSD=X",  # British Pound to US Dollar
            "AUDUSD=X",  # Australian Dollar to US Dollar
            "UUP",      # US Dollar Index ETF
        ],
    }
    return ProjectConfig(universe=universe)