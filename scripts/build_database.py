"""Build the project database (crop_project.db) from the CSV files in data/.

Run from the project folder:
    python scripts/build_database.py

Every table is rebuilt from scratch, so running it again is always safe.
Price cleaning rules are written out in clean_prices() so they can be
explained and repeated.
"""
import os
import sqlite3
import threading
from contextlib import closing
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB_PATH = ROOT / "crop_project.db"
BUILD_LOCK = threading.Lock()

# Warning only: the day's max is more than this many times its min.
MAX_RANGE_RATIO = 1.5
# Unusable: min or max is below LOW_SHARE or above HIGH_SHARE times the median
# of the same market, crop and field in nearby months (3 months either side,
# widened to 6 when fewer than 2 nearby observations exist).
LOW_SHARE = 0.5
HIGH_SHARE = 1.5


def year_start(season):
    """'2023-24' -> 2023"""
    return int(str(season)[:4])


def load_crop_stats():
    df = pd.read_csv(DATA / "tts_crops.csv")
    df = df.rename(columns={
        "year": "season",
        "area_thousand_ha": "area_thousand_ha",
        "production_thousand": "production_thousand",
    })
    df["season_start"] = df["season"].map(year_start)
    df["yield_per_ha"] = (df["production_thousand"] / df["area_thousand_ha"]).round(3)
    df["note"] = df["note"].fillna("")
    cols = ["district", "crop", "season", "season_start", "area_thousand_ha",
            "production_thousand", "production_unit", "yield_per_ha",
            "source", "pdf_page", "note"]
    return df[cols].sort_values(["crop", "season_start"])


def read_market_prices(path, market, crops):
    """Turn a wide price file (one row per date) into one row per date and crop."""
    raw = pd.read_csv(path, dtype=str)
    rows = []
    for _, r in raw.iterrows():
        for crop, prefix in crops.items():
            lo, hi = r.get(f"{prefix}_min"), r.get(f"{prefix}_max")
            if pd.isna(lo) or pd.isna(hi) or lo == "" or hi == "":
                continue
            rows.append({"market": market, "date": r["date"], "crop": crop,
                         "min_rs_100kg": float(lo), "max_rs_100kg": float(hi)})
    return pd.DataFrame(rows)


def clean_prices(df):
    """Add mid price, 'usable' (1/0) and flags explaining every decision."""
    df = df.sort_values(["market", "crop", "date"]).reset_index(drop=True)
    df["mid_rs_100kg"] = (df["min_rs_100kg"] + df["max_rs_100kg"]) / 2
    df["month"] = df["date"].str[:7]
    flags = [[] for _ in range(len(df))]
    usable = [1] * len(df)

    for (market, crop), g in df.groupby(["market", "crop"]):
        idx = list(g.index)
        months = pd.PeriodIndex(g["month"], freq="M")
        for pos, i in enumerate(idx):
            lo, hi = df.at[i, "min_rs_100kg"], df.at[i, "max_rs_100kg"]
            if hi > MAX_RANGE_RATIO * lo:
                flags[i].append("wide range: max more than 1.5x min")
            for window in (3, 6):
                near = [j for k, j in enumerate(idx)
                        if j != i and abs((months[k] - months[pos]).n) <= window]
                if len(near) >= 2:
                    break
            if len(near) >= 2:
                for field in ("min_rs_100kg", "max_rs_100kg"):
                    typical = df.loc[near, field].median()
                    value = df.at[i, field]
                    if value < LOW_SHARE * typical:
                        flags[i].append(f"{field[:3]} under half of nearby months (possible unit error)")
                        usable[i] = 0
                    elif value > HIGH_SHARE * typical:
                        flags[i].append(f"{field[:3]} over 1.5x nearby months (possible typing error)")
                        usable[i] = 0
            if pos > 0:
                p = idx[pos - 1]
                if (df.at[p, "min_rs_100kg"], df.at[p, "max_rs_100kg"]) == (lo, hi):
                    flags[i].append("same as previous observation (may be stale)")

    # Wheat and maize with exactly the same range on the same day is suspicious.
    key = df.set_index(["market", "date", "crop"])[["min_rs_100kg", "max_rs_100kg"]]
    for i, r in df.iterrows():
        other = "Maize" if r["crop"] == "Wheat" else "Wheat" if r["crop"] == "Maize" else None
        if other and (r["market"], r["date"], other) in key.index:
            o = key.loc[(r["market"], r["date"], other)]
            if (o["min_rs_100kg"], o["max_rs_100kg"]) == (r["min_rs_100kg"], r["max_rs_100kg"]):
                flags[i].append("identical to wheat/maize price that day")

    df["usable"] = usable
    df["flags"] = ["; ".join(f) for f in flags]
    return df[["market", "date", "month", "crop", "min_rs_100kg", "max_rs_100kg",
               "mid_rs_100kg", "usable", "flags"]]


