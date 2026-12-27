"""Analysis functions shared by the notebook (Stage 2) and the dashboard (Stage 3).

Every number in the findings comes from a function here, so the notebook and
the dashboard can never disagree.

Run directly to save all charts to reports/figures/:
    python scripts/analysis.py
"""
import sqlite3
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "crop_project.db"
FIG_DIR = ROOT / "reports" / "figures"

ACRES_PER_HA = 2.47105
KG_PER_MAUND = 40

# Local yields in the cost year (2023-24), from crop_stats.
COST_SEASON = "2023-24"

COLORS = {"Wheat": "#B8860B", "Rice": "#2E8B57", "Sugarcane": "#6A5ACD",
          "Maize (Kharif)": "#D2691E", "Maize (Rabi)": "#F4A460", "Cotton": "#4682B4",
          "Toba Tek Singh": "#1f77b4", "Faisalabad": "#ff7f0e"}


def connect():
    if not DB_PATH.exists():
        # The database is not stored on GitHub; build it from the CSV files.
        import build_database
        build_database.build()
    return sqlite3.connect(DB_PATH)


def read(sql, params=()):
    with connect() as con:
        return pd.read_sql(sql, con, params=params)


def style(ax, title, ylabel=None):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    if ylabel:
        ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)


# ---------------------------------------------------------------- basics

def crop_stats():
    return read("SELECT * FROM crop_stats ORDER BY crop, season_start")


def cpi_factor(to_year=2025):
    """Multiply a price from year Y by factor[Y] to express it in `to_year` rupees."""
    e = read("SELECT year, cpi_2010_100 FROM economy").set_index("year").cpi_2010_100
    return e[to_year] / e


def monthly_prices(crop="Wheat"):
    """Usable monthly mid prices (Rs/100 kg), one column per market."""
    p = read("SELECT market, month, mid_rs_100kg FROM prices_monthly_usable WHERE crop = ?",
             (crop,))
    return p.pivot(index="month", columns="market", values="mid_rs_100kg").sort_index()


def costs(crop):
    return read("SELECT * FROM cost_summary WHERE crop = ?", (crop,)).iloc[0]


def local_yield_kg_acre(crop, season=COST_SEASON):
    s = crop_stats()
    r = s[(s.crop == crop) & (s.season == season)].iloc[0]
    return r.yield_per_ha * 1000 / ACRES_PER_HA


# ---------------------------------------------------------------- Q1 trends

def area_table():
    """Area (thousand ha) by season, one column per crop."""
    return crop_stats().pivot(index="season", columns="crop", values="area_thousand_ha")


def area_change_summary():
    """First vs last season and how much area jumps around year to year."""
    rows = []
    for crop, g in crop_stats().groupby("crop"):
        g = g.sort_values("season_start")
        consecutive = g.season_start.diff() == 1
        yoy = (g.area_thousand_ha.pct_change() * 100)[consecutive]
        rows.append({
            "crop": crop,
            "first_season": g.season.iloc[0], "first_area": g.area_thousand_ha.iloc[0],
            "last_season": g.season.iloc[-1], "last_area": g.area_thousand_ha.iloc[-1],
            "total_change_pct": round((g.area_thousand_ha.iloc[-1] / g.area_thousand_ha.iloc[0] - 1) * 100, 1),
            "avg_yearly_swing_pct": round(yoy.abs().mean(), 1),
            "biggest_yearly_change_pct": round(yoy.loc[yoy.abs().idxmax()], 1),
            "yearly_changes_counted": int(consecutive.sum()),
        })
    return pd.DataFrame(rows).sort_values("avg_yearly_swing_pct", ascending=False)


def chart_area_trends(ax=None):
    ax = ax or plt.subplots(figsize=(9, 5))[1]
    t = area_table()
    for crop in t.columns:
        ax.plot(t.index, t[crop], marker="o", label=crop, color=COLORS[crop])
    style(ax, "Crop area in Toba Tek Singh", "thousand hectares")
    ax.legend(frameon=False, ncol=3, fontsize=9)
    ax.text(0, -0.15, "Wheat 2020-21 missing in sources. Source: Punjab Agriculture Statistics, "
            "Crop Reporting Service.", transform=ax.transAxes, fontsize=8, color="gray")
    return ax


# ---------------------------------------------------------------- Q2 price response

