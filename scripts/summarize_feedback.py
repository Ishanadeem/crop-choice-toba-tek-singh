"""Summarize the user interviews in feedback/feedback_log.csv.

Writes reports/feedback_summary.md with:
  - who was interviewed
  - how many could do each calculator task alone
  - average ratings
  - farmers' own numbers compared with the dashboard defaults
  - everything people found confusing or missing

    python scripts/summarize_feedback.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis as a  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "feedback" / "feedback_log.csv"
OUT = ROOT / "reports" / "feedback_summary.md"

TASKS = {"t1_profit": "T1 find profit per acre", "t2_breakeven": "T2 find break-even price",
         "t3_compare": "T3 compare wheat and sugarcane"}
RATINGS = {"r1_easy": "R1 easy to understand", "r2_realistic": "R2 numbers realistic",
           "r3_would_use": "R3 would use it", "r4_would_share": "R4 would show others"}


def md_table(df):
    """Markdown table without extra libraries."""
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |")
    return "\n".join(lines)


def dashboard_defaults():
    """The values the dashboard assumes, to compare with what farmers report."""
    w = a.costs("Wheat")
    apr_2024 = a.monthly_prices("Wheat").loc["2024-04", "Toba Tek Singh"] / 2.5
    return {
        "wheat_yield_maunds": ("Wheat yield (maunds/acre)", a.default_inputs("Wheat")["yield_maunds"]),
        "wheat_cost_no_rent_rs_acre": ("Wheat cost without rent (Rs/acre)",
                                       w.net_cost_rs_acre - w.land_rent_rs_acre),
        "wheat_price_2024_rs_40kg": ("Wheat price 2024 (Rs/40 kg; default = April, local market)", apr_2024),
        "marketing_rs_40kg": ("Marketing cost (Rs/40 kg)", w.marketing_cost_rs_40kg),
        "cane_price_rs_40kg": ("Sugarcane mill price (Rs/40 kg)", a.default_inputs("Sugarcane")["price_40kg"]),
        # The dashboard charges wheat only its season's share of rent (Rs 35,000),
        # so yearly theka is shown without a default to compare against.
        "rent_rs_acre_year": ("Yearly rent / theka (Rs/acre; dashboard uses 35,000 for the wheat season)", None),
        "cane_payment_delay_months": ("Sugarcane payment delay (months)", None),
        "summer_profit_rs_acre": ("Summer crop profit (Rs/acre)", None),
    }


def summarize(log_path=LOG, out_path=OUT):
    df = pd.read_csv(log_path, dtype={"participant": str})
    df = df[df.participant.notna()]
    if df.empty:
        print(f"No interviews in {log_path.name} yet. Add one row per person, then run again.")
        return None

    dates = df.date.dropna()
    when = f"{dates.min()} to {dates.max()}" if len(dates) else "dates not recorded"
    parts = [f"# Feedback summary\n\n{len(df)} people interviewed ({when}).\n"]

    parts.append("## Who\n")
    who = df.groupby("role").agg(people=("participant", "count"),
                                 median_acres=("acres", "median")).reset_index()
    parts.append(md_table(who) + "\n")

    parts.append("## Could they use the calculator?\n")
    rows = []
    for col, label in TASKS.items():
        s = df[col].dropna().astype(str).str.strip().str.lower()
        rows.append({"task": label, "done alone": (s == "done").sum(), "needed help": (s == "help").sum(),
                     "failed": (s == "failed").sum(), "asked": len(s)})
    parts.append(md_table(pd.DataFrame(rows)) + "\n")

    parts.append("## Ratings (1 = not at all, 5 = very much)\n")
    rows = [{"question": label, "average": round(df[col].mean(), 1) if df[col].notna().any() else None,
             "lowest": df[col].min(), "answers": int(df[col].notna().sum())} for col, label in RATINGS.items()]
    parts.append(md_table(pd.DataFrame(rows)) + "\n")

    parts.append("## Farmers' numbers vs dashboard defaults\n")
    parts.append("If the median is far from the default, consider changing the default "
                 "or explaining the difference on the dashboard.\n")
    rows = []
    for col, (label, default) in dashboard_defaults().items():
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        if s.empty:
            continue
        med = s.median()
        diff = f"{(med / default - 1) * 100:+.0f}%" if default else ""
        rows.append({"item": label, "answers": len(s), "median": f"{med:,.0f}",
                     "range": f"{s.min():,.0f} – {s.max():,.0f}",
                     "dashboard default": "" if default is None else f"{default:,.0f}",
                     "median vs default": diff})
    parts.append(md_table(pd.DataFrame(rows)) + "\n" if rows else "No numbers given yet.\n")

    for col, title in (("wheat_sale_month_2024", "When they sold wheat in 2024"),
                       ("device", "Preferred device"), ("language", "Preferred language"),
                       ("got_sheet", "Received the break-even sheet"),
                       ("used_sheet_later", "Used the sheet later (asked 2-4 weeks after)")):
        s = df[col].dropna() if col in df else pd.Series(dtype=str)
        if not s.empty:
            counts = s.value_counts().rename_axis("answer").reset_index(name="people")
            parts.append(f"## {title}\n\n" + md_table(counts) + "\n")

    for col, title in (("confusing", "What was confusing"), ("missing", "What is missing"),
                       ("quote", "Quotes"), ("changes_made", "Changes made after feedback")):
        s = df[["participant", col]].dropna()
        if not s.empty:
            parts.append(f"## {title}\n\n" + "\n".join(f"- **{p}:** {t}" for p, t in s.values) + "\n")

    out_path.parent.mkdir(exist_ok=True)
    out_path.write_text("\n".join(parts), encoding="utf-8")
    print(f"Summary of {len(df)} interviews written to {out_path}")
    return out_path


if __name__ == "__main__":
    summarize()