def load_prices():
    tts = read_market_prices(DATA / "tts_prices_raw.csv", "Toba Tek Singh",
                             {"Wheat": "wheat", "Maize": "maize"})
    fsd = read_market_prices(DATA / "faisalabad_prices_raw.csv", "Faisalabad",
                             {"Wheat": "wheat", "Maize": "maize",
                              "Paddy (Basmati)": "paddy_bas"})
    return clean_prices(pd.concat([tts, fsd], ignore_index=True))


def load_official_prices():
    df = pd.read_csv(DATA / "official_prices.csv")
    df["season_start"] = df["season"].map(year_start)
    df["rs_100kg"] = df["rs_40kg"] * 2.5
    df["note"] = df["note"].fillna("")
    return df[["crop", "season", "season_start", "price_type", "rs_40kg",
               "rs_100kg", "source", "note"]]


def load_economy():
    df = pd.read_csv(DATA / "pakistan_economy.csv")
    names = {"FP.CPI.TOTL": "cpi_2010_100", "FP.CPI.TOTL.ZG": "inflation_pct",
             "PA.NUS.FCRF": "pkr_per_usd", "AG.CON.FERT.ZS": "fertilizer_kg_per_ha_arable"}
    df = df.pivot_table(index="year", columns="indicator", values="value").rename(columns=names)
    return df.reset_index().sort_values("year")


def load_weather():
    df = pd.read_csv(DATA / "tts_weather_daily.csv")
    return df


def build(force=False):
    """Build the database if it is missing, or always when force=True.

    Several dashboard visitors can ask for it at the same moment. The lock lets one
    of them build it while the others wait.
    """
    with BUILD_LOCK:
        if force or not DB_PATH.exists():
            write_database()


def write_database():
    tables = {
        "crop_stats": load_crop_stats(),
        "market_prices": load_prices(),
        "official_prices": load_official_prices(),
        "cost_items": pd.read_csv(DATA / "crop_costs.csv"),
        "cost_summary": pd.read_csv(DATA / "cost_summary.csv"),
        "crop_comparison_punjab_2022_23": pd.read_csv(DATA / "punjab_crop_comparison_2022_23.csv"),
        "fertilizer_prices": pd.read_csv(DATA / "punjab_fertilizer_prices.csv"),
        "fertilizer_sales_tts": pd.read_csv(DATA / "tts_fertilizer_sales.csv"),
        "economy": load_economy(),
        "weather_daily": load_weather(),
    }
    # Write to a temporary file first, so nobody can read a half-built database.
    tmp = DB_PATH.with_name(f"{DB_PATH.name}.{os.getpid()}.tmp")
    tmp.unlink(missing_ok=True)
    with closing(sqlite3.connect(tmp)) as con:
        for name, df in tables.items():
            df.to_sql(name, con, index=False)
        con.executescript("""
        CREATE VIEW weather_season AS
        -- Rabi season = Nov-Apr (wheat), Kharif season = May-Oct.
        SELECT CASE WHEN CAST(substr(date,6,2) AS INT) >= 11
                    THEN CAST(substr(date,1,4) AS INT)
                    WHEN CAST(substr(date,6,2) AS INT) <= 4
                    THEN CAST(substr(date,1,4) AS INT) - 1
                    ELSE CAST(substr(date,1,4) AS INT) END AS season_start,
               CASE WHEN CAST(substr(date,6,2) AS INT) BETWEEN 5 AND 10
                    THEN 'Kharif' ELSE 'Rabi' END AS season_type,
               COUNT(*) AS days,
               ROUND(SUM(rain_mm),1) AS rain_mm,
               SUM(tmax_c >= 40) AS days_40c_plus,
               ROUND(AVG(tmax_c),1) AS avg_tmax_c,
               ROUND(SUM(et0_mm),1) AS et0_mm
        FROM weather_daily GROUP BY 1, 2;

        CREATE VIEW prices_monthly_usable AS
        SELECT market, crop, month, mid_rs_100kg, flags
        FROM market_prices WHERE usable = 1;
        """)
        con.commit()
    os.replace(tmp, DB_PATH)
    for name, df in tables.items():
        print(f"{name:32s} {len(df):6d} rows")
    print(f"Database written to {DB_PATH.name}")


if __name__ == "__main__":
    build(force=True)
