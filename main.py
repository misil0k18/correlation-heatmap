# main.py
import argparse
from datetime import datetime
from pathlib import Path
import pandas as pd

from src.config import get_config
from src.utils import ensure_dirs
from src.data import get_prices_pipeline
from src.transforms import compute_log_returns, build_returns_report
from src.correlation import (
    corr_matrix, 
    order_tickers_by_universe, 
    reorder_square_matrix,
    rolling_corr_pairs,
    rolling_corr_snapshot,
    rolling_corr_pair,
)
from src.viz import plot_corr_heatmap, plot_rolling_corr_lines, plot_rolling_corr_with_regime
from src.regimes import detect_risk_regime
from src.analysis import split_returns_by_regime


def parse_args() -> argparse.namespace:
    parser = argparse.ArgumentParser(
        description="Correlation Heatmap Project - Portfolio & Risk Analysis"
    )

    parser.add_argument(
        "--force-download",
        action="store_true",
        help="Forzar descarga de datos aunque existan en disco",
    )

    parser.add_argument(
        "--windows",
        type=int,
        nargs="+",
        default=None,
        help="Ventanas rolling (ej: --windows 20 60 120)",
    )

    return parser.parse_args()



def main() -> None:
    args = parse_args()
    cfg = get_config()

    # Si el usuario pasa ventanas por CLI, sobreescribimos config
    if args.windows is not None:
        cfg = cfg.__class__(
        start=cfg.start,
        end=cfg.end,
        windows=tuple(args.windows),
        universe=cfg.universe,
        )
    
    ensure_dirs(
        cfg.data_raw,
        cfg.data_processed,
    )

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    fig_dir = cfg.out_figures / run_id
    rep_dir = cfg.out_reports / run_id

    ensure_dirs(fig_dir, rep_dir)

    # Paths de este paso
    raw_path = cfg.data_raw / "prices_raw.parquet"
    clean_path = cfg.data_processed / "prices_clean.parquet"
    returns_path = cfg.data_processed / "returns_log.parquet"

    corr_path = fig_dir / "corr_static.png"

    # Paso 2 (si ya existe, lo carga)
    _, prices_clean, _ = get_prices_pipeline(
        tickers=cfg.tickers_flat,
        start=cfg.start,
        end=cfg.end,
        raw_path=raw_path,
        clean_path=clean_path,
        force_download=args.force_download,
    )

    # Paso 3
    returns_log = compute_log_returns(prices_clean)
    returns_log.to_parquet(returns_path)

    # Paso 4 (correlación estática + heatmap)
    corr = corr_matrix(returns_log, method="pearson")

    ordered = order_tickers_by_universe(cfg.universe)
    corr_ordered = reorder_square_matrix(corr, ordered)

    # Paso 5 rolling correlations (pares clave)
    pairs = [
        ("SPY", "TLT"),
        ("SPY", "IEF"),
        ("SPY", "GLD"),
        ("SPY", "UUP"),
        ("EEM", "UUP"),
    ]

    for w in cfg.windows:
        roll_df = rolling_corr_pairs(returns_log, pairs=pairs, window=w)
        out_line=fig_dir / f"rolling_corr_pairs_{w}d.png"
        plot_rolling_corr_lines(
            rolling_df=roll_df,
            out_path=out_line,
            title=f"Rolling correlations (window={w}d)",
        )
        print(f"Rolling pairs {w}d guardado: {out_line}")

    # Paso 5.2 Snapshots (heatmaps en fechas seleccionadas)
    # Elegimos 4 fechas automáticamente: ~25%, 50%, 75% y último punto del histórico
    idx = returns_log.index
    snapshot_dates = [
        idx[int(len(idx)*0.25)],
        idx[int(len(idx)*0.5)],
        idx[int(len(idx)*0.75)],
        idx[-1],
    ]

    ordered = order_tickers_by_universe(cfg.universe)

    # Usamos una ventana "media" para snapshots (por ejemplo 60d si existe)
    snapshot_window = 60 if 60 in cfg.windows else cfg.windows[0]

    for d in snapshot_dates:
        snap_corr = rolling_corr_snapshot(returns_log, date=d, window=snapshot_window, method="pearson")
        snap_corr = reorder_square_matrix(snap_corr, ordered)
        date_str = pd.Timestamp(d).strftime("%Y-%m-%d")
        out_snap = fig_dir / f"corr_snapshot_{snapshot_window}d_{date_str}.png"

        plot_corr_heatmap(
            corr=snap_corr,
            out_path=out_snap,
            title=f"Correlation Snapshot ({snapshot_window}d) up to {date_str}",
            annot=False,
            figsize=(10, 8),
        )
        print(f"Snapshot heatmap guardado: {out_snap}")

    # Paso 6 Regímenes
    regime = detect_risk_regime(
        returns = returns_log,
        equity="SPY",
        safe_assets=["TLT", "UUP", "GLD"],
        min_safe_up=2,
    )

    for p in pairs:
        pairs_roll = rolling_corr_pair(
            returns=returns_log,
            x=p[0],
            y=p[1],
            window=cfg.windows[1],
        )
        pairs_roll.name = f"{p[0]}_{p[1]}_{cfg.windows[1]}d"

        out_regime_plot = fig_dir / f"rolling_corr_{p[0]}_{p[1]}_{cfg.windows[1]}d_regime.png"

        plot_rolling_corr_with_regime(
            rolling_series=pairs_roll,
            regime=regime,
            out_path=out_regime_plot,
            title=f"{p[0]} vs {p[1]} Rolling Correlation (with Risk Regime)",
        )

        print(f"Rolling corr con régimen guardado {out_regime_plot}")

    calm_returns, stress_returns = split_returns_by_regime(
        returns=returns_log,
        regime=regime,
    )

    print("\nTamaño de muestras:")
    print(f"Calm days: {len(calm_returns)}")
    print(f"Stress days: {len(stress_returns)}")

    # Correlación en calm
    corr_calm = corr_matrix(calm_returns, method="pearson")
    corr_calm = reorder_square_matrix(corr_calm, ordered)

    # Correlación en stress
    corr_stress = corr_matrix(stress_returns, method="pearson")
    corr_stress = reorder_square_matrix(corr_stress, ordered)

    out_calm = fig_dir / "corr_calm.png"
    out_stress = fig_dir / "corr_stress.png"

    plot_corr_heatmap(
        corr=corr_calm,
        out_path=out_calm,
        title="Correlation Heatmap - Calm (Risk-on)",
        annot=False,
        figsize=(10, 8),
    )

    plot_corr_heatmap(
        corr=corr_stress,
        out_path=out_stress,
        title="Correlation Heatmap - Stress (Risk-Off)",
        annot=False,
        figsize=(10, 8),
    )

    print("Heatmaps Stress vs Calm guardados.")

    # Diferencia estructural
    corr_diff = corr_stress - corr_calm
    out_diff = fig_dir / "corr_stress_minus_calm.png"

    plot_corr_heatmap(
        corr=corr_diff,
        out_path=out_diff,
        title="Correlation Difference (Stress - Calm)",
        annot=False,
        figsize=(10 ,8),
    )

    print("Heatmap diferencia Stress - Calm guardado.")

if __name__ == "__main__":
    main()
        