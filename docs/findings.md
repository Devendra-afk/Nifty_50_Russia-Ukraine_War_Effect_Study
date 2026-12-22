# Findings Report: Russia–Ukraine Conflict & the Indian Equity Market (2021–2022)

**Event date (`t = 0`):** `24 February 2022`  
**Pre-event reference (`t = -11`):** `09 February 2022`  
**Estimation window (`[-250, -31]`):** 220 NSE trading days  
**Study period:** `01 Jan 2021 – 30 Dec 2022` (496 NSE trading days)

---

## Executive Summary

The outbreak of the Russia–Ukraine conflict on **24 Feb 2022** triggered a **sharp, statistically significant, but short-lived market shock** in Indian equities. `NIFTY 50` fell **`-4.78%`** on invasion day (`CAR = -4.98%`, `t = -5.31`, `p < 0.001`) while **`India VIX` peaked at `31.98` (+85.4% above its estimation-window mean)**. However, the **deeper 2022 selloff (`-12.43%` vs. `09 Feb 2022`) occurred on `17 June 2022`**, immediately after aggressive US Fed (`+75 bps`, `15 Jun`) and RBI (`+40 bps`, `04 May`) tightening—showing that post-March 2022 weakness cannot be attributed to the war alone.

Separating broad market beta from sector-specific shocks via **Market-Model OLS** exposed clear winners and casualties that raw returns alone would misread:
- **True immediate shock casualty:** `NIFTY Auto` (`[-10, +10]` raw **`-14.56%`**, **CAR `-9.97%`**, `p = 0.021`).
- **Looked bad only because of high beta:** `NIFTY Bank` fell **`-10.53%`** in `[-10, +10]`, yet its **CAR was `-3.43%` (`p = 0.269`, Not Sig.)** (`beta = 1.25`).
- **Immediate commodity tailwinds:** `NIFTY Metal` (`[-5, +5]` **CAR `+10.78%`**, `p = 0.039`) and `NIFTY Oil & Gas` (`[0, +30]` **CAR `+8.83%`**, `p = 0.048`), with Oil & Gas recovering its pre-event close in just **14 trading days**.
- **2022 rate-hike casualty (not war-day shock):** `NIFTY IT` was actually **`+1.04%`** across `[-10, +10]`, then slid **`-24.29%`** by `15 Jul 2022` and remained **unrecovered at year-end** (`-18.18%` vs. `09 Feb 2022`).

---

## Problem 1: How Did the Conflict Affect NIFTY 50 Performance?

| Window | Trading Days | Raw Return | CAR (Log) | *t*-stat | *p*-value | Significance | Annualised Vol |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `[0, 0]` (24 Feb) | 1 | **-4.78%** | **-4.98%** | -5.31 | `<0.0001` | `*** (p<0.01)` | — |
| `[-1, +1]` | 3 | -2.54% | -2.83% | -1.74 | `0.0834` | `* (p<0.10)` | 59.4% |
| `[-3, +3]` | 7 | -3.88% | -4.55% | -1.83 | `0.0680` | `* (p<0.10)` | 35.8% |
| `[-5, +5]` | 11 | **-6.22%** | **-7.35%** | -2.36 | `0.0190` | `** (p<0.05)` | 28.3% |
| `[-10, +10]` | 21 | -4.77% | -6.67% | -1.55 | `0.1221` | Not Sig. | 29.4% |
| `[0, +10]` | 11 | -2.54% | -3.50% | -1.13 | `0.2615` | Not Sig. | 34.6% |
| `[0, +30]` | 31 | **+3.58%** | +0.89% | +0.17 | `0.8645` | Not Sig. | 24.4% |
| `[0, +60]` | 61 | -5.23% | -10.55% | -1.44 | `0.1512` | Not Sig. | 23.0% |
| `[0, +120]` | 121 | +2.51% | -7.79% | -0.76 | `0.4510` | Not Sig. | 19.4% |
| `[0, End 2022]` | 211 | +6.11% | -11.97% | -0.88 | `0.3805` | Not Sig. | 17.1% |

**Takeaway:** Immediate negative abnormal returns were highly significant (`[0, 0]` and `[-5, +5]`), but faded quickly—by `t = +30` (`11 Apr 2022`), `NIFTY 50` had already rebounded `+3.58%` from its invasion-day close (`+1.21%` above the `09 Feb 2022` pre-event close).

