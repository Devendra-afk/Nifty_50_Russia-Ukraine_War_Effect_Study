# Power BI Dashboard Blueprint

All heavy calculations (OLS regressions, Market-Model betas, CAR, Student-*t* *p*-values, rolling realised volatility, drawdowns, and recovery durations) are **already pre-computed in Python** and exported into `data/bi_exports/`. Power BI's job is strictly **interactive exploration, slicing, and storytelling**—zero redundant math.

---

## 1. Data Model (Star Schema)

Import all 6 CSVs from `data/bi_exports/` and confirm these exact relationships (all **One-to-Many, single direction**):

- `dim_date[date]` **1 → \*** `fact_market_daily[date]`
- `dim_date[date]` **1 → \*** `fact_macro_daily[date]`
- `dim_asset[index_name]` **1 → \*** `fact_market_daily[index_name]`
- `dim_asset[index_name]` **1 → \*** `fact_event_windows[index_name]`
- `dim_asset[index_name]` **1 → \*** `fact_recovery_summary[index_name]`

*(Mark `dim_date` as your Date Table on `date` and sort `dim_date[window_label]` / `fact_event_windows[window_label]` by `window_order`.)*

---

## 2. Minimal DAX Measures (UI & Display Only)

```dax
NIFTY 50 Return % =
CALCULATE(
    SELECTEDVALUE(fact_event_windows[raw_cum_return]),
    dim_asset[index_name] = "NIFTY 50"
)

Avg India VIX = AVERAGE(fact_macro_daily[vix_close])

Peak India VIX = MAX(fact_macro_daily[vix_close])

Days VIX Above P95 = SUM(fact_macro_daily[vix_above_p95_flag])

Recovery Label =
VAR Days = SELECTEDVALUE(fact_recovery_summary[trading_days_from_event])
RETURN
    IF(ISBLANK(Days), "Not Recovered (Dec '22)", FORMAT(Days, "#,0") & " trading days")

Max Drawdown % = SELECTEDVALUE(fact_recovery_summary[max_drawdown_pct])

Selected Window CAR = SELECTEDVALUE(fact_event_windows[car])
```

---

## 3. Recommended 3-Page Layout

### Page 1 — Market Reaction & Macro Context
- **KPI Strip:** Event-Day Drop (`-4.78%`), Event-Day CAR (`-4.98%***`), Peak Brent (`$133.18`), End-2022 USD/INR (`82.72`).
- **Top Visual:** Line chart of `NIFTY 50` close (`dim_date[date]`) with vertical reference markers at `24 Feb 2022` (Invasion), `16 Mar` (Fed +25bp), `04 May` (RBI +40bp), `15 Jun` (Fed +75bp).
- **Bottom Visuals (2-col):** Synchronized `Brent Crude (USD/bbl)` & `USD/INR` line charts + summary matrix of `fact_event_windows` filtered to `NIFTY 50`.
- **Slicer:** `dim_date[period_phase]`.

### Page 2 — Volatility, Drawdown & Recovery
- **KPI Strip:** Peak India VIX (`31.98`), Days VIX > p95 (`26`), NIFTY 50 Max Drawdown (`-12.4%`), Recovery (`112 trading days`).
- **Top Visual:** Dual-series line chart comparing `India VIX` vs `NIFTY 50 20D Realised Vol` with baseline mean (`17.25`) & p95 (`23.31`) constant lines.
- **Bottom Left:** Horizontal bar chart of `trading_days_from_event` by `display_name` (slicer to toggle `Pre-Event Close (t=-11)` vs `Pre-Event Peak`).
- **Bottom Right:** Conditional-formatted table of `fact_recovery_summary` showing `recovery_status` (clearly highlighting IT & Pharma as right-censored).

### Page 3 — Sectoral Impact & Risk-Adjusted Returns
- **Slicers:** `fact_event_windows[window_label]` + `dim_asset[sector_profile]`.
- **Top Left:** Clustered bar chart comparing **Raw Cumulative Return** vs **Market-Model CAR** for all 7 sectors in the selected window (visually exposes `Bank` beta effect vs. `Auto` true shock!).
- **Top Right:** Scatter plot: `beta_vs_nifty` (X) vs `raw_cum_return` (Y), colored by `sector_profile`.
- **Bottom:** Matrix heatmap of `display_name × window_label` showing `car` with `sig_flag` tooltip, plus `car_from_m10` line chart over `t ∈ [-10, +10]`.
