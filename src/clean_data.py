"""Clean, align, and validate all 20 raw CSV files for the Russia-Ukraine NIFTY 50 Event Study."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

EVENT_DATE = pd.Timestamp("2022-02-24")
SENSITIVITY_EVENT_DATE = pd.Timestamp("2022-02-21")

ASSET_META = [
    ("NIFTY 50", "NIFTY 50", "Benchmark", "Broad Market", 0),
    ("NIFTY BANK", "NIFTY Bank", "Sector", "Cyclical / Financials", 1),
    ("NIFTY IT", "NIFTY IT", "Sector", "Export / Rate-Sensitive", 2),
    ("NIFTY OIL & GAS", "NIFTY Oil & Gas", "Sector", "Commodity / Energy", 3),
    ("NIFTY METAL", "NIFTY Metal", "Sector", "Commodity / Cyclical", 4),
    ("NIFTY AUTO", "NIFTY Auto", "Sector", "Cyclical / Input-Cost", 5),
    ("NIFTY FMCG", "NIFTY FMCG", "Sector", "Defensive / Domestic", 6),
    ("NIFTY PHARMA", "NIFTY Pharma", "Sector", "Defensive / Export", 7),
]


def load_nifty_index(index_name: str) -> tuple[pd.DataFrame, dict]:
    files = sorted(RAW_DIR.glob(f"{index_name}_Historical_*.csv"))
    if not files:
        raise FileNotFoundError(f"No historical CSV files found for {index_name}")

    dfs = []
    for f in files:
        df = pd.read_csv(f)
        df.columns = [c.strip() for c in df.columns]
        df["Date"] = pd.to_datetime(df["Date"].astype(str).str.strip(), format="%d %b %Y")
        for col in ["Open", "High", "Low", "Close"]:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.strip().replace({"-": np.nan, "": np.nan, "nan": np.nan}),
                errors="coerce",
            )
        dfs.append(df[["Date", "Open", "High", "Low", "Close"]])

    full = pd.concat(dfs, ignore_index=True)
    dup_count = int(full["Date"].duplicated().sum())
    full = (
        full.drop_duplicates(subset=["Date"], keep="last")
        .sort_values("Date")
        .reset_index(drop=True)
    )
    full["index_name"] = index_name
    stats = {
        "files": [f.name for f in files],
        "rows": int(len(full)),
        "min_date": full["Date"].min().strftime("%Y-%m-%d"),
        "max_date": full["Date"].max().strftime("%Y-%m-%d"),
        "duplicates_removed": dup_count,
        "nulls": {c: int(full[c].isna().sum()) for c in ["Open", "High", "Low", "Close"]},
    }
    return full, stats


def load_india_vix() -> tuple[pd.DataFrame, dict]:
    files = sorted(RAW_DIR.glob("hist_india_vix_*.csv"))
    if not files:
        raise FileNotFoundError("No India VIX CSV files found")

    dfs = []
    for f in files:
        df = pd.read_csv(f)
        df.columns = [c.strip() for c in df.columns]
        df["Date"] = pd.to_datetime(df["Date"].astype(str).str.strip(), format="%d-%b-%Y")
        rename_map = {
            "Open": "vix_open",
            "High": "vix_high",
            "Low": "vix_low",
            "Close": "vix_close",
        }
        df = df.rename(columns=rename_map)
        for col in rename_map.values():
            df[col] = pd.to_numeric(
                df[col].astype(str).str.strip().replace({"-": np.nan, "": np.nan, "nan": np.nan}),
                errors="coerce",
            )
        dfs.append(df[["Date", "vix_open", "vix_high", "vix_low", "vix_close"]])

    full = pd.concat(dfs, ignore_index=True)
    dup_count = int(full["Date"].duplicated().sum())
    full = (
        full.drop_duplicates(subset=["Date"], keep="last")
        .sort_values("Date")
        .reset_index(drop=True)
    )
    stats = {
        "files": [f.name for f in files],
        "rows": int(len(full)),
        "min_date": full["Date"].min().strftime("%Y-%m-%d"),
        "max_date": full["Date"].max().strftime("%Y-%m-%d"),
        "duplicates_removed": dup_count,
        "nulls": {c: int(full[c].isna().sum()) for c in ["vix_open", "vix_high", "vix_low", "vix_close"]},
    }
    return full, stats


def load_fred_series(filename: str, value_col: str, out_col: str) -> tuple[pd.DataFrame, dict]:
    path = RAW_DIR / filename
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    df["Date"] = pd.to_datetime(df["observation_date"].astype(str).str.strip(), format="%Y-%m-%d")
    df[out_col] = pd.to_numeric(
        df[value_col].astype(str).str.strip().replace({".": np.nan, "": np.nan, "nan": np.nan}),
        errors="coerce",
    )
    dup_count = int(df["Date"].duplicated().sum())
    df = (
        df[["Date", out_col]]
        .drop_duplicates(subset=["Date"], keep="last")
        .sort_values("Date")
        .reset_index(drop=True)
    )
    stats = {
        "file": filename,
        "rows_raw": int(len(df)),
        "min_date": df["Date"].min().strftime("%Y-%m-%d"),
        "max_date": df["Date"].max().strftime("%Y-%m-%d"),
        "duplicates_removed": dup_count,
        "nulls_raw": int(df[out_col].isna().sum()),
    }
    return df, stats


def assign_window_label(t: int) -> str:
    if t < -250:
        return "Pre-Estimation"
    if -250 <= t <= -31:
        return "Estimation [-250,-31]"
    if -30 <= t <= -11:
        return "Pre-Event Buffer [-30,-11]"
    if -10 <= t <= 10:
        return "Event Window [-10,+10]"
    if 11 <= t <= 30:
        return "Post Short [11,30]"
    if 31 <= t <= 60:
        return "Post Medium [31,60]"
    if 61 <= t <= 120:
        return "Post Extended [61,120]"
    return "Post Late [121+]"


def main() -> None:
    report: dict = {"event_date": EVENT_DATE.strftime("%Y-%m-%d"), "assets": {}, "macro": {}}

    # Load NIFTY 50 first as official NSE trading calendar
    nifty_frames = []
    base_dates = None
    for idx_name, *_ in ASSET_META:
        df, stats = load_nifty_index(idx_name)
        dates = set(df["Date"])
        if base_dates is None:
            base_dates = dates
            stats["missing_vs_nifty50"] = 0
            stats["extra_vs_nifty50"] = 0
        else:
            stats["missing_vs_nifty50"] = len(base_dates - dates)
            stats["extra_vs_nifty50"] = len(dates - base_dates)
            assert stats["missing_vs_nifty50"] == 0 and stats["extra_vs_nifty50"] == 0, (
                f"Calendar mismatch for {idx_name}"
            )
        report["assets"][idx_name] = stats
        nifty_frames.append(df)

    # Build official trading calendar indexed by t relative to EVENT_DATE
    cal = (
        nifty_frames[0][["Date"]]
        .drop_duplicates()
        .sort_values("Date")
        .reset_index(drop=True)
    )
    event_matches = cal.index[cal["Date"] == EVENT_DATE].tolist()
    assert len(event_matches) == 1, f"Event date {EVENT_DATE} not found in NSE trading calendar!"
    event_idx = event_matches[0]
    cal["t"] = np.arange(len(cal)) - event_idx

    sens_idx = cal.index[cal["Date"] == SENSITIVITY_EVENT_DATE].tolist()[0]
    cal["t_sens_feb21"] = np.arange(len(cal)) - sens_idx
    cal["window_label"] = cal["t"].apply(assign_window_label)

    # Window boundary summary
    report["calendar"] = {
        "total_trading_days": int(len(cal)),
        "min_date": cal["Date"].min().strftime("%Y-%m-%d"),
        "max_date": cal["Date"].max().strftime("%Y-%m-%d"),
        "min_t": int(cal["t"].min()),
        "max_t": int(cal["t"].max()),
        "window_counts": cal["window_label"].value_counts().to_dict(),
    }

    # Verify VIX aligns identically to NSE calendar
    vix, vix_stats = load_india_vix()
    vix_dates = set(vix["Date"])
    vix_stats["missing_vs_nifty50"] = len(base_dates - vix_dates)
    vix_stats["extra_vs_nifty50"] = len(vix_dates - base_dates)
    assert vix_stats["missing_vs_nifty50"] == 0 and vix_stats["extra_vs_nifty50"] == 0, (
        "Calendar mismatch for India VIX"
    )
    report["macro"]["INDIA_VIX"] = vix_stats

    # Load FRED macro series and align onto NSE calendar (raw + ffill + flag)
    brent, brent_stats = load_fred_series("DCOILBRENTEU.csv", "DCOILBRENTEU", "brent_usd_raw")
    usdinr, usdinr_stats = load_fred_series("DEXINUS.csv", "DEXINUS", "usdinr_raw")

    # Merge onto union calendar first so holiday fills use most recent global obs <= NSE date
    full_macro_cal = pd.DataFrame(
        {"Date": pd.date_range(min(cal["Date"].min(), brent["Date"].min()), cal["Date"].max(), freq="D")}
    )
    macro_union = full_macro_cal.merge(brent, on="Date", how="left").merge(usdinr, on="Date", how="left")
    macro_union["brent_usd"] = macro_union["brent_usd_raw"].ffill().bfill()
    macro_union["usdinr"] = macro_union["usdinr_raw"].ffill().bfill()
    macro_union["brent_is_ffilled"] = macro_union["brent_usd_raw"].isna()
    macro_union["usdinr_is_ffilled"] = macro_union["usdinr_raw"].isna()

    macro_nse = cal[["Date", "t", "window_label"]].merge(macro_union, on="Date", how="left").merge(vix, on="Date", how="left")
    brent_stats["nse_aligned_ffilled_days"] = int(macro_nse["brent_is_ffilled"].sum())
    usdinr_stats["nse_aligned_ffilled_days"] = int(macro_nse["usdinr_is_ffilled"].sum())
    report["macro"]["BRENT_CRUDE"] = brent_stats
    report["macro"]["USD_INR"] = usdinr_stats

    # Long panel of all 8 equity indices
    meta_df = pd.DataFrame(
        ASSET_META,
        columns=["index_name", "display_name", "asset_type", "sector_profile", "sort_order"],
    )
    long_df = pd.concat(nifty_frames, ignore_index=True)
    long_df = long_df.merge(cal, on="Date", how="left").merge(meta_df, on="index_name", how="left")
    long_df = long_df.rename(
        columns={"Date": "date", "Open": "open", "High": "high", "Low": "low", "Close": "close"}
    )
    long_df = long_df[
        [
            "date", "t", "t_sens_feb21", "window_label", "index_name",
            "display_name", "asset_type", "sector_profile", "sort_order",
            "open", "high", "low", "close",
        ]
    ].sort_values(["sort_order", "date"]).reset_index(drop=True)

    # Wide close matrix + macro
    wide_close = (
        long_df.pivot(index="date", columns="index_name", values="close")
        .reset_index()
        .rename_axis(None, axis=1)
    )
    macro_nse = macro_nse.rename(columns={"Date": "date"})
    wide_df = macro_nse.merge(wide_close, on="date", how="left").sort_values("date").reset_index(drop=True)

    # Save cleaned processed tables
    long_df.to_csv(PROCESSED_DIR / "market_panel_long.csv", index=False)
    wide_df.to_csv(PROCESSED_DIR / "market_wide.csv", index=False)
    cal.rename(columns={"Date": "date"}).to_csv(PROCESSED_DIR / "trading_calendar.csv", index=False)
    with open(PROCESSED_DIR / "data_quality_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("=== Cleaning Complete ===")
    print(f"Trading days: {len(cal)} ({cal['Date'].min():%Y-%m-%d} to {cal['Date'].max():%Y-%m-%d})")
    print(f"Relative t range: [{cal['t'].min()}, +{cal['t'].max()}] (t=0 is {EVENT_DATE:%Y-%m-%d})")
    print(f"Window counts: {report['calendar']['window_counts']}")
    print(f"Equity long rows: {len(long_df):,} | Wide rows: {len(wide_df):,}")
    print(f"Brent ffilled NSE days: {brent_stats['nse_aligned_ffilled_days']} | USD/INR ffilled NSE days: {usdinr_stats['nse_aligned_ffilled_days']}")
    print(f"Saved outputs to {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