def sowing_price(crop="Wheat", market="Faisalabad", months=("08", "09", "10")):
    """Average real price (2025 Rs/100 kg) in the months before sowing, by calendar year."""
    p = monthly_prices(crop)[market].dropna().reset_index()
    p = p[p.month.str[5:7].isin(months)]
    p["year"] = p.month.str[:4].astype(int)
    out = p.groupby("year").agg(nominal=(market, "mean"), months_used=(market, "size"))
    out["real_2025"] = out.nominal * cpi_factor().reindex(out.index)
    return out


def price_response(crop="Wheat", market="Faisalabad"):
    """Change in sown area vs change in pre-sowing real price, consecutive seasons only.

    Season starting in year Y (sown Nov Y for wheat) is compared with the
    price in Aug-Oct of year Y.
    """
    a = crop_stats()
    a = a[a.crop == crop].set_index("season_start").area_thousand_ha
    p = sowing_price(crop, market)
    rows = []
    for y in a.index:
        if y - 1 in a.index and y in p.index and y - 1 in p.index:
            rows.append({
                "season": f"{y}-{str(y + 1)[2:]}",
                "price_before_sowing_real": round(p.real_2025[y]),
                "price_change_pct": round((p.real_2025[y] / p.real_2025[y - 1] - 1) * 100, 1),
                "area": a[y],
                "area_change_pct": round((a[y] / a[y - 1] - 1) * 100, 1),
            })
    df = pd.DataFrame(rows)
    df["same_direction"] = (df.price_change_pct > 0) == (df.area_change_pct > 0)
    return df


def chart_price_response(ax=None, crop="Wheat"):
    ax = ax or plt.subplots(figsize=(7, 5))[1]
    d = price_response(crop)
    ax.axhline(0, color="gray", lw=0.8)
    ax.axvline(0, color="gray", lw=0.8)
    ax.scatter(d.price_change_pct, d.area_change_pct, s=60, color=COLORS[crop])
    for _, r in d.iterrows():
        ax.annotate(r.season, (r.price_change_pct, r.area_change_pct),
                    textcoords="offset points", xytext=(6, 4), fontsize=9)
    style(ax, f"{crop}: price before sowing vs area sown", "change in area sown (%)")
    ax.set_xlabel("change in real price, Aug-Oct before sowing (%, Faisalabad)")
    return ax


# ---------------------------------------------------------------- Q3 wheat break-even

def profit_per_acre(crop, price_rs_100kg, yield_kg_acre=None, own_land=False):
    """Profit per acre at a market price (Rs/100 kg).

    Uses API's 2023-24 Punjab net cost (already credits straw / cane tops),
    minus land rent if the farmer owns the land, and the API marketing cost.
    """
    c = costs(crop)
    y = local_yield_kg_acre(crop) if yield_kg_acre is None else yield_kg_acre
    cost = c.net_cost_rs_acre - (c.land_rent_rs_acre if own_land else 0)
    revenue = (price_rs_100kg / 100 - c.marketing_cost_rs_40kg / KG_PER_MAUND) * y
    return revenue - cost


def breakeven_price(crop, yield_kg_acre=None, own_land=False):
    """Market price (Rs/100 kg) at which profit is zero."""
    c = costs(crop)
    y = local_yield_kg_acre(crop) if yield_kg_acre is None else yield_kg_acre
    cost = c.net_cost_rs_acre - (c.land_rent_rs_acre if own_land else 0)
    return (cost / y + c.marketing_cost_rs_40kg / KG_PER_MAUND) * 100


def breakeven_table():
    rows = []
    for label, y in (("Punjab average yield (API)", costs("Wheat").yield_kg_acre),
                     ("Toba Tek Singh yield 2023-24", local_yield_kg_acre("Wheat"))):
        rows.append({"yield": label, "kg_per_acre": round(y),
                     "breakeven_rented_land": round(breakeven_price("Wheat", y)),
                     "breakeven_own_land": round(breakeven_price("Wheat", y, own_land=True))})
    return pd.DataFrame(rows)


def profit_grid(own_land=False, yields=None, prices=None):
    """Wheat profit per acre for a grid of yields (rows) and prices (columns)."""
    yields = yields or [1000, 1200, 1400, 1537, 1700, 1900]
    prices = prices or [5000, 6000, 7000, 8000, 9000, 10000, 11000]
    return pd.DataFrame({p: [round(profit_per_acre("Wheat", p, y, own_land)) for y in yields]
                         for p in prices}, index=pd.Index(yields, name="kg per acre"))


