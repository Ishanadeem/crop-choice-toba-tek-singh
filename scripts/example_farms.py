"""Worked examples: what the calculator says for four made-up farms.

    python scripts/example_farms.py     # writes reports/example_farms.md

The farms are invented. They are NOT interviews. Prices and costs come from the database.
"""
import analysis as a

OUT = a.ROOT / "reports" / "example_farms.md"


def result(crop, price_40kg, maunds, own):
    kg = maunds * a.KG_PER_MAUND
    profit = a.profit_per_acre(crop, price_40kg * 2.5, kg, own)
    return profit, a.breakeven_price(crop, kg, own) / 2.5


def main():
    tts = a.monthly_prices("Wheat")["Toba Tek Singh"].dropna()
    tts.index = tts.index.astype(str).str[:7]
    april, june = tts["2024-04"] / 2.5, tts["2024-06"] / 2.5
    last, latest = tts.index[-1], tts.iloc[-1] / 2.5
    farms = [
        ("A. Tenant, sold at harvest", "Wheat", 5, 38, False, april, "market price, April 2024"),
        ("A. Same tenant, sold in June", "Wheat", 5, 38, False, june, "market price, June 2024"),
        ("B. Owner, sold in June", "Wheat", 5, 38, True, june, "market price, June 2024"),
        ("C. Tenant with a low yield", "Wheat", 5, 28, False, latest, f"market price, {last}"),
        ("D. Sugarcane tenant, high mill price", "Sugarcane", 5, 740, False, 400, "indicative price, 2023-24"),
        ("D. Same tenant, lower mill price", "Sugarcane", 5, 740, False, 310, "price received in Punjab, 2022-23"),
    ]
    lines = ["# Example farms", "",
             "**These farms are made up to show how the calculator works. They are not interviews, and no",
             "farmer gave these answers.** Prices and costs come from the project database.", "",
             "| Example | Land | Acres | Yield (maunds/acre) | Price (Rs/40 kg) | Price source | Break-even (Rs/40 kg) | Profit per acre (Rs) | Whole farm (Rs) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for name, crop, acres, maunds, own, price, source in farms:
        profit, be = result(crop, price, maunds, own)
        lines.append(f"| {name} | {'own' if own else 'rented'} | {acres} | {maunds} | {price:,.0f} | {source} | {be:,.0f} | {profit:,.0f} | {profit * acres:,.0f} |")
    lines += ["", "## What the examples show", "",
              "- **A:** the same crop makes a profit in April and a loss in June.",
              "- **B:** the owner still makes a profit at the June price, because there is no rent to pay.",
              "- **C:** a low yield pushes the break-even price just above the market price, so the farm makes a small loss.",
              "- **D:** the mill price changes sugarcane from a strong profit to a small one.", "",
              "## Limits", "",
              "All examples use Punjab-average costs for 2023-24, including the example with a later price.",
              "Costs have probably changed since then. Real farms will differ; see the early feedback in the README.", ""]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()