# Russia–Ukraine Conflict & the Indian Equity Market (Event Study)

An independent **event-study analysis** examining how the Russia–Ukraine conflict (`24 Feb 2022`) was associated with **NIFTY 50 returns**, **market volatility (India VIX & realised volatility)**, **sector-specific abnormal returns (7 NSE sectors)**, and **subsequent recovery** through **December 2022**—contextualized with **Brent Crude** and **USD/INR**.

---

## Single-Responsibility Toolchain (Zero Redundancy)
- **Python** (`pandas`, `numpy`, `matplotlib`, `seaborn`): Data cleaning, NSE trading-calendar alignment, constant-mean & OLS Market-Model event study, exact Student-*t* significance tests, volatility/drawdown/recovery engine, statistical charts, and BI star-schema exports.
- **Power BI**: Interactive 3-page report built on pre-computed star-schema exports (`data/bi_exports/`), using DAX strictly for UI slicing and display.
- **Git / GitHub**: Reproducible pipeline, methodology documentation, data dictionary, and executive findings.

*(SQL is intentionally omitted—for ~5k–10k daily time-series rows, duplicating Python's regressions and rolling volatility in SQL adds zero analytical value.)*

---

## Headline Findings
- **Sharp, significant invasion-day shock:** `NIFTY 50` fell **`-4.78%`** on `24 Feb 2022` (`CAR = -4.98%`, `t = -5.31`, `p < 0.001`); `[-5, +5]` CAR reached **`-7.35%`** (`p = 0.019`).
- **Fear peaked immediately:** `India VIX` jumped **`+30.3%` in a single day to `31.98`** (+85.4% above estimation mean `17.25`), returning below its 95th percentile (`23.31`) in **14 trading days** (`17 Mar 2022`).
- **Market Model vs. raw returns matter:** `NIFTY Bank` dropped `-10.53%` in `[-10, +10]`, but its risk-adjusted **CAR was `-3.43%` (`p = 0.27`, Not Sig.)** due to high beta (`1.25`). **`NIFTY Auto`** was the true sector-specific casualty (`-14.56%` raw, **`-9.97%` CAR, `p = 0.021`**), while **`NIFTY Metal`** surged (`[-5, +5]` **`+10.78%` CAR, `p = 0.039`**) and **`NIFTY Oil & Gas`** recovered in just **14 trading days**.
- **2022 confounders drove the deeper trough:** `NIFTY 50` rebounded `+3.58%` by `t = +30`, then hit its real trough (`-12.43%` vs. `09 Feb 2022`) on **`17 Jun 2022`**—two days after the US Fed's `+75 bps` hike. **`NIFTY IT`** (`-18.18%` at year-end) and **`NIFTY Pharma`** (`-7.17%`) remained **unrecovered by 31 Dec 2022** (right-censored).

---

## Key Charts (`outputs/charts/`)
- [`01_nifty50_macro_timeline.png`](outputs/charts/01_nifty50_macro_timeline.png) — NIFTY 50, Brent Crude, USD/INR & 2022 central-bank milestones
- [`02_event_window_car.png`](outputs/charts/02_event_window_car.png) — CAR trajectories across `[-10, +10]`
- [`03_volatility_vix_vs_realised.png`](outputs/charts/03_volatility_vix_vs_realised.png) — India VIX vs. 20D annualised realised volatility
- [`04_sector_raw_vs_car_heatmap.png`](outputs/charts/04_sector_raw_vs_car_heatmap.png) — Raw returns vs. Market-Model CARs across horizons
- [`05_drawdown_and_recovery.png`](outputs/charts/05_drawdown_and_recovery.png) — Cumulative performance & recovery vs. pre-event close (`09 Feb 2022`)
- [`06_sector_beta_vs_shock.png`](outputs/charts/06_sector_beta_vs_shock.png) — Pre-event beta vs. shock & full-year post-event returns

---

## Repository Structure
```text
├── data/
│   ├── raw/              # 20 untouched CSVs (Nifty Indices, NSE India VIX, FRED)
│   ├── processed/        # Aligned panel, wide matrix & JSON quality audit
│   └── bi_exports/       # 6 star-schema CSVs ready for Power BI
├── src/
│   ├── validate_raw_data.py
│   ├── clean_data.py
│   └── event_study.py
├── outputs/
│   ├── charts/           # 6 publication-grade PNG charts
│   └── event_study_summary.json
├── docs/
│   ├── methodology.md
│   ├── data_dictionary.md
│   ├── findings.md
│   └── dashboard_blueprint.md
└── dashboard/            # Place Power BI .pbix & screenshots here
```

## Reproduce the Analysis
```bash
python src/clean_data.py
python src/event_study.py
```

## Documentation
- [Methodology](docs/methodology.md)
- [Data Dictionary](docs/data_dictionary.md)
- [Full Findings Report](docs/findings.md)
- [Power BI Dashboard Blueprint](docs/dashboard_blueprint.md)
