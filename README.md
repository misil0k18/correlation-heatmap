# Correlation Heatmap — Cross-Asset Portfolio Analysis

## Overview
This project analyzes how correlations across multiple asset classes evolve over time and across market regimes.  
It focuses on equities, bonds, commodities, and FX proxies, with the objective of understanding diversification behavior, systemic risk, and regime-dependent portfolio dynamics.

The project computes:
- static correlations,
- rolling correlations,
- regime-dependent correlations (risk-on vs risk-off),
and visualizes the results using heatmaps and time-series plots.

---

## Asset Universe
The analysis uses liquid ETFs and FX proxies to represent major asset classes:

- **Equities:** SPY, EFA, EEM, QQQ  
- **Rates / Bonds:** IEF (7–10Y), TLT (20Y+)  
- **Commodities:** GLD (Gold), DBC (Broad Commodities)  
- **FX:** UUP (USD Index proxy)

These instruments are chosen for liquidity, data availability, and their relevance in portfolio construction.

---

## Methodology

### 1. Data Ingestion
- Daily adjusted close prices downloaded via Yahoo Finance.
- Data aligned across assets and cleaned to ensure consistent time series.
- Missing values handled conservatively (forward-fill + common start date).

### 2. Returns
- Log returns are computed:
  
  \[
  r_t = \ln \left(\frac{P_t}{P_{t-1}}\right)
  \]

- Basic outlier checks are performed to identify abnormal price movements.

### 3. Static Correlation
- Pearson correlation matrix computed over the full sample.
- Heatmap ordered by asset class to highlight structural relationships.

### 4. Rolling Correlations
- Rolling correlations computed over multiple windows (e.g. 20d, 60d, 120d).
- Focus on key cross-asset pairs (e.g. equities vs bonds, equities vs USD).
- Rolling correlation snapshots illustrate how relationships evolve over time.

### 5. Market Regimes (Risk-On / Risk-Off)
A simple, explainable rule-based regime classification is used:

- **Risk-Off** if:
  - Equities (SPY) decline, and
  - At least 2 of the following rise: TLT, UUP, GLD
- Otherwise classified as **Risk-On**

This approach prioritizes interpretability over model complexity.

### 6. Stress vs Calm Analysis
- Returns are split by regime.
- Separate correlation matrices are computed for:
  - Risk-On (calm markets)
  - Risk-Off (stress markets)
- A difference heatmap (Stress − Calm) highlights how diversification breaks down under stress.

---

## Key Insights

- Cross-asset correlations are **not stable**; they depend strongly on market regime.
- During risk-off periods:
  - Correlations across equities increase.
  - Diversification benefits tend to decrease.
  - Bonds and USD often behave as safe havens, though not consistently.
- During calm periods:
  - Correlations are lower and more heterogeneous.
  - Diversification across asset classes is more effective.
- Static correlation matrices can be misleading if regime dynamics are ignored.

---

## How to Run

### Basic execution
```bash
python main.py