def selling_month_profit(start="2024-04", end="2025-03"):
    """Wheat profit per acre (local yield) if the whole crop were sold in each month."""
    p = monthly_prices("Wheat").loc[start:end]
    out = pd.DataFrame(index=p.index)
    for m in p.columns:
        out[f"price_{m}"] = p[m]
        out[f"profit_rented_{m}"] = p[m].map(lambda v: round(profit_per_acre("Wheat", v)) if pd.notna(v) else None)
    tts = p["Toba Tek Singh"]
    out["profit_own_land_Toba Tek Singh"] = tts.map(
        lambda v: round(profit_per_acre("Wheat", v, own_land=True)) if pd.notna(v) else None)
    return out


def chart_profit_grid(ax=None, own_land=False):
    ax = ax or plt.subplots(figsize=(8, 4.5))[1]
    g = profit_grid(own_land)
    lim = max(abs(g.values.min()), abs(g.values.max()))
    ax.imshow(g.values, cmap="RdYlGn", vmin=-lim, vmax=lim, aspect="auto")
    ax.set_xticks(range(len(g.columns)), [f"{c:,}" for c in g.columns])
    ax.set_yticks(range(len(g.index)), [f"{i:,}" for i in g.index])
    for i in range(g.shape[0]):
        for j in range(g.shape[1]):
            ax.text(j, i, f"{g.values[i, j] / 1000:+.0f}k", ha="center", va="center", fontsize=8)
    ax.set_xlabel("wheat price (Rs per 100 kg)")
    ax.set_ylabel("yield (kg per acre)")
    who = "own land (no rent)" if own_land else "rented land"
    ax.set_title(f"Wheat profit per acre, {who}", loc="left", fontsize=12, fontweight="bold")
    return ax


def chart_selling_month(ax=None):
    ax = ax or plt.subplots(figsize=(9, 4.5))[1]
    s = selling_month_profit()
    x = range(len(s))
    ax.bar([i - 0.2 for i in x], s["profit_rented_Toba Tek Singh"], width=0.4,
           label="Toba Tek Singh price", color=COLORS["Toba Tek Singh"])
    ax.bar([i + 0.2 for i in x], s["profit_rented_Faisalabad"], width=0.4,
           label="Faisalabad price", color=COLORS["Faisalabad"])
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(list(x), [m[2:] for m in s.index], rotation=45)
    style(ax, "Wheat profit per acre by month sold, 2024 harvest (rented land)", "Rs per acre")
    ax.legend(frameon=False)
    ax.text(0, -0.28, "Local 2023-24 yield, API 2023-24 Punjab costs. One price per month; "
            "storage costs and losses not included.\nThe Faisalabad April 2024 price (11,938) "
            "may be a stale pre-harvest quote.", transform=ax.transAxes, fontsize=8, color="gray")
    return ax


# ---------------------------------------------------------------- farmer calculator
# Farmers think in maunds (40 kg) and Rs per 40 kg, so the calculator does too.

def cost_items(crop):
    """API 2023-24 cost items (Rs per acre). By-product value is a negative item."""
    return read("SELECT item, rs_per_acre FROM cost_items WHERE crop = ? "
                "ORDER BY rs_per_acre DESC", (crop,))


def farm_budget(price_40kg, yield_maunds, items, marketing_40kg, own_land=False, acres=1.0):
    """Profit for a farmer's own numbers.

    items: DataFrame with columns item, rs_per_acre (may be edited by the user).
    Land rent is left out when the farmer owns the land.
    """
    use = items if not own_land else items[items.item != "Land rent"]
    cost = float(use.rs_per_acre.sum())
    revenue = (price_40kg - marketing_40kg) * yield_maunds
    profit = revenue - cost
    return {
        "revenue_acre": revenue,
        "cost_acre": cost,
        "profit_acre": profit,
        "profit_total": profit * acres,
        "breakeven_price_40kg": cost / yield_maunds + marketing_40kg if yield_maunds else None,
        "breakeven_yield_maunds": cost / (price_40kg - marketing_40kg) if price_40kg > marketing_40kg else None,
        "cost_per_maund": cost / yield_maunds if yield_maunds else None,
    }


