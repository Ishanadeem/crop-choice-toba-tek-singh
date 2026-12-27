"""Automatic checks on crop_project.db. Writes reports/data_quality.md.

Run after building the database:
    python scripts/check_data.py

ERRORS mean something is wrong and must be fixed (exit code 1).
WARNINGS are known limits of the data that the analysis must respect.
"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "crop_project.db"
REPORT = ROOT / "reports" / "data_quality.md"

# Plausible yield ranges for this district (per hectare). Values outside
# mean a misread table or a wrong unit.
YIELD_RANGE = {
    "Wheat": (2.0, 5.5), "Rice": (1.5, 4.5), "Maize (Kharif)": (3.0, 10.0),
    "Maize (Rabi)": (5.0, 12.0), "Sugarcane": (40.0, 100.0), "Cotton": (1.0, 6.0),
}

errors, warnings, passed = [], [], []


def check(ok, message, warn=False, problem=None):
    """Record a check. `problem` is the message used when the check fails."""
    if ok:
        passed.append(message)
    elif warn:
        warnings.append(problem or message)
    else:
        errors.append(problem or message)


def q(con, sql):
    return pd.read_sql(sql, con)


def check_crops(con):
    d = q(con, "SELECT * FROM crop_stats")
    check(not d.duplicated(["crop", "season"]).any(), "crop_stats: one row per crop and season")
    check((d.area_thousand_ha > 0).all(), "crop_stats: every area is positive")
    has_prod = d.production_thousand.notna()
    check(set(d.crop) == set(YIELD_RANGE), "crop_stats: the six expected crops are present")
    for crop, (lo, hi) in YIELD_RANGE.items():
        y = d[(d.crop == crop) & has_prod].yield_per_ha
        bad = d[(d.crop == crop) & has_prod & ~y.between(lo, hi)]
        check(bad.empty, f"crop_stats: {crop} yields between {lo} and {hi} per ha"
              + ("" if bad.empty else f" (outside: {', '.join(bad.season)})"))
    for crop, g in d.groupby("crop"):
        seasons = sorted(g.season_start)
        missing = sorted(set(range(seasons[0], seasons[-1] + 1)) - set(seasons))
        check(not missing, f"crop_stats: {crop} has no gaps between {seasons[0]} and {seasons[-1]}",
              warn=True, problem=f"crop_stats: {crop} is missing seasons starting {missing}")
        no_prod = g[g.production_thousand.isna()].season.tolist()
        check(not no_prod, f"crop_stats: {crop} has production for every season", warn=True,
              problem=f"crop_stats: {crop} has area but no production for {', '.join(no_prod)}")
    notes = d[d.note.str.len() > 0]
    for _, r in notes.iterrows():
        if "Autumn" in r.note or "Spring" in r.note:
            continue
        warnings.append(f"crop_stats note, {r.crop} {r.season}: {r.note}")


def check_prices(con):
    d = q(con, "SELECT * FROM market_prices")
    check((d.min_rs_100kg <= d.max_rs_100kg).all(), "market_prices: min is never above max")
    check((d.min_rs_100kg > 0).all(), "market_prices: all prices positive")
    check(not d.duplicated(["market", "crop", "month"]).any(),
          "market_prices: at most one price per market, crop and month")
    all_months = pd.period_range("2017-01", "2026-11", freq="M").astype(str)
    for (market, crop), g in d.groupby(["market", "crop"]):
        if crop.startswith("Paddy"):
            warnings.append(f"market_prices: {market} {crop} has only {len(g)} prices; too few to analyse")
            continue
        ok = g[g.usable == 1]
        missing = len(all_months) - ok.month.nunique()
        years = pd.Series(sorted(set(all_months) - set(ok.month))).str[:4].value_counts().sort_index()
        thin = ", ".join(f"{y} ({n} missing)" for y, n in years.items() if n >= 6)
        check(missing == 0, f"market_prices: {market} {crop} has a usable price every month",
              warn=True, problem=f"market_prices: {market} {crop} has no usable price in "
              f"{missing} of {len(all_months)} months" + (f"; thin years: {thin}" if thin else ""))
        bad = g[g.usable == 0]
        for _, r in bad.iterrows():
            warnings.append(f"market_prices: excluded {market} {crop} {r.date} "
                            f"({r.min_rs_100kg:.0f}-{r.max_rs_100kg:.0f}): {r['flags']}")
        stale = g["flags"].str.contains("stale").sum()
        if stale:
            warnings.append(f"market_prices: {market} {crop}: {stale} prices repeat the previous "
                            "observation exactly and may not have been updated")
        ident = g["flags"].str.contains("identical").sum()
        if ident:
            warnings.append(f"market_prices: {market} {crop}: {ident} days where wheat and maize "
                            "have the same range (possible entry error)")
    both = q(con, """SELECT t.crop, t.mid_rs_100kg AS tts, f.mid_rs_100kg AS fsd
                     FROM prices_monthly_usable t JOIN prices_monthly_usable f
                     ON t.crop = f.crop AND t.month = f.month
                     WHERE t.market = 'Toba Tek Singh' AND f.market = 'Faisalabad'""")
    for crop, g in both.groupby("crop"):
        r = g.tts.corr(g.fsd)
        gap = ((g.fsd - g.tts) / g.tts * 100).mean()
        check(r > 0.8, f"market_prices: {crop} prices in the two markets move together "
              f"(correlation {r:.2f} over {len(g)} months; Faisalabad {gap:+.1f}% on average)")


def check_costs(con):
    items = q(con, "SELECT * FROM cost_items")
    summ = q(con, "SELECT * FROM cost_summary").set_index("crop")
    for crop, r in summ.iterrows():
        rows = items[items.crop == crop]
        gross = rows[rows.rs_per_acre > 0].rs_per_acre.sum()
        check(abs(gross - r.gross_cost_rs_acre) < 1,
              f"costs: {crop} cost items add up to the reported gross cost "
              f"({gross:,.0f} vs {r.gross_cost_rs_acre:,.2f})")
        rent = rows[rows.item == "Land rent"].rs_per_acre.sum()
        check(abs(rent - r.land_rent_rs_acre) < 1,
              f"costs: {crop} land rent item matches the summary ({rent:,.0f} vs {r.land_rent_rs_acre:,.0f})")
        net = r.gross_cost_rs_acre - r.byproduct_value_rs_acre
        check(abs(net - r.net_cost_rs_acre) < 1, f"costs: {crop} net cost = gross minus by-product value")
        per40 = r.net_cost_rs_acre / (r.yield_kg_acre / 40)
        check(abs(per40 - r.farm_cost_rs_40kg_reported) < 0.5,
              f"costs: {crop} cost per 40 kg recalculates to the report ({per40:.2f})")
        check(abs(per40 + r.marketing_cost_rs_40kg - r.market_cost_rs_40kg_reported) < 0.5,
              f"costs: {crop} market-level cost = farm cost + marketing")
    warnings.append("costs: only 2023-24 Punjab averages for wheat and sugarcane; "
                    "no maize, rice or cotton costs, and no local (district) costs")


def check_other(con):
    w = q(con, "SELECT * FROM weather_daily")
    check(w.isna().sum().sum() == 0, "weather: no missing values")
    check((w.tmin_c <= w.tmax_c).all(), "weather: daily minimum never above maximum")
    check((w.rain_mm >= 0).all(), "weather: rain never negative")
    days = pd.to_datetime(w.date)
    check(days.diff().dropna().dt.days.eq(1).all(), f"weather: every day present ({w.date.min()} to {w.date.max()})")
    warnings.append("weather: modelled values (Open-Meteo reanalysis), not a local weather station")

    o = q(con, "SELECT * FROM official_prices")
    check(not o.duplicated(["crop", "season", "price_type"]).any(), "official_prices: no duplicates")
    for _, r in o[o.note != ""].iterrows():
        warnings.append(f"official_prices: {r.crop} {r.season} {r.price_type}: {r.note}")

    f = q(con, "SELECT * FROM fertilizer_prices")
    starts = sorted(int(y[:4]) for y in f.year)
    check(starts == list(range(starts[0], starts[-1] + 1)), "fertilizer_prices: no missing years")

    e = q(con, "SELECT * FROM economy")
    check(e.cpi_2010_100.notna().all(), f"economy: CPI for every year {e.year.min()}-{e.year.max()}")


def write_report():
    REPORT.parent.mkdir(exist_ok=True)
    lines = ["# Data quality report", "",
             "Generated by `scripts/check_data.py`. Do not edit by hand.", "",
             f"**{len(errors)} errors, {len(warnings)} warnings, {len(passed)} checks passed.**", ""]
    for title, items in (("Errors (must fix)", errors),
                         ("Warnings (limits to state in the analysis)", warnings),
                         ("Passed", passed)):
        lines += [f"## {title}", ""]
        lines += [f"- {m}" for m in items] or ["- None"]
        lines.append("")
    REPORT.write_text("\n".join(lines), encoding="utf-8")


def main():
    if not DB_PATH.exists():
        sys.exit("crop_project.db not found. Run scripts/build_database.py first.")
    with sqlite3.connect(DB_PATH) as con:
        check_crops(con)
        check_prices(con)
        check_costs(con)
        check_other(con)
    write_report()
    print(f"{len(errors)} errors, {len(warnings)} warnings, {len(passed)} passed")
    for m in errors:
        print("ERROR:", m)
    print(f"Report: {REPORT.relative_to(ROOT)}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
