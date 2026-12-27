"""Can we predict the wheat price better than a simple guess?

Walks through time: at each month, every method sees only earlier prices and
predicts the price 1, 3 and 6 months ahead. The errors are then compared.

    python scripts/forecast_test.py

Writes reports/forecast_test.md.
"""
import numpy as np
import pandas as pd

import analysis as a

HORIZONS = [1, 3, 6]
MIN_HISTORY = 36          # months of prices before the first prediction
OUT = a.ROOT / "reports" / "forecast_test.md"


def features(logp, t):
    """Known at month t: recent price changes and the time of year."""
    m = logp.index[t].month
    return [logp.iloc[t] - logp.iloc[t - 1], logp.iloc[t] - logp.iloc[t - 3],
            logp.iloc[t] - logp.iloc[t - 12],
            np.sin(2 * np.pi * m / 12), np.cos(2 * np.pi * m / 12)]


def linear(logp, t, h, penalty=1.0):
    """Ridge regression on past price changes, refitted every month."""
    rows = range(12, t - h + 1)                      # targets no later than month t
    x = np.array([features(logp, i) for i in rows])
    y = np.array([logp.iloc[i + h] - logp.iloc[i] for i in rows])
    mu, sd = x.mean(0), x.std(0) + 1e-9
    z = np.c_[np.ones(len(x)), (x - mu) / sd]
    reg = penalty * np.eye(z.shape[1])
    reg[0, 0] = 0
    beta = np.linalg.solve(z.T @ z + reg, z.T @ y)
    now = np.r_[1, (np.array(features(logp, t)) - mu) / sd]
    return float(np.exp(logp.iloc[t] + now @ beta))


def backtest(market="Faisalabad", crop="Wheat"):
    p = a.monthly_prices(crop)[market]
    p.index = pd.PeriodIndex(p.index, freq="M").to_timestamp()
    p = p.asfreq("MS")
    known = p.notna()
    filled = p.ffill()                               # past values only, never the future
    logp = np.log(filled)
    rows = []
    for t in range(MIN_HISTORY, len(p)):
        for h in HORIZONS:
            if t + h >= len(p) or not known.iloc[t + h]:
                continue
            rows.append({"horizon": h, "month": p.index[t + h], "actual": p.iloc[t + h],
                         "No change": filled.iloc[t],
                         "Same month last year": filled.iloc[t + h - 12],
                         "Linear model": linear(logp, t, h)})
    return pd.DataFrame(rows)


def summary(bt):
    out = []
    for h, g in bt.groupby("horizon"):
        base = (g["No change"] - g.actual).abs().mean()
        for m in ("No change", "Same month last year", "Linear model"):
            err = (g[m] - g.actual).abs()
            out.append({"months ahead": h, "method": m, "tests": len(g),
                        "average error (Rs/40 kg)": round(err.mean() / 2.5),
                        "average error (%)": round((err / g.actual).mean() * 100, 1),
                        "vs no change": f"{(err.mean() / base - 1) * 100:+.0f}%"})
    return pd.DataFrame(out)


if __name__ == "__main__":
    bt = backtest()
    s = summary(bt)
    print(s.to_string(index=False))
    same = (bt[bt.horizon == 1]["No change"] == bt[bt.horizon == 1].actual).mean() * 100
    print(f"months where the price did not move at all: {same:.0f}%")
    lines = ["| " + " | ".join(s.columns) + " |", "|" + "---|" * len(s.columns)]
    lines += ["| " + " | ".join(map(str, r)) + " |" for r in s.values]
    OUT.write_text(
        "# Can the wheat price be predicted?\n\n"
        "Faisalabad wheat, one price per month. Each prediction uses only earlier prices.\n"
        f"Predicted months: {bt.month.min():%b %Y} to {bt.month.max():%b %Y}.\n\n"
        + "\n".join(lines) +
        f"\n\nThe recorded price was identical to the month before in {same:.0f}% of the one-month tests. "
        "Some of these are probably prices that were not updated, which makes "
        "\"no change\" look better than it really is.\n", encoding="utf-8")
    print("wrote", OUT)