**Sensitivity check (`t = 0` shifted to `21 Feb 2022`):** Results confirm anticipation pressure before the invasion (`[-3, +3]` `CAR = -7.17%`, `p = 0.004`; `[-10, +10]` `CAR = -10.75%`, `p = 0.013`).

---

## Problem 2: Did Market Uncertainty and Volatility Increase?

Yes—sharply and immediately:

| Metric | Value | Context |
| :--- | :---: | :--- |
| `India VIX` estimation mean (`[-250, -31]`) | **17.25** | Median `16.70`, 90th pct `22.49`, 95th pct `23.31` |
| `India VIX` pre-event close (`t = -11`, `09 Feb`) | **18.55** | Already ticking slightly above 2021 average |
| `India VIX` invasion day (`24 Feb`, `t = 0`) | **31.98** | **`+30.31%` single-day jump**, **+85.4% vs. baseline mean** (full post-event peak!) |
| Trading days above baseline p95 (`23.31`) | **26 days** | Longest consecutive streak: **16 trading days** |
| First return `<= p95 (23.31)` | `17 Mar 2022` (`t = +14`) | Elevated fear cooled from peak in ~3 weeks |
| First return `<= est. mean (17.25)` | `18 Jul 2022` (`t = +97`) | Full normalization took ~4.5 months (coinciding with Fed/RBI tightening phase) |
| `India VIX` at `30 Dec 2022` | **14.87** | **-19.9% below** `09 Feb 2022` close |
| `NIFTY 50` realised vol ratio (`[-10, +10]` / est.) | **1.97×** | `29.4%` annualised vs. `14.9%` baseline (`59.4%` inside `[-1, +1]`) |

Notably, the daily inverse correlation between `NIFTY 50` returns and `%` changes in `India VIX` **strengthened** from **`-0.61`** (estimation window) to **`-0.76`** (post-event).

---

## Problem 3: Which Sectors Were More Exposed?

### Estimation-Window Risk Profiles (`[-250, -31]`)

| Index | Profile | Beta vs. NIFTY 50 | *R²* | Est. Ann. Vol |
| :--- | :--- | :---: | :---: | :---: |
| `NIFTY Metal` | Commodity / Cyclical | **1.32** | 0.39 | **31.6%** |
| `NIFTY Bank` | Cyclical / Financials | **1.25** | 0.75 | 21.5% |
| `NIFTY Auto` | Cyclical / Input-Cost | 0.99 | 0.50 | 20.8% |
| `NIFTY Oil & Gas` | Commodity / Energy | 0.96 | 0.56 | 19.0% |
| `NIFTY IT` | Export / Rate-Sensitive | 0.76 | 0.35 | 19.2% |
| `NIFTY FMCG` | Defensive / Domestic | 0.55 | 0.38 | **13.3%** |
| `NIFTY Pharma` | Defensive / Export | **0.46** | 0.16 | 17.4% |

### Immediate Shock (`[-10, +10]`) vs. Full Post-Event (`[0, End 2022]`)

| Index | `[-10, +10]` Raw | `[-10, +10]` CAR (*p*) | `[-10, +10]` Vol | `[0, End 2022]` Raw | `[0, End 2022]` CAR (*p*) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `NIFTY Auto` | **-14.56%** | **-9.97%** (`0.021**`) | 40.3% | +11.42% | +14.44% (`0.288`) |
| `NIFTY Bank` | -10.53% | -3.43% (`0.269`) | 38.0% | +14.96% | **+22.22%** (`0.025**`) |
| `NIFTY FMCG` | -3.36% | -0.94% (`0.758`) | 25.4% | **+22.93%** | +15.10% (`0.118`) |
| `NIFTY Pharma` | -1.26% | +0.71% (`0.878`) | 25.3% | -2.92% | -8.47% (`0.563`) |
| `NIFTY Oil & Gas` | -0.47% | +3.66% (`0.316`) | 27.8% | +14.95% | +2.67% (`0.818`) |
| `NIFTY IT` | +1.04% | +2.15% (`0.634`) | 28.1% | **-16.10%** | **-48.23%** (`0.0009***`) |
| `NIFTY Metal` | **+3.43%** | +7.82% (`0.276`) | **45.3%** | +19.87% | -9.89% (`0.664`) |

