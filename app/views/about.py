import streamlit as st

st.title("📄 Data and methods")

st.markdown("""
### How profit is calculated

**Profit per acre = (price − marketing cost) × yield − cost of growing**

- Prices and marketing costs are in Rs per 40 kg (one maund); yield is in maunds per acre.
- *Cost of growing* is the Agricultural Policy Institute's 2023-24 average for Punjab:
  land preparation, seed, fertilizer, irrigation, plant protection, harvesting, land rent
  and other costs, minus the value of straw (wheat) or tops (sugarcane).
- If you own the land, land rent is removed from the cost.
- **Break-even price** = cost ÷ yield + marketing cost.

### Data sources

| Data | Source | Years |
|---|---|---|
| Crop area, production, yield | Bureau of Statistics Punjab, *Punjab Agriculture Statistics*; Crop Reporting Service via AMIS | 2017-18 to 2024-25 |
| Market prices (Toba Tek Singh, Faisalabad) | AMIS Punjab (amis.pk), one day per month | 2017 to 2026 |
| Support and indicative prices | AMIS; Agricultural Policy Institute | 2015-16 to 2023-24 |
| Cost of production | Agricultural Policy Institute (api.gov.pk), Series 286 and 287 | 2023-24 |
| Fertilizer prices and sales | *Punjab Agriculture Statistics* | 2013-14 to 2023-24 |
| Inflation (CPI) | World Bank | 2010 to 2025 |

### Limits — read before using the numbers

- Costs are **Punjab averages**, not Toba Tek Singh costs, and only for **2023-24**.
  Use *Edit costs* in the calculator to enter your own.
- Market prices are **one day per month**. Toba Tek Singh has gaps in 2020-2022.
- Wheat area for 2020-21 is missing from every source found.
- Storage costs, loan interest, and delays in sugarcane mill payments are not included.
- No published cost data exists for rice, maize or cotton, so the calculator covers
  only wheat and sugarcane.

### Data cleaning

Each price is compared with the median price of the same crop and market in nearby months.
Prices less than half or more than 1.5 times that median are excluded (4 of 402).
Suspicious prices, such as repeats of last month's price, are kept but flagged.
The full check report is `reports/data_quality.md` in the project folder.
""")
