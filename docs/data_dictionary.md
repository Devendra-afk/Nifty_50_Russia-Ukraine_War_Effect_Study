# Data Dictionary

## Source Datasets (`data/raw/`)
- **Equity Indices (16 CSVs, Nifty Indices official portal):** `NIFTY 50`, `NIFTY BANK`, `NIFTY IT`, `NIFTY OIL & GAS`, `NIFTY METAL`, `NIFTY AUTO`, `NIFTY FMCG`, `NIFTY PHARMA` (`2021` & `2022` files, `496` exact trading days each, `01 Jan 2021 – 30 Dec 2022`).
- **Implied Volatility (2 CSVs, NSE India official portal):** `hist_india_vix_2021.csv` & `hist_india_vix_2022.csv` (`496` exact trading days).
- **Macro Context (2 CSVs, FRED):** `DCOILBRENTEU.csv` (Brent Crude Europe spot, USD/bbl, EIA) and `DEXINUS.csv` (USD/INR spot, Fed H.10).

### Known Raw-Data Caveats (Handled in `src/clean_data.py`)
1. `NIFTY OIL & GAS_Historical_2021.csv` contains `'-'` placeholders in `Open`, `High`, and `Low` for 148 early-2021 trading days. **`Close` has zero missing values** across all 496 days; all returns, volatility, CAR, and drawdown metrics use `Close`.
2. `hist_india_vix_*.csv` contains trailing whitespace in header names (stripped cleanly).
3. `DCOILBRENTEU` and `DEXINUS` contain `15` and `21` US/UK holiday nulls respectively. After alignment to the 496 NSE trading days (`14` and `22` aligned holiday days), gaps are forward-filled strictly for macro visualization and tracked with boolean flags (`brent_is_ffilled`, `usdinr_is_ffilled`), while raw columns (`brent_usd_raw`, `usdinr_raw`) remain untouched.

---

## Power BI Star-Schema Tables (`data/bi_exports/`)

| Table | Grain | Rows | Purpose |
| :--- | :--- | :---: | :--- |
| `dim_date.csv` | 1 row per NSE trading day | 496 | Official NSE calendar, relative trading-day index `t`, window labels, phase tags, and 2022 confounder milestones. |
| `dim_asset.csv` | 1 row per index | 8 | Index display metadata, cyclical/defensive profile, estimation-window `alpha`, `beta`, `R²`, baseline volatility, and reference closes. |
| `fact_market_daily.csv` | `date × index_name` | 3,968 | Daily OHLC, simple/log returns, expected/abnormal returns, cumulative return vs `t=-11`, CAR from `t=-10`, 10D/20D annualised realised volatility, and drawdowns. |
| `fact_macro_daily.csv` | 1 row per NSE trading day | 496 | India VIX OHLC & threshold flags, NIFTY 50 realised volatility, Brent Crude (USD & INR), USD/INR, and % changes. |
| `fact_event_windows.csv` | `index_name × window_label` | 80 | Pre-computed window summary: raw cumulative return, CAR, standard error, *t*-stat, exact two-sided *p*-value, significance flag, annualised volatility, and vol ratio vs. baseline. |
| `fact_recovery_summary.csv` | `index_name × reference_type` | 16 | Drawdown & recovery metrics for both `Pre-Event Close (t=-11)` and `Pre-Event Peak (2021 to t=-1)` with explicit right-censoring status. |