**Key defensive takeaway:** `NIFTY FMCG` delivered textbook defensive protection—lowest baseline volatility (`13.3%`), shallow `-3.36%` event-window dip, and the **strongest full post-event raw return (`+22.93%`)**. By contrast, `NIFTY Pharma` stayed insulated during `[-10, +10]` (`-1.26%`) yet lagged over 2022 (`-2.92%`), showing export-defensive exposure behaves very differently from domestic staples.

---

## Problem 4: How Long Did the Market Take to Recover?

### Reference 1: Pre-Event Close (`09 Feb 2022`, `t = -11`)

| Index | Trough Date | Max Drawdown | Recovery Date | Trading Days from `t=0` | Status |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`NIFTY Oil & Gas`** | `2022-02-24` | **-8.15%** | `2022-03-17` | **14** | Recovered |
| **`NIFTY FMCG`** | `2022-03-07` | -8.67% | `2022-04-04` | **25** | Recovered |
| `NIFTY Auto` | `2022-03-07` | -18.83% | `2022-06-27` | 82 | Recovered |
| **`NIFTY 50`** | `2022-06-17` | -12.43% | `2022-08-08` | **112** | Recovered *(VIX = 19.30)* |
| `NIFTY Bank` | `2022-06-16` | -15.52% | `2022-08-11` | 114 | Recovered |
| `NIFTY Metal` | `2022-06-22` | **-24.97%** | `2022-09-05` | 129 | Recovered |
| `NIFTY Pharma` | `2022-06-17` | -13.02% | — | — | **Not recovered by 31 Dec 2022** *(right-censored; `-7.17%`)* |
| `NIFTY IT` | `2022-07-15` | -24.29% | — | — | **Not recovered by 31 Dec 2022** *(right-censored; `-18.18%`)* |

**Volatility–recovery link:** `NIFTY Oil & Gas` reclaimed its pre-event close on `17 Mar 2022` — the **exact day `India VIX` first dropped back below its baseline p95 (`23.31`)**. Broad `NIFTY 50` reclaimed `17,463.8` on `08 Aug 2022` after `India VIX` had cooled from `31.98` to **`19.30`**.

*(Note: Relative to the **2021–2022 pre-event peak** (`18,477.05` on `18 Oct 2021`), `NIFTY 50`'s drawdown was `-17.23%` and recovery took **184 trading days**, reaching that peak on `24 Nov 2022`. Full dual-reference results are in `data/bi_exports/fact_recovery_summary.csv`.)*

---

## Problem 5: Was the Impact Temporary or Persistent?

**Both—depending on the channel:**
1. **Direct invasion shock was largely temporary:** Acute fear (`VIX > 30`, `-4.78%` daily shock, `Auto` selloff) peaked on `24 Feb 2022` and started reversing within 2–6 weeks (`NIFTY 50` positive by `t = +30`).
2. **Macro spillovers persisted through H1–H2 2022:**
   - **Brent Crude** jumped from **`$94.95`** (`09 Feb`) to **`$133.18/bbl` (`08 Mar 2022`)**, stayed elevated past Q2 (`$119.81` at `t = +60`), before falling back to **`$82.82/bbl`** (`-12.8%`) by year-end.
   - **USD/INR** weakened steadily **all year**, rising from **`74.80`** (`09 Feb`) to **`82.72`** (`30 Dec 2022`, **`+10.59%`** INR depreciation)—buffering INR oil costs (`brent_inr` finished only `-3.54%` vs `09 Feb` despite USD Brent falling `-12.8%`).
   - **Central-bank tightening** drove the *second, deeper* leg down: `NIFTY 50` bottomed on `17 Jun 2022`—**two days after the US Fed's `+75 bps` hike**—and rate-sensitive `NIFTY IT` never recovered in 2022.

---

## Limitations & Methodology Notes
- **Observational event study:** Captures statistical association around `24 Feb 2022`, not isolated causal identification across all of 2022.
- **Right-censoring:** Stopping at `31 Dec 2022` means `NIFTY IT` and `NIFTY Pharma` recovery durations remain right-censored rather than observed to completion.
- **Data note:** `NIFTY OIL & GAS` had `'-'` strings for `Open/High/Low` in 148 early-2021 rows (`Close` was 100% populated across all 496 days). All analytical metrics rely strictly on `Close`.
- **Single-asset CAR variance:** Standard parametric *t*-tests assume iid residuals over the estimation window; high-volatility event windows exhibit variance clustering (mitigated by reporting exact *p*-values alongside non-parametric window snapshots and a `21 Feb 2022` sensitivity check).
