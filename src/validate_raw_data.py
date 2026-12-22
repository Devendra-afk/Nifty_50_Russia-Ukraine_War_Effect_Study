"""Validate raw CSV files placed in data/raw/ for the Russia-Ukraine NIFTY 50 Event Study."""

from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

EXPECTED_FILES = {
    "nifty50": ["nifty50", "nifty 50", "nifty_50"],
    "india_vix": ["vix", "india_vix", "india vix"],
    "nifty_bank": ["bank"],
    "nifty_it": ["nifty it", "nifty_it", "niftyit", "cnxit"],
    "nifty_energy": ["energy"],
    "nifty_auto": ["auto"],
    "nifty_fmcg": ["fmcg"],
    "nifty_pharma": ["pharma"],
    "brent_crude": ["brent", "dcoilbrenteu"],
    "usdinr": ["usdinr", "dexinus", "usd_inr", "usd-inr"],
}


def inspect_csv(path: Path) -> None:
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    date_col = next((c for c in df.columns if "date" in c.lower()), None)

    date_info = "No Date column found"
    dup_dates = None
    if date_col:
        parsed = pd.to_datetime(df[date_col], errors="coerce", format="mixed", dayfirst=False)
        min_d, max_d = parsed.min(), parsed.max()
        bad_d = int(parsed.isna().sum())
        dup_dates = int(parsed.duplicated().sum())
        date_info = f"{min_d:%Y-%m-%d} to {max_d:%Y-%m-%d} (unparsed={bad_d}, dup_dates={dup_dates})"

    null_total = int(df.isna().sum().sum())
    print(f"\n--- {path.name} ---")
    print(f"Rows: {len(df):,} | Cols: {list(df.columns)}")
    print(f"Dates: {date_info} | Total nulls: {null_total}")


def main() -> None:
    if not RAW_DIR.exists():
        print(f"Directory not found: {RAW_DIR}")
        return

    csv_files = sorted(RAW_DIR.glob("*.csv"))
    if not csv_files:
        print(f"No CSV files found in {RAW_DIR}")
        return

    print(f"Found {len(csv_files)} CSV file(s) in {RAW_DIR}:")
    matched = set()
    for f in csv_files:
        name_l = f.stem.lower()
        for key, patterns in EXPECTED_FILES.items():
            if any(p in name_l for p in patterns):
                matched.add(key)
        inspect_csv(f)

    missing = [k for k in EXPECTED_FILES if k not in matched]
    print("\n=== Checklist Summary ===")
    print(f"Matched ({len(matched)}/{len(EXPECTED_FILES)}): {sorted(matched)}")
    if missing:
        print(f"Missing ({len(missing)}): {missing}")
    else:
        print("All expected datasets are present!")


if __name__ == "__main__":
    main()
