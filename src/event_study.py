"""Event-study econometrics, volatility, drawdown/recovery, macro context, charts & BI exports.

Single analytical engine for the Russia-Ukraine Conflict & NIFTY 50 Event Study.
Uses only numpy, pandas, matplotlib, seaborn, and stdlib math (exact Student-t p-values).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
BI_DIR = PROJECT_ROOT / "data" / "bi_exports"
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"
OUT_DIR = PROJECT_ROOT / "outputs"

for d in (BI_DIR, CHART_DIR, OUT_DIR):
    d.mkdir(parents=True, exist_ok=True)

EVENT_DATE = pd.Timestamp("2022-02-24")
REF_T = -11  # Close immediately prior to primary event window [-10, +10]
EST_MIN, EST_MAX = -250, -31
ANNUAL_FACTOR = 252

# Windows defined as (label, t_start, t_end, category, sort_order)
WINDOWS = [
    ("[-1, +1]", -1, 1, "Event Sub-window", 1),
    ("[-3, +3]", -3, 3, "Event Sub-window", 2),
    ("[-5, +5]", -5, 5, "Event Sub-window", 3),
    ("[-10, +10]", -10, 10, "Primary Event", 4),
    ("[0, 0]", 0, 0, "Event Day", 0),
    ("[0, +10]", 0, 10, "Post-Event", 5),
    ("[0, +30]", 0, 30, "Post-Event", 6),
    ("[0, +60]", 0, 60, "Post-Event", 7),
    ("[0, +120]", 0, 120, "Post-Event", 8),
    ("[0, End 2022]", 0, 210, "Post-Event", 9),
]

CONFOUNDERS = [
    (pd.Timestamp("2022-02-24"), "Invasion\n(24 Feb)", "#b91c1c"),
    (pd.Timestamp("2022-03-16"), "US Fed +25bp\n(16 Mar)", "#6b7280"),
    (pd.Timestamp("2022-05-04"), "RBI +40bp\n(04 May)", "#d97706"),
    (pd.Timestamp("2022-06-15"), "US Fed +75bp\n(15 Jun)", "#4b5563"),
]

# Clean editorial styling
sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#d1d5db",
    "grid.color": "#e5e7eb",
    "grid.linewidth": 0.7,
    "font.family": "DejaVu Sans",
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "savefig.dpi": 180,
    "savefig.bbox": "tight",
})

PALETTE = {
    "NIFTY 50": "#111827",
    "NIFTY Bank": "#2563eb",
    "NIFTY IT": "#7c3aed",
    "NIFTY Oil & Gas": "#ea580c",
    "NIFTY Metal": "#0891b2",
    "NIFTY Auto": "#ca8a04",
    "NIFTY FMCG": "#16a34a",
    "NIFTY Pharma": "#db2777",
}


# ---------------------------------------------------------------------------
# Exact Student-t two-sided p-value (no scipy dependency required)
# ---------------------------------------------------------------------------
def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-12
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        del_ = d * c
        h *= del_
        if abs(del_ - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_pvalue_two_sided(t_stat: float, df: int) -> float:
    if not np.isfinite(t_stat) or df <= 0:
        return float("nan")
    x = df / (df + t_stat * t_stat)
    return float(betainc(df / 2.0, 0.5, x))


def sig_label(p: float) -> str:
    if not np.isfinite(p):
        return ""
    if p < 0.01:
        return "*** (p<0.01)"
    if p < 0.05:
        return "** (p<0.05)"
    if p < 0.10:
        return "* (p<0.10)"
    return "Not Sig."


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------
def main() -> None:
    long_df = pd.read_csv(PROCESSED_DIR / "market_panel_long.csv", parse_dates=["date"])
    wide_df = pd.read_csv(PROCESSED_DIR / "market_wide.csv", parse_dates=["date"])
    cal_df = pd.read_csv(PROCESSED_DIR / "trading_calendar.csv", parse_dates=["date"])

    # Compute returns per asset
    long_df = long_df.sort_values(["sort_order", "date"]).reset_index(drop=True)
    long_df["simple_return"] = long_df.groupby("index_name")["close"].pct_change()
    long_df["log_return"] = np.log(long_df["close"] / long_df.groupby("index_name")["close"].shift(1))

    # Extract NIFTY 50 log return for Market Model
    nifty_ret = (
        long_df.loc[long_df["index_name"] == "NIFTY 50", ["date", "t", "log_return"]]
        .rename(columns={"log_return": "nifty_log_return"})
    )
    long_df = long_df.merge(nifty_ret[["date", "nifty_log_return"]], on="date", how="left")

    # Estimation parameters (NIFTY 50 constant-mean; sectors OLS Market Model)
    asset_params = []
    enriched_parts = []
    window_rows = []
    recovery_rows = []

    ref_date = cal_df.loc[cal_df["t"] == REF_T, "date"].iloc[0]
    event_date_actual = cal_df.loc[cal_df["t"] == 0, "date"].iloc[0]
    end_date = cal_df["date"].max()

    for idx_name, grp in long_df.groupby("index_name", sort=False):
        g = grp.sort_values("date").reset_index(drop=True).copy()
        disp = g["display_name"].iloc[0]
        atype = g["asset_type"].iloc[0]
        profile = g["sector_profile"].iloc[0]
        sorder = int(g["sort_order"].iloc[0])

        est = g[(g["t"] >= EST_MIN) & (g["t"] <= EST_MAX)].dropna(subset=["log_return"])
        n_est = len(est)

        if idx_name == "NIFTY 50":
            model_name = "Constant-Mean Return"
            mu_est = float(est["log_return"].mean())
            alpha = mu_est
            beta = 1.0
            df_resid = n_est - 1
            resid = est["log_return"] - mu_est
            sigma_resid = float(resid.std(ddof=1))
            r_squared = float("nan")
            g["expected_return"] = mu_est
        else:
            model_name = "Market Model (OLS vs NIFTY 50)"
            x = est["nifty_log_return"].to_numpy()
            y = est["log_return"].to_numpy()
            x_mean, y_mean = x.mean(), y.mean()
            sxx = float(np.sum((x - x_mean) ** 2))
            sxy = float(np.sum((x - x_mean) * (y - y_mean)))
            beta = sxy / sxx
            alpha = float(y_mean - beta * x_mean)
            y_hat = alpha + beta * x
            resid = y - y_hat
            df_resid = n_est - 2
            sigma_resid = float(np.sqrt(np.sum(resid ** 2) / df_resid))
            ss_tot = float(np.sum((y - y_mean) ** 2))
            r_squared = float(1.0 - np.sum(resid ** 2) / ss_tot)
            g["expected_return"] = alpha + beta * g["nifty_log_return"]

        est_ann_vol = float(est["log_return"].std(ddof=1) * np.sqrt(ANNUAL_FACTOR))
        g["abnormal_return"] = g["log_return"] - g["expected_return"]

        # Rolling realised volatility (annualised)
        g["vol_10d_ann"] = g["log_return"].rolling(10).std(ddof=1) * np.sqrt(ANNUAL_FACTOR)
        g["vol_20d_ann"] = g["log_return"].rolling(20).std(ddof=1) * np.sqrt(ANNUAL_FACTOR)

        # Cumulative return & drawdown series
        ref_close = float(g.loc[g["t"] == REF_T, "close"].iloc[0])
        peak_pre_df = g[g["t"] <= -1]
        peak_pre_idx = peak_pre_df["close"].idxmax()
        peak_pre_close = float(peak_pre_df.loc[peak_pre_idx, "close"])
        peak_pre_date = peak_pre_df.loc[peak_pre_idx, "date"]

        g["cum_return_from_ref"] = g["close"] / ref_close - 1.0
        g["drawdown_from_running_peak"] = g["close"] / g["close"].cummax() - 1.0
        g["drawdown_from_ref"] = g["close"] / ref_close - 1.0

        # CAR starting from t=-10 (cumulative across event & post-event)
        g["car_from_m10"] = np.where(
            g["t"] >= -10,
            g.loc[g["t"] >= -10, "abnormal_return"].cumsum().reindex(g.index),
            np.nan,
        )

        # Asset params
        asset_params.append({
            "index_name": idx_name,
            "display_name": disp,
            "asset_type": atype,
            "sector_profile": profile,
            "sort_order": sorder,
            "model": model_name,
            "n_est_days": n_est,
            "alpha_daily": alpha,
            "beta_vs_nifty": beta,
            "r_squared": r_squared,
            "sigma_resid_daily": sigma_resid,
            "est_mean_log_ret_daily": float(est["log_return"].mean()),
            "est_ann_vol": est_ann_vol,
            "ref_close_t_m11": ref_close,
            "pre_event_peak_close": peak_pre_close,
            "pre_event_peak_date": peak_pre_date.strftime("%Y-%m-%d"),
            "event_day_close": float(g.loc[g["t"] == 0, "close"].iloc[0]),
            "end_2022_close": float(g["close"].iloc[-1]),
        })

        # Window metrics
        for w_label, t1, t2, w_cat, w_order in WINDOWS:
            w = g[(g["t"] >= t1) & (g["t"] <= t2)]
            L = len(w)
            # Raw cumulative simple return from close at t1-1 to close at t2
            prev_close = float(g.loc[g["t"] == t1 - 1, "close"].iloc[0])
            end_close = float(w["close"].iloc[-1])
            raw_cum_ret = end_close / prev_close - 1.0
            raw_cum_log_ret = float(w["log_return"].sum())
            car = float(w["abnormal_return"].sum())
            se_car = sigma_resid * math.sqrt(L)
            t_stat = car / se_car if se_car > 0 else float("nan")
            p_val = t_pvalue_two_sided(t_stat, df_resid)
            ann_vol = float(w["log_return"].std(ddof=1) * np.sqrt(ANNUAL_FACTOR)) if L > 1 else float("nan")
            vol_ratio = ann_vol / est_ann_vol if (L > 1 and est_ann_vol > 0) else float("nan")
            pos_days = int((w["simple_return"] > 0).sum())

            window_rows.append({
                "index_name": idx_name,
                "display_name": disp,
                "asset_type": atype,
                "sector_profile": profile,
                "window_label": w_label,
                "window_category": w_cat,
                "window_order": w_order,
                "t_start": t1,
                "t_end": t2,
                "trading_days": L,
                "start_date": w["date"].min().strftime("%Y-%m-%d"),
                "end_date": w["date"].max().strftime("%Y-%m-%d"),
                "raw_cum_return": raw_cum_ret,
                "raw_cum_log_return": raw_cum_log_ret,
                "car": car,
                "se_car": se_car,
                "t_stat": t_stat,
                "p_value": p_val,
                "sig_flag": sig_label(p_val),
                "positive_days": pos_days,
                "pct_positive_days": pos_days / L if L > 0 else float("nan"),
                "ann_vol": ann_vol,
                "vol_ratio_vs_est": vol_ratio,
            })

        # Recovery analysis (two transparent reference levels)
        search_df = g[g["t"] >= -10].copy()
        for ref_type, ref_val, ref_dt in [
            ("Pre-Event Close (t=-11)", ref_close, ref_date),
            ("Pre-Event Peak (2021 to t=-1)", peak_pre_close, peak_pre_date),
        ]:
            trough_idx = search_df["close"].idxmin()
            trough_close = float(search_df.loc[trough_idx, "close"])
            trough_date = search_df.loc[trough_idx, "date"]
            trough_t = int(search_df.loc[trough_idx, "t"])
            max_dd = trough_close / ref_val - 1.0

            # Recovery strictly on/after t=0 and after trough date
            rec_candidates = g[(g["t"] >= 0) & (g["date"] >= trough_date) & (g["close"] >= ref_val)]
            if len(rec_candidates) > 0:
                first_rec = rec_candidates.iloc[0]
                rec_date = first_rec["date"]
                rec_t = int(first_rec["t"])
                td_from_event = rec_t
                cd_from_event = int((rec_date - event_date_actual).days)
                td_from_trough = int(rec_t - trough_t)
                status = "Recovered"
            else:
                rec_date = pd.NaT
                rec_t = None
                td_from_event = None
                cd_from_event = None
                td_from_trough = None
                status = "Not recovered by 31 Dec 2022 (right-censored)"

            recovery_rows.append({
                "index_name": idx_name,
                "display_name": disp,
                "asset_type": atype,
                "sector_profile": profile,
                "reference_type": ref_type,
                "reference_date": ref_dt.strftime("%Y-%m-%d"),
                "reference_level": ref_val,
                "trough_date": trough_date.strftime("%Y-%m-%d"),
                "trough_t": trough_t,
                "trough_close": trough_close,
                "max_drawdown_pct": max_dd,
                "end_2022_close": float(g["close"].iloc[-1]),
                "end_2022_vs_ref_pct": float(g["close"].iloc[-1] / ref_val - 1.0),
                "recovery_date": rec_date.strftime("%Y-%m-%d") if pd.notna(rec_date) else "",
                "trading_days_from_event": td_from_event,
                "calendar_days_from_event": cd_from_event,
                "trading_days_from_trough": td_from_trough,
                "recovery_status": status,
            })

        enriched_parts.append(g)

    fact_market = pd.concat(enriched_parts, ignore_index=True)
    dim_asset = pd.DataFrame(asset_params).sort_values("sort_order").reset_index(drop=True)
    fact_windows = pd.DataFrame(window_rows).sort_values(["window_order", "index_name"]).reset_index(drop=True)
    fact_recovery = pd.DataFrame(recovery_rows)

    # ------------------------------------------------------------------
    # Sensitivity check: Event date shifted to 21 Feb 2022 (t_sens_feb21)
    # ------------------------------------------------------------------
    n50 = fact_market[fact_market["index_name"] == "NIFTY 50"].copy()
    n50_est_std = float(n50.loc[(n50["t"] >= EST_MIN) & (n50["t"] <= EST_MAX), "log_return"].std(ddof=1))
    n50_est_mu = float(n50.loc[(n50["t"] >= EST_MIN) & (n50["t"] <= EST_MAX), "log_return"].mean())
    sens_rows = []
    for label, w1, w2 in [("[-1,+1]", -1, 1), ("[-3,+3]", -3, 3), ("[-5,+5]", -5, 5), ("[-10,+10]", -10, 10)]:
        sub = n50[(n50["t_sens_feb21"] >= w1) & (n50["t_sens_feb21"] <= w2)]
        car_s = float((sub["log_return"] - n50_est_mu).sum())
        se_s = n50_est_std * math.sqrt(len(sub))
        t_s = car_s / se_s
        p_s = t_pvalue_two_sided(t_s, 219)
        prev_c = float(n50.loc[n50["t_sens_feb21"] == w1 - 1, "close"].iloc[0])
        raw_s = float(sub["close"].iloc[-1] / prev_c - 1.0)
        sens_rows.append({
            "event_date": "2022-02-21",
            "window": label,
            "raw_cum_return": raw_s,
            "car": car_s,
            "t_stat": t_s,
            "p_value": p_s,
        })

    # ------------------------------------------------------------------
    # Macro & Volatility Table (India VIX, Brent Crude, USD/INR)
    # ------------------------------------------------------------------
    macro = wide_df[["date", "t", "window_label", "vix_open", "vix_high", "vix_low", "vix_close",
                     "brent_usd_raw", "brent_usd", "brent_is_ffilled",
                     "usdinr_raw", "usdinr", "usdinr_is_ffilled"]].copy()
    macro = macro.merge(
        n50[["date", "close", "simple_return", "log_return", "vol_10d_ann", "vol_20d_ann"]]
        .rename(columns={
            "close": "nifty50_close",
            "simple_return": "nifty50_simple_return",
            "log_return": "nifty50_log_return",
            "vol_10d_ann": "nifty50_vol_10d_ann",
            "vol_20d_ann": "nifty50_vol_20d_ann",
        }),
        on="date",
        how="left",
    )
    macro["brent_inr"] = macro["brent_usd"] * macro["usdinr"]
    macro["vix_pct_change"] = macro["vix_close"].pct_change()
    macro["brent_pct_change"] = macro["brent_usd"].pct_change()
    macro["usdinr_pct_change"] = macro["usdinr"].pct_change()

    est_m = macro[(macro["t"] >= EST_MIN) & (macro["t"] <= EST_MAX)]
    vix_est_mean = float(est_m["vix_close"].mean())
    vix_est_median = float(est_m["vix_close"].median())
    vix_est_p90 = float(est_m["vix_close"].quantile(0.90))
    vix_est_p95 = float(est_m["vix_close"].quantile(0.95))

    macro["vix_vs_est_mean_pct"] = macro["vix_close"] / vix_est_mean - 1.0
    macro["vix_above_p95_flag"] = (macro["vix_close"] > vix_est_p95).astype(int)

    post_m = macro[macro["t"] >= -10]
    vix_peak_idx = post_m["vix_close"].idxmax()
    vix_peak = float(post_m.loc[vix_peak_idx, "vix_close"])
    vix_peak_date = post_m.loc[vix_peak_idx, "date"]
    vix_peak_t = int(post_m.loc[vix_peak_idx, "t"])

    # VIX persistence after t=0
    from_t0 = macro[macro["t"] >= 0]
    days_above_p95_post = int((from_t0["vix_close"] > vix_est_p95).sum())
    days_above_p90_post = int((from_t0["vix_close"] > vix_est_p90).sum())
    after_peak = macro[macro["date"] > vix_peak_date]
    back_to_mean = after_peak[after_peak["vix_close"] <= vix_est_mean]
    back_to_p95 = after_peak[after_peak["vix_close"] <= vix_est_p95]
    vix_back_mean_date = back_to_mean["date"].iloc[0].strftime("%Y-%m-%d") if len(back_to_mean) else None
    vix_back_mean_tdays = int(back_to_mean["t"].iloc[0]) if len(back_to_mean) else None
    vix_back_p95_date = back_to_p95["date"].iloc[0].strftime("%Y-%m-%d") if len(back_to_p95) else None
    vix_back_p95_tdays = int(back_to_p95["t"].iloc[0]) if len(back_to_p95) else None

    # Longest consecutive streak > p95 starting from t=-10
    streak = 0
    max_streak = 0
    for flag in post_m["vix_above_p95_flag"]:
        if flag == 1:
            streak += 1
            max_streak = max(max_streak, streak)
        else:
            streak = 0

    # VIX vs NIFTY 50 correlation in post-event window
    post0 = macro[macro["t"] >= 0].dropna(subset=["nifty50_log_return", "vix_pct_change", "brent_pct_change", "usdinr_pct_change"])
    est_corr_df = macro[(macro["t"] >= EST_MIN) & (macro["t"] <= EST_MAX)].dropna(subset=["nifty50_log_return", "vix_pct_change", "brent_pct_change", "usdinr_pct_change"])
    corr_cols = ["nifty50_log_return", "vix_pct_change", "brent_pct_change", "usdinr_pct_change"]
    corr_est = est_corr_df[corr_cols].corr().round(4).to_dict()
    corr_post = post0[corr_cols].corr().round(4).to_dict()

    # Macro milestone comparison from t=-11
    ref_macro = macro.loc[macro["t"] == REF_T].iloc[0]
    macro_snapshots = []
    for label, target_t in [
        ("Pre-event ref (t=-11)", -11),
        ("Event Day (t=0)", 0),
        ("Event End (t=+10)", 10),
        ("Post +30 (t=+30)", 30),
        ("Post +60 (t=+60)", 60),
        ("Post +120 (t=+120)", 120),
        ("End 2022 (t=+210)", 210),
    ]:
        row = macro.loc[macro["t"] == target_t].iloc[0]
        macro_snapshots.append({
            "milestone": label,
            "date": row["date"].strftime("%Y-%m-%d"),
            "nifty50_close": round(float(row["nifty50_close"]), 2),
            "nifty50_pct_vs_ref": round(float(row["nifty50_close"] / ref_macro["nifty50_close"] - 1.0) * 100, 2),
            "vix_close": round(float(row["vix_close"]), 2),
            "vix_pct_vs_ref": round(float(row["vix_close"] / ref_macro["vix_close"] - 1.0) * 100, 2),
            "brent_usd": round(float(row["brent_usd"]), 2),
            "brent_pct_vs_ref": round(float(row["brent_usd"] / ref_macro["brent_usd"] - 1.0) * 100, 2),
            "usdinr": round(float(row["usdinr"]), 2),
            "usdinr_pct_vs_ref": round(float(row["usdinr"] / ref_macro["usdinr"] - 1.0) * 100, 2),
            "brent_inr": round(float(row["brent_inr"]), 2),
            "brent_inr_pct_vs_ref": round(float(row["brent_inr"] / ref_macro["brent_inr"] - 1.0) * 100, 2),
        })

    # Brent peak post-event
    brent_peak_idx = post_m["brent_usd"].idxmax()
    brent_peak = float(post_m.loc[brent_peak_idx, "brent_usd"])
    brent_peak_date = post_m.loc[brent_peak_idx, "date"].strftime("%Y-%m-%d")

    # Recovery vs VIX level check (on NIFTY 50 recovery date)
    n50_rec_ref = fact_recovery[(fact_recovery["index_name"] == "NIFTY 50") & (fact_recovery["reference_type"] == "Pre-Event Close (t=-11)")].iloc[0]
    rec_vix = None
    if n50_rec_ref["recovery_date"]:
        rec_vix = float(macro.loc[macro["date"] == pd.Timestamp(n50_rec_ref["recovery_date"]), "vix_close"].iloc[0])

    # ------------------------------------------------------------------
    # Save Star-Schema BI Exports (data/bi_exports/)
    # ------------------------------------------------------------------
    dim_date = cal_df.copy()
    dim_date["year"] = dim_date["date"].dt.year
    dim_date["quarter"] = "Q" + dim_date["date"].dt.quarter.astype(str)
    dim_date["month_num"] = dim_date["date"].dt.month
    dim_date["month_name"] = dim_date["date"].dt.strftime("%b %Y")
    dim_date["day_of_week"] = dim_date["date"].dt.strftime("%a")
    dim_date["is_event_day"] = (dim_date["t"] == 0).astype(int)
    dim_date["is_event_window"] = dim_date["t"].between(-10, 10).astype(int)
    dim_date["is_pre_event"] = (dim_date["t"] < 0).astype(int)
    dim_date["period_phase"] = np.where(
        dim_date["t"] < -10, "Pre-Event Baseline",
        np.where(dim_date["t"] <= 10, "Event Window [-10,+10]", "Post-Event Recovery")
    )
    confounder_map = {dt: lbl.replace("\n", " ") for dt, lbl, _ in CONFOUNDERS}
    dim_date["milestone_event"] = dim_date["date"].map(confounder_map).fillna("")

    dim_date.to_csv(BI_DIR / "dim_date.csv", index=False)
    dim_asset.to_csv(BI_DIR / "dim_asset.csv", index=False)
    fact_market[
        [
            "date", "t", "index_name", "display_name", "open", "high", "low", "close",
            "simple_return", "log_return", "expected_return", "abnormal_return",
            "cum_return_from_ref", "car_from_m10", "vol_10d_ann", "vol_20d_ann",
            "drawdown_from_running_peak", "drawdown_from_ref",
        ]
    ].to_csv(BI_DIR / "fact_market_daily.csv", index=False)
    macro.to_csv(BI_DIR / "fact_macro_daily.csv", index=False)
    fact_windows.to_csv(BI_DIR / "fact_event_windows.csv", index=False)
    fact_recovery.to_csv(BI_DIR / "fact_recovery_summary.csv", index=False)

    # Save master JSON summary for reporting
    summary = {
        "event_date": EVENT_DATE.strftime("%Y-%m-%d"),
        "ref_date_t_m11": ref_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "estimation_window": {"t_start": EST_MIN, "t_end": EST_MAX, "n_days": 220},
        "vix_summary": {
            "est_mean": round(vix_est_mean, 2),
            "est_median": round(vix_est_median, 2),
            "est_p90": round(vix_est_p90, 2),
            "est_p95": round(vix_est_p95, 2),
            "ref_close_t_m11": round(float(ref_macro["vix_close"]), 2),
            "event_day_close": round(float(macro.loc[macro["t"] == 0, "vix_close"].iloc[0]), 2),
            "event_day_pct_change": round(float(macro.loc[macro["t"] == 0, "vix_pct_change"].iloc[0]) * 100, 2),
            "peak_close": round(vix_peak, 2),
            "peak_date": vix_peak_date.strftime("%Y-%m-%d"),
            "peak_t": vix_peak_t,
            "peak_vs_est_mean_pct": round((vix_peak / vix_est_mean - 1.0) * 100, 2),
            "post_days_above_p95": days_above_p95_post,
            "post_days_above_p90": days_above_p90_post,
            "longest_streak_above_p95": max_streak,
            "first_return_to_p95_date": vix_back_p95_date,
            "first_return_to_p95_t": vix_back_p95_tdays,
            "first_return_to_mean_date": vix_back_mean_date,
            "first_return_to_mean_t": vix_back_mean_tdays,
            "vix_on_nifty50_recovery_date": round(rec_vix, 2) if rec_vix is not None else None,
            "end_2022_close": round(float(macro["vix_close"].iloc[-1]), 2),
        },
        "brent_peak_post_event": {"usd_bbl": round(brent_peak, 2), "date": brent_peak_date},
        "macro_snapshots": macro_snapshots,
        "correlations_estimation": corr_est,
        "correlations_post_event": corr_post,
        "sensitivity_feb21_nifty50": sens_rows,
        "asset_parameters": asset_params,
        "nifty50_windows": fact_windows[fact_windows["index_name"] == "NIFTY 50"].to_dict(orient="records"),
        "recovery_ref_t_m11": fact_recovery[fact_recovery["reference_type"] == "Pre-Event Close (t=-11)"].to_dict(orient="records"),
        "recovery_pre_peak": fact_recovery[fact_recovery["reference_type"] == "Pre-Event Peak (2021 to t=-1)"].to_dict(orient="records"),
    }
    with open(OUT_DIR / "event_study_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # ------------------------------------------------------------------
    # Generate 6 Publication-Grade Charts
    # ------------------------------------------------------------------
    make_charts(fact_market, macro, dim_asset, fact_windows, vix_est_mean, vix_est_p95, ref_date)

    # Print concise verified digest
    print("=== Event Study Complete ===")
    print(f"Ref date (t=-11): {ref_date:%Y-%m-%d} | Event date (t=0): {EVENT_DATE:%Y-%m-%d} | End: {end_date:%Y-%m-%d}")
    print("\n--- Asset Parameters (Estimation [-250, -31]) ---")
    print(dim_asset[["display_name", "sector_profile", "beta_vs_nifty", "r_squared", "est_ann_vol"]].to_string(index=False))
    print("\n--- NIFTY 50 Event Windows ---")
    n50_w = fact_windows[fact_windows["index_name"] == "NIFTY 50"]
    print(n50_w[["window_label", "raw_cum_return", "car", "t_stat", "p_value", "sig_flag", "ann_vol"]].to_string(index=False))
    print("\n--- Recovery vs Pre-Event Close (t=-11) ---")
    r1 = fact_recovery[fact_recovery["reference_type"] == "Pre-Event Close (t=-11)"]
    print(r1[["display_name", "trough_date", "max_drawdown_pct", "recovery_date", "trading_days_from_event", "recovery_status"]].to_string(index=False))
    print(f"\nIndia VIX: est_mean={vix_est_mean:.2f}, p95={vix_est_p95:.2f}, t0={summary['vix_summary']['event_day_close']:.2f}, peak={vix_peak:.2f} ({vix_peak_date:%Y-%m-%d}), end2022={summary['vix_summary']['end_2022_close']:.2f}")
    print(f"VIX back <= p95: {vix_back_p95_date} (t={vix_back_p95_tdays}) | back <= mean: {vix_back_mean_date} (t={vix_back_mean_tdays})")
    print(f"Saved BI exports to {BI_DIR}")
    print(f"Saved 6 charts to {CHART_DIR}")


def make_charts(
    fact_market: pd.DataFrame,
    macro: pd.DataFrame,
    dim_asset: pd.DataFrame,
    fact_windows: pd.DataFrame,
    vix_est_mean: float,
    vix_est_p95: float,
    ref_date: pd.Timestamp,
) -> None:
    # 1. NIFTY 50 + Macro Context Timeline (2021-2022)
    fig, axes = plt.subplots(3, 1, figsize=(12, 8.5), sharex=True, gridspec_kw={"height_ratios": [1.8, 1.0, 1.0]})
    ref_row = macro.loc[macro["t"] == REF_T].iloc[0]

    axes[0].plot(macro["date"], macro["nifty50_close"], color="#111827", lw=1.7, label="NIFTY 50 Close")
    axes[0].axhline(ref_row["nifty50_close"], color="#6b7280", ls="--", lw=1.0, label=f"Pre-event ref ({ref_date:%d %b %Y}): {ref_row['nifty50_close']:,.0f}")
    axes[0].axvspan(macro.loc[macro["t"] == -10, "date"].iloc[0], macro.loc[macro["t"] == 10, "date"].iloc[0], color="#fee2e2", alpha=0.65, label="Event Window [-10, +10]")
    axes[0].set_title("NIFTY 50 vs. Key 2022 Macro Drivers (Brent Crude & USD/INR)")
    axes[0].set_ylabel("NIFTY 50 Index")
    axes[0].legend(loc="upper left", frameon=True, fontsize=8.5)

    axes[1].plot(macro["date"], macro["brent_usd"], color="#ea580c", lw=1.4, label="Brent Crude Spot (USD/bbl)")
    axes[1].axhline(ref_row["brent_usd"], color="#fdba74", ls="--", lw=1.0)
    axes[1].set_ylabel("USD / bbl")
    axes[1].legend(loc="upper left", frameon=True, fontsize=8.5)

    axes[2].plot(macro["date"], macro["usdinr"], color="#2563eb", lw=1.4, label="USD / INR Exchange Rate")
    axes[2].axhline(ref_row["usdinr"], color="#93c5fd", ls="--", lw=1.0)
    axes[2].set_ylabel("INR per USD")
    axes[2].legend(loc="upper left", frameon=True, fontsize=8.5)
    axes[2].xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))

    y_lo, y_hi = axes[0].get_ylim()
    label_offsets = [0.06, 0.24, 0.06, 0.24]
    label_align = ["right", "left", "right", "left"]
    for (dt, lbl, col), y_frac, ha in zip(CONFOUNDERS, label_offsets, label_align):
        for ax in axes:
            ax.axvline(dt, color=col, ls=":", lw=1.1, alpha=0.9)
        x_shift = pd.Timedelta(days=-4 if ha == "right" else 4)
        axes[0].text(
            dt + x_shift,
            y_lo + y_frac * (y_hi - y_lo),
            lbl,
            color=col,
            fontsize=7.6,
            fontweight="bold",
            va="bottom",
            ha=ha,
            bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "edgecolor": col, "alpha": 0.88, "lw": 0.7},
        )

    fig.tight_layout()
    fig.savefig(CHART_DIR / "01_nifty50_macro_timeline.png")
    plt.close(fig)

    # 2. Event-Window CAR Trajectories [-10, +10]
    ev = fact_market[(fact_market["t"] >= -10) & (fact_market["t"] <= 10)].copy()
    fig, ax = plt.subplots(figsize=(11, 5.8))
    for name in dim_asset["display_name"]:
        sub = ev[ev["display_name"] == name].sort_values("t")
        lw = 2.8 if name == "NIFTY 50" else 1.5
        ls = "-" if name in ("NIFTY 50", "NIFTY Metal", "NIFTY Oil & Gas", "NIFTY FMCG", "NIFTY Bank") else "--"
        ax.plot(sub["t"], sub["car_from_m10"] * 100, label=name, color=PALETTE[name], lw=lw, ls=ls, alpha=0.95)
    ax.axvline(0, color="#b91c1c", ls=":", lw=1.4, label="t=0 (24 Feb 2022)")
    ax.axhline(0, color="#6b7280", lw=0.9)
    ax.set_title("Cumulative Abnormal Returns (CAR) Across Event Window [-10, +10]")
    ax.set_xlabel("Trading Days Relative to Invasion (t = 0 on 24 Feb 2022)")
    ax.set_ylabel("Cumulative Abnormal Return (%)")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax.set_xticks(range(-10, 11, 2))
    ax.legend(ncol=3, fontsize=8.5, loc="lower left", frameon=True)
    fig.text(0.01, -0.02, "Note: NIFTY 50 uses Constant-Mean model; sectors use Market-Model OLS vs NIFTY 50 estimated over [-250, -31].", fontsize=8, color="#4b5563")
    fig.savefig(CHART_DIR / "02_event_window_car.png")
    plt.close(fig)

    # 3. India VIX vs 20D Annualised Realised Volatility
    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.plot(macro["date"], macro["vix_close"], color="#dc2626", lw=1.5, label="India VIX (Implied Volatility, %)")
    ax.plot(macro["date"], macro["nifty50_vol_20d_ann"] * 100, color="#1d4ed8", lw=1.35, alpha=0.9, label="NIFTY 50 20D Realised Vol (Annualised, %)")
    ax.axhline(vix_est_mean, color="#9ca3af", ls="--", lw=1.0, label=f"VIX Est. Mean ({vix_est_mean:.1f})")
    ax.axhline(vix_est_p95, color="#f59e0b", ls="--", lw=1.0, label=f"VIX Est. 95th Pct ({vix_est_p95:.1f})")
    ax.axvspan(macro.loc[macro["t"] == -10, "date"].iloc[0], macro.loc[macro["t"] == 10, "date"].iloc[0], color="#fee2e2", alpha=0.55)
    ax.axvline(EVENT_DATE, color="#991b1b", ls=":", lw=1.3)
    ax.set_title("Market Uncertainty: India VIX vs. NIFTY 50 20-Day Realised Volatility")
    ax.set_ylabel("Annualised Volatility (%)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.legend(loc="upper left", ncol=2, fontsize=8.5, frameon=True)
    fig.savefig(CHART_DIR / "03_volatility_vix_vs_realised.png")
    plt.close(fig)

    # 4. Sector Raw Cumulative Return vs Market-Model CAR Heatmap
    selected_wins = ["[0, 0]", "[-1, +1]", "[-5, +5]", "[-10, +10]", "[0, +30]", "[0, +60]", "[0, +120]", "[0, End 2022]"]
    hw = fact_windows[fact_windows["window_label"].isin(selected_wins)].copy()
    order_assets = dim_asset["display_name"].tolist()

    piv_raw = hw.pivot(index="display_name", columns="window_label", values="raw_cum_return").reindex(index=order_assets, columns=selected_wins) * 100
    piv_car = hw.pivot(index="display_name", columns="window_label", values="car").reindex(index=order_assets, columns=selected_wins) * 100

    fig, axes = plt.subplots(1, 2, figsize=(15, 5.4), sharey=True)
    sns.heatmap(piv_raw, annot=True, fmt=".1f", cmap="RdYlGn", center=0, linewidths=0.5, ax=axes[0], cbar_kws={"label": "Raw Return (%)"})
    axes[0].set_title("Raw Cumulative Return (%)")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("")

    sns.heatmap(piv_car, annot=True, fmt=".1f", cmap="RdYlGn", center=0, linewidths=0.5, ax=axes[1], cbar_kws={"label": "CAR (%)"})
    axes[1].set_title("Abnormal Return — CAR (%)")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("")

    fig.suptitle("Raw Performance vs. Risk-Adjusted Abnormal Returns Across Horizons", fontsize=14, fontweight="bold", y=1.03)
    fig.savefig(CHART_DIR / "04_sector_raw_vs_car_heatmap.png")
    plt.close(fig)

    # 5. Underwater Drawdown from Pre-Event Reference (t = -11)
    post_dd = fact_market[fact_market["t"] >= -10].copy()
    fig, ax = plt.subplots(figsize=(12, 5.8))
    for name in order_assets:
        sub = post_dd[post_dd["display_name"] == name].sort_values("date")
        lw = 2.8 if name == "NIFTY 50" else 1.4
        ax.plot(sub["date"], sub["cum_return_from_ref"] * 100, label=name, color=PALETTE[name], lw=lw, alpha=0.92)
    ax.axhline(0, color="#111827", ls="--", lw=1.1, label="Pre-event reference (t=-11)")
    ax.axvline(EVENT_DATE, color="#b91c1c", ls=":", lw=1.3)
    ax.set_title("Cumulative Performance & Recovery Relative to Pre-Event Close (09 Feb 2022)")
    ax.set_ylabel("Change vs. Pre-Event Reference (%)")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.legend(ncol=5, fontsize=8.4, loc="upper center", bbox_to_anchor=(0.5, -0.11), frameon=True)
    fig.savefig(CHART_DIR / "05_drawdown_and_recovery.png")
    plt.close(fig)

    # 6. Pre-Event Beta vs Immediate Shock [-10,+10] & Year-End Outcome
    sec_w = fact_windows[(fact_windows["asset_type"] == "Sector") & (fact_windows["window_label"].isin(["[-10, +10]", "[0, End 2022]"]))].copy()
    sec_meta = dim_asset[dim_asset["asset_type"] == "Sector"][["display_name", "beta_vs_nifty", "sector_profile"]]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.0), sharex=True)
    for ax, wlbl, title in [
        (axes[0], "[-10, +10]", "Pre-Event Beta vs. Immediate Shock [-10, +10]"),
        (axes[1], "[0, End 2022]", "Pre-Event Beta vs. Full Post-Event Return [0, End 2022]"),
    ]:
        m = sec_meta.merge(sec_w[sec_w["window_label"] == wlbl][["display_name", "raw_cum_return"]], on="display_name")
        for _, r in m.iterrows():
            ax.scatter(r["beta_vs_nifty"], r["raw_cum_return"] * 100, s=110, color=PALETTE[r["display_name"]], edgecolor="white", linewidth=0.8, zorder=3)
            ax.text(r["beta_vs_nifty"] + 0.015, r["raw_cum_return"] * 100, r["display_name"].replace("NIFTY ", ""), fontsize=8.8, va="center")
        ax.axhline(0, color="#6b7280", ls="--", lw=0.9)
        ax.set_xlim(0.38, 1.48)
        ax.set_title(title, fontsize=11.5)
        ax.set_xlabel("Beta vs. NIFTY 50 (Est. Window [-250, -31])")
        ax.set_ylabel("Raw Cumulative Return (%)")
        ax.yaxis.set_major_formatter(mtick.PercentFormatter())
    fig.suptitle("Did Higher-Beta Sectors Suffer Bigger Shocks?", fontsize=13.5, fontweight="bold", y=1.02)
    fig.savefig(CHART_DIR / "06_sector_beta_vs_shock.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