# Share of a year's rent charged to each crop: wheat leaves half the year for a
# summer crop, sugarcane uses the land all year.
RENT_SHARE = {"Wheat": 0.5, "Sugarcane": 1.0}


def with_yearly_rent(items, rent_year, share):
    """Copy of the cost items with land rent set to `share` (0 to 1) of a year's rent."""
    other = items[items.item != "Land rent"]
    rent = pd.DataFrame({"item": ["Land rent"], "rs_per_acre": [float(rent_year * share)]})
    return pd.concat([other, rent], ignore_index=True)


def default_inputs(crop):
    """Starting values for the calculator: local 2023-24 yield, API costs, recent price."""
    c = costs(crop)
    maunds = local_yield_kg_acre(crop) / KG_PER_MAUND
    if crop == "Wheat":
        p = monthly_prices("Wheat")["Toba Tek Singh"].dropna()
        price, price_source = p.iloc[-1] / 2.5, f"Toba Tek Singh market, {p.index[-1]}"
    else:
        r = read("SELECT season, rs_40kg FROM official_prices WHERE crop = 'Sugarcane' "
                 "AND price_type = 'indicative price' ORDER BY season_start DESC LIMIT 1").iloc[0]
        price, price_source = r.rs_40kg, f"government indicative price, {r.season}"
    return {"price_40kg": float(round(price)), "yield_maunds": float(round(maunds, 1)),
            "marketing_40kg": float(c.marketing_cost_rs_40kg), "price_source": price_source,
            "rent_year": float(round(c.land_rent_rs_acre / RENT_SHARE[crop]))}


# ---------------------------------------------------------------- Q4 sugarcane vs wheat

WHEAT_MONTHS = 5    # about 148 days, implied by API 2022-23 tables
CANE_MONTHS = 13    # about 398 days, implied by API 2022-23 tables


def cane_vs_wheat(cane_prices_40kg=(310, 400), wheat_price_100kg=None):
    """Profit per acre and per month of land use, using local 2023-24 yields.

    wheat_price defaults to the average usable Toba Tek Singh price Apr-Jun 2024.
    """
    if wheat_price_100kg is None:
        wheat_price_100kg = monthly_prices("Wheat").loc["2024-04":"2024-06", "Toba Tek Singh"].mean()
    wheat_profit = profit_per_acre("Wheat", wheat_price_100kg)
    rows = [{"option": f"Wheat at Rs {wheat_price_100kg:,.0f}/100 kg (Apr-Jun 2024)",
             "profit_per_acre": round(wheat_profit), "months_on_land": WHEAT_MONTHS,
             "profit_per_month": round(wheat_profit / WHEAT_MONTHS), "summer_crop_must_earn": None}]
    for cp in cane_prices_40kg:
        cane_profit = profit_per_acre("Sugarcane", cp * 2.5)
        rows.append({"option": f"Sugarcane at Rs {cp}/40 kg",
                     "profit_per_acre": round(cane_profit), "months_on_land": CANE_MONTHS,
                     "profit_per_month": round(cane_profit / CANE_MONTHS),
                     "summer_crop_must_earn": round(cane_profit - wheat_profit)})
    return pd.DataFrame(rows)


def cane_breakeven_40kg():
    return breakeven_price("Sugarcane") / 2.5


def chart_cane_vs_wheat(ax=None):
    ax = ax or plt.subplots(figsize=(8, 4.5))[1]
    d = cane_vs_wheat()
    colors = [COLORS["Wheat"], COLORS["Sugarcane"], COLORS["Sugarcane"]]
    ax.barh(d.option, d.profit_per_month, color=colors)
    for i, v in enumerate(d.profit_per_month):
        ax.text(v, i, f"  Rs {v:,.0f}", va="center", fontsize=9)
    style(ax, "Profit per acre per month of land use (rented land)")
    ax.grid(axis="x", alpha=0.3)
    ax.set_xlabel("Rs per acre per month")
    return ax


# ---------------------------------------------------------------- Q5 inflation and fertilizer

def real_prices(crop="Wheat"):
    """Yearly average price per market, nominal and in 2025 rupees."""
    p = monthly_prices(crop).reset_index()
    p["year"] = p.month.str[:4].astype(int)
    rows = []
    f = cpi_factor()
    for market in ("Toba Tek Singh", "Faisalabad"):
        g = p.groupby("year")[market].agg(["mean", "count"])
        for y, r in g.iterrows():
            if r["count"] >= 6 and y in f.index:
                rows.append({"year": y, "market": market, "months": int(r["count"]),
                             "nominal": round(r["mean"]), "real_2025": round(r["mean"] * f[y])})
    return pd.DataFrame(rows)


