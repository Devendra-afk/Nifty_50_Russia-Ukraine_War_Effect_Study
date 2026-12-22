# Event-Study Methodology: Russia–Ukraine Conflict & the Indian Equity Market

## 1. Objective
To evaluate how the outbreak of the Russia–Ukraine conflict was associated with changes in the Indian equity market—examining **NIFTY 50 returns**, **market volatility (India VIX & realised volatility)**, **sector-wise performance**, and **subsequent recovery** through **December 2022**.

> **Analytical posture:** Association, not absolute causation. Multiple macroeconomic shocks unfolded in 2022 (US Fed tightening, RBI rate hikes, global inflation, energy price spikes). We quantify the market's reaction around the invasion date and explicitly overlay **Brent Crude** and **USD/INR** to contextualize post-event moves.

---

## 2. Scope & Study Period

| Parameter | Choice | Rationale |
| :--- | :--- | :--- |
| **Sample period** | `01 Jan 2021 – 31 Dec 2022` | Provides ~250+ pre-event trading days for a stable baseline and ~10 months post-event to track immediate reaction, short/medium-term adjustment, and 2022 recovery. |
| **Primary event date (`t = 0`)** | `24 Feb 2022` | Date of Russia's full-scale invasion of Ukraine (confirmed NSE trading day, Thursday). |
| **Sensitivity event check** | `21 Feb 2022` | Escalation prior to invasion (recognition of breakaway regions) checked as a robustness note. |
| **Why stop at Dec 2022?** | Bounded calendar-year study | Clean 2-year pre/post window (`CY 2021` vs `CY 2022`) avoiding spillover from unrelated 2023 market regimes. **Caveat:** Any index/sector that has *not* reclaimed its pre-event reference level by `31 Dec 2022` is explicitly labeled **"Not recovered within study window (right-censored)"** rather than dropped or extrapolated. |

---

## 3. Event-Study Windows (NSE Trading Days)

Windows are indexed by NSE trading days `t` relative to `t = 0` (`24 Feb 2022`):

| Window | Trading-Day Range | Purpose |
| :--- | :--- | :--- |
| **Estimation window** | `t = -250` to `t = -31` (~220 trading days) | Estimate normal return parameters ($\mu$, $\alpha$, $\beta$) and baseline volatility cleanly separated from pre-invasion rumors. |
| **Pre-event buffer** | `t = -30` to `t = -11` | Avoids leakage/anticipation effects contaminating the estimation baseline. |
| **Primary event window** | `t = -10` to `t = +10` | Captures immediate anticipation, shock day (`t = 0`), and initial digestion. |
| **Tight shock sub-windows** | `[-1, +1]`, `[-3, +3]`, `[-5, +5]` | Standard event-study robustness windows for sharp reactions. |
| **Post-event observation** | `t = +1` to `+30`, `+60`, `+120`, and end of `CY 2022` | Short-term adjustment, medium-term performance, and longer-term recovery tracking. |

*(Exact calendar dates for each window boundary will be stamped programmatically from the NSE trading calendar during cleaning.)*

---

## 4. Datasets & Assets

1. **Broad Market Benchmark:** `NIFTY 50` (daily OHLC)
2. **Implied Volatility:** `India VIX` (daily OHLC)
3. **Sectoral Indices (7 core sectors — cyclical, commodity, export & defensive mix):**
   - `NIFTY Bank` (financials / credit / macro sensitivity)
   - `NIFTY IT` (global revenue / USD-INR & US rate-hike sensitivity)
   - `NIFTY Oil & Gas` (direct crude-oil & refining sensitivity — sharper proxy than broad Energy)
   - `NIFTY Metal` (global commodity & Russia–Ukraine supply-chain exposure)
   - `NIFTY Auto` (input costs / supply-chain sensitivity)
   - `NIFTY FMCG` (domestic consumer demand / pure defensive)
   - `NIFTY Pharma` (healthcare / export defensive)
4. **Macro Context Series (non-equity confounders):**
   - **Brent Crude Oil Spot Price (`DCOILBRENTEU`, USD/bbl)** — FRED / EIA
   - **USD/INR Exchange Rate (`DEXINUS`)** — FRED / Federal Reserve H.10

---

## 5. Mathematical Definitions

### Returns
Using daily closing prices $P_t$:
- **Log returns (for additive aggregation & modeling):** $r_t = \ln(P_t / P_{t-1})$
- **Simple percentage returns (for intuitive reporting & dashboard display):** $R_t = (P_t / P_{t-1}) - 1$

### Abnormal Returns & CAR
- **NIFTY 50 (Constant-Mean Return Model):** Because NIFTY 50 *is* the domestic market benchmark, expected return is estimated from its own estimation-window mean log return $\bar{r}_{\text{est}}$:
  $$AR_t = r_t - \bar{r}_{\text{est}}$$
- **Sectoral Indices (Market Model via OLS):** Separates *sector-specific* shock from *broad NIFTY 50* movement. Regress sector return on NIFTY 50 return over `[-250, -31]`:
  $$r_{i,t} = \alpha_i + \beta_i r_{m,t} + \varepsilon_{i,t} \implies AR_{i,t} = r_{i,t} - (\hat{\alpha}_i + \hat{\beta}_i r_{m,t})$$
- **Cumulative Abnormal Return (CAR):**
  $$CAR_i[t_1, t_2] = \sum_{t=t_1}^{t_2} AR_{i,t}$$
- **Significance Testing:** Standard parametric *t*-test using estimation-window residual standard deviation $\hat{\sigma}_i$, cross-checked with a non-parametric sign/Wilcoxon check where appropriate.

### Volatility Metrics
- **Implied Volatility:** `India VIX` close, % change vs. estimation-window mean/median, and trading days above baseline upper band (e.g., 95th percentile of estimation window).
- **Realised Volatility:** 10-day and 20-day rolling standard deviation of log returns, annualised as:
  $$\sigma_{\text{ann}} = \sigma_{\text{daily}} \times \sqrt{252}$$

### Drawdown & Recovery
- **Pre-event reference level:** Close on `t = -11` (pre-event window boundary) *and* rolling 2021–2022 peak close (both reported clearly so reference choice is transparent).
- **Drawdown series:** $DD_t = \frac{P_t}{\max_{s \le t} P_s} - 1$
- **Post-event max drawdown:** Worst drop from pre-event reference level (or peak) inside `[t = -10, 31 Dec 2022]`.
- **Recovery duration:** Trading days (and calendar days) from `t = 0` (and from trough) until the closing price first closes $\ge$ the pre-event reference level. Marked right-censored if unrecovered by `31 Dec 2022`.

---

## 6. Key 2022 Confounding Events (Context Timeline)
To avoid attributing all 2022 moves to the conflict, our report & dashboard annotate:
- **24 Feb 2022:** Russia–Ukraine invasion begins
- **16 Mar 2022:** US Fed begins 2022 rate-hike cycle (+25 bps)
- **04 May 2022:** RBI unscheduled repo-rate hike (+40 bps)
- **15 Jun 2022:** US Fed +75 bps hike (largest since 1994)
- **Throughout Q2–Q4 2022:** Sustained elevated inflation & aggressive global tightening

---

## 7. Single-Responsibility Toolchain
- **Python:** All data cleaning, alignment, statistical calculations, event-study econometrics, volatility, drawdowns, static analytical charts, and BI export generation.
- **Power BI:** Interactive exploration, window/sector slicing, and visual storytelling (no redundant regression math).
- **Git / GitHub:** Documentation, version control, and portfolio presentation.