def official_real_prices():
    o = read("SELECT * FROM official_prices WHERE crop = 'Wheat'")
    f = cpi_factor()
    # Crop year 2015-16 is harvested in 2016, so deflate with the harvest year.
    o["harvest_year"] = o.season_start + 1
    o = o[o.harvest_year.isin(f.index)].copy()
    o["real_2025_rs_100kg"] = (o.rs_100kg * o.harvest_year.map(f)).round()
    return o[["season", "price_type", "rs_100kg", "real_2025_rs_100kg"]]


def fertilizer_affordability():
    """How many kg of wheat pay for one 50 kg bag of urea or DAP.

    Fertilizer years run Jul-Jun, so wheat is averaged over the same months
    (Faisalabad, which has the fewest gaps).
    """
    fert = read("SELECT * FROM fertilizer_prices")
    p = monthly_prices("Wheat")["Faisalabad"].dropna()
    rows = []
    for _, r in fert.iterrows():
        y = int(r.year[:4])
        w = p.loc[f"{y}-07":f"{y + 1}-06"]
        if len(w) < 9:
            continue
        price_kg = w.mean() / 100
        rows.append({"year": r.year, "wheat_rs_100kg": round(w.mean()),
                     "urea_bag": r.urea_rs_50kg, "dap_bag": r.dap_rs_50kg,
                     "kg_wheat_per_urea_bag": round(r.urea_rs_50kg / price_kg),
                     "kg_wheat_per_dap_bag": round(r.dap_rs_50kg / price_kg)})
    return pd.DataFrame(rows)


def chart_real_prices(ax=None):
    ax = ax or plt.subplots(figsize=(9, 5))[1]
    d = real_prices()
    for market, g in d.groupby("market"):
        ax.plot(g.year, g.nominal, ls="--", color=COLORS[market], alpha=0.6, label=f"{market}, nominal")
        ax.plot(g.year, g.real_2025, marker="o", color=COLORS[market], label=f"{market}, in 2025 rupees")
    style(ax, "Wheat price: nominal vs adjusted for inflation", "Rs per 100 kg")
    ax.legend(frameon=False, fontsize=9)
    ax.text(0, -0.15, "Years with at least 6 usable monthly prices. CPI: World Bank.",
            transform=ax.transAxes, fontsize=8, color="gray")
    return ax


def chart_fertilizer(ax=None):
    ax = ax or plt.subplots(figsize=(9, 4.5))[1]
    d = fertilizer_affordability()
    ax.plot(d.year, d.kg_wheat_per_dap_bag, marker="o", label="DAP bag", color="#8B0000")
    ax.plot(d.year, d.kg_wheat_per_urea_bag, marker="o", label="Urea bag", color="#2F4F4F")
    style(ax, "Kg of wheat a farmer must sell to buy one 50 kg fertilizer bag", "kg of wheat")
    ax.legend(frameon=False)
    ax.text(0, -0.15, "Fertilizer: Punjab average retail price. Wheat: Faisalabad, same Jul-Jun year.",
            transform=ax.transAxes, fontsize=8, color="gray")
    return ax


# ---------------------------------------------------------------- save all

CHARTS = {
    "1_area_trends": chart_area_trends,
    "2_price_response": chart_price_response,
    "3a_profit_grid_rented": lambda ax: chart_profit_grid(ax, own_land=False),
    "3b_profit_grid_own": lambda ax: chart_profit_grid(ax, own_land=True),
    "3c_selling_month": chart_selling_month,
    "4_cane_vs_wheat": chart_cane_vs_wheat,
    "5a_real_prices": chart_real_prices,
    "5b_fertilizer": chart_fertilizer,
}


def save_all_charts():
    matplotlib.use("Agg")
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    for name, fn in CHARTS.items():
        fig, ax = plt.subplots(figsize=(9, 5))
        fn(ax)
        fig.tight_layout()
        fig.savefig(FIG_DIR / f"{name}.png", dpi=150)
        plt.close(fig)
        print("saved", name)


if __name__ == "__main__":
    save_all_charts()
