# Crop Choice and Profit Risk in Toba Tek Singh

A decision tool for farmers in Toba Tek Singh district, Punjab, Pakistan.

**[Open the live calculator](https://crop-choice-tts.streamlit.app)** (works on a phone; if it
is asleep, press the button to wake it and wait a moment)

**Question:** which crop choices pay off, and how do price, yield, land rent
and selling time change the result?

![Dashboard overview](reports/figures/app_overview.png)

## Main findings

All money figures use 2023-24 costs. One maund is 40 kg.

- **Land rent decides whether wheat pays.** A farmer on rented land needs about
  Rs 2,675 per maund to break even. A farmer who owns the land needs about Rs 1,764.
- **When the wheat is sold matters.** On rented land in 2024, selling in April gave about
  Rs 37,000 profit per acre. Selling in June gave a loss of about Rs 6,000.
- **Sugarcane depends on the mill price.** It breaks even at about Rs 288 per maund. At
  Rs 400 it earned about twice as much per month as wheat did at 2024 prices. At Rs 310 it
  only matched wheat.
- **Farmers are changing crops.** From 2017-18 to 2024-25, wheat area fell 20% and cotton
  56%, while spring (Rabi) maize more than doubled.
- **Wheat prices could not be predicted usefully.** Guessing "no change" beat a linear
  model at 1, 3 and 6 months, so this tool shows risk instead of forecasting prices.

![Wheat profit by month of sale, 2024](reports/figures/3c_selling_month.png)

## The tool

The profit calculator lets a farmer enter their own price, yield, yearly rent and costs, with
labels in English and Urdu.

![Profit calculator](reports/figures/app_calculator.png)

[Example farms](reports/example_farms.md) shows its results for four made-up farms
(`python scripts/example_farms.py`). These are illustrations, not interviews.

There is also a one-page [Urdu break-even sheet](reports/share/wheat_breakeven_urdu.png)
that can be shared by phone.

## Early feedback from five people

Two owner farmers, two tenant farmers and one commission agent answered questions about costs,
prices and rent. All agreed to be included. I summarised their answers from my notes. The table
covers the four farmers.

| | Farmers (median) | Used in this project |
|---|---|---|
| Wheat cost without rent, Rs per acre | 65,000 | 65,859 |
| Wheat yield, maunds per acre | 36 | 38 |
| Price received for 2024 wheat, Rs per maund | 2,825 | 3,640 (April market price) |
| Rent paid by the two tenants, Rs per acre | 105,000 a year | 35,000 for the wheat season |

- **Rent may be too low in this project.** If wheat carries half of the yearly rent, both
  tenants lost roughly Rs 23,000 per acre on 2024 wheat. After this feedback, I added a box
  to the calculator where farmers enter their own yearly rent.
- **Farmers received less than the April market price.** Most sold in late April or May.
- **Sugarcane payments were late.** The three growers waited about two to four months.

Five people are too few to represent the district. They have not reviewed the tool yet.

## What this project cannot tell you

- Costs are **averages for Punjab**, not for this district, and exist only for wheat and
  sugarcane in 2023-24.
- Market prices are **one day per month**, and some were probably not updated at the source.
- Storage costs, loan interest and late mill payments are not included.
- **No farmer has tested the tool yet.** Five people have only been asked about their own numbers.
- The starting rent is a Punjab average and may be well below what local tenants pay now.
- This is a student project, not financial advice.

## Status

| Stage | Status |
|---|---|
| 1. Database and data checks | Done |
| 2. Analysis | Done |
| 3. Dashboard | Done |
| 4. Feedback from real users | Started: five people asked about their numbers; tool not yet tested |
| 5. Online dashboard | Done: [crop-choice-tts.streamlit.app](https://crop-choice-tts.streamlit.app) |
| 6. Final report | Not started |

## How to run

Needs Python 3.12. From this folder:

```
pip install -r requirements.txt
python scripts/build_database.py
python scripts/check_data.py
```

The second command builds `crop_project.db` (SQLite) from the CSV files in
`data/`. The third runs automatic checks and writes
[reports/data_quality.md](reports/data_quality.md). Run both scripts again whenever a
CSV file changes.

Example SQL questions are in [sql/example_queries.sql](sql/example_queries.sql).

The analysis is in [analysis/stage2_analysis.ipynb](analysis/stage2_analysis.ipynb)
(open in VS Code and choose *Run All*). Its calculations live in
`scripts/analysis.py`. To save all charts to `reports/figures/` without the
notebook:

```
python scripts/analysis.py
```

### Can the wheat price be predicted?

```
python scripts/forecast_test.py
```

Each month from January 2020 the script predicts the Faisalabad wheat price 1, 3
and 6 months ahead, using only earlier prices. The simple guess "the price will
not change" had the lowest error every time: 6% off after one month and 20%
after six. A linear model was 8 to 18% worse than that guess. So this project
does not forecast prices. It shows farmers what they can afford if the price
moves. Details: [reports/forecast_test.md](reports/forecast_test.md).

### Dashboard

```
streamlit run app/streamlit_app.py
```

It opens in your browser with five pages: Overview, Profit calculator
(wheat and sugarcane, with your own price, yield, rent and costs; labels in
English and Urdu), Crop trends, Prices and costs, and Data and methods. If
`crop_project.db` is missing, the app builds it from the CSV files.

To check every page automatically:

```
python tests/test_app.py
```

### User feedback

The interview plan is in [feedback/interview_guide.md](feedback/interview_guide.md)
(English and Urdu questions). Print `feedback/answer_sheet.html` from a browser,
type answers into `feedback/feedback_log.csv` (codes like P1, never names), then run the
script below. The shared log is empty: individual answers are kept private.

```
python scripts/summarize_feedback.py
```

This writes `reports/feedback_summary.md`: task success, ratings, and farmers'
own numbers compared with the dashboard defaults. Check the log contains no
names before sharing the project publicly.

### Urdu break-even sheet for farmers

```
python scripts/make_breakeven_sheet.py
```

Writes a one-page Urdu sheet (`reports/share/wheat_breakeven_urdu.html`) and a
WhatsApp-sized image (`wheat_breakeven_urdu.png`, needs Microsoft Edge). It shows
the wheat break-even price per maund for rented and own land at different yields,
the 2024 selling-month lesson, today's market price and a do-it-yourself formula.
All numbers come from the database, so rerun it after updating data. To print
the dashboard address on it, add `--link https://crop-choice-tts.streamlit.app`.

## Folder layout

| Path | What it holds |
|---|---|
| `data/*.csv` | Data typed or extracted from the sources below |
| `scripts/` | Build, check and analysis scripts |
| `analysis/` | Analysis notebook with explanations |
| `app/` | Streamlit dashboard (`streamlit_app.py`, pages in `views/`) |
| `tests/` | Automatic dashboard test |
| `feedback/` | Interview guide, printable answer sheet, feedback log |
| `sql/` | Example queries |
| `reports/` | Generated data quality report and `figures/` (charts) |

## Database tables

| Table | Contents | Coverage |
|---|---|---|
| `crop_stats` | Area, production and yield for 6 crops in the district | 2017-18 to 2024-25 (wheat 2020-21 missing) |
| `market_prices` | Wholesale prices in Toba Tek Singh and Faisalabad, one day per month, with cleaning flags | Jan 2017 to Nov 2026 |
| `official_prices` | Wheat support price and sugarcane indicative price; average prices received in Punjab | 2015-16 to 2023-24 |
| `cost_items`, `cost_summary` | Cost per acre of wheat and sugarcane, average Punjab farmer | 2023-24 |
| `crop_comparison_punjab_2022_23` | Returns of competing crop combinations, Punjab | 2022-23 |
| `fertilizer_prices` | Urea and DAP retail price per 50 kg bag, Punjab | 2013-14 to 2023-24 |
| `fertilizer_sales_tts` | Fertilizer sales in the district | 2018-19 to 2023-24 |
| `economy` | Pakistan CPI, inflation, exchange rate | 2010 to 2025 |
| `weather_daily` | Daily temperature, rain and evapotranspiration (modelled) | 2010 to Oct 2026 |

Views: `weather_season` (Rabi Nov-Apr and Kharif May-Oct totals) and
`prices_monthly_usable` (prices that passed the cleaning rules).

## Price cleaning rules

Written out in `clean_prices()` in `scripts/build_database.py`:

1. A price is **excluded** if its min or max is under half, or over 1.5
   times, the median of the same market and crop in nearby months (3 months
   either side, 6 if data is sparse). This caught 4 prices.
2. A price is **kept but flagged** if its max is over 1.5 times its min, if it
   repeats the previous observation exactly (may not have been updated), or if
   wheat and maize show the same range that day.

## Known limits

The full list is in the data quality report. The most important:

- Costs are averages for Punjab, not for this district, and exist only for
  wheat and sugarcane in 2023-24.
- Market prices are one day per month. Toba Tek Singh has large gaps in
  2020-2022; Faisalabad is nearly complete but often repeats prices.
- Do not merge the two markets: Faisalabad wheat averages about 13% higher.
- Weather is modelled, not measured at a local station.

## Sources

- Bureau of Statistics Punjab, *Punjab Agriculture Statistics* 2019, 2023,
  2024 and 2025: https://bos.punjab.gov.pk/publicationreports
- Crop Reporting Service Punjab, district crop estimates 2019-20 and 2020-21,
  via AMIS: http://www.amis.pk/Agristatistics/DistrictWise/DistrictWiseData.aspx
- AMIS (Agriculture Marketing Information Service, Punjab), daily market
  prices and support prices: http://www.amis.pk
- Agriculture Policy Institute, Wheat Policy Analysis 2023-24 (Series 287) and
  Sugarcane Policy Analysis 2023-24 (Series 286): https://api.gov.pk/Policies
- Open-Meteo historical weather API: https://open-meteo.com
- World Bank World Development Indicators: https://data.worldbank.org

**Using the data.** World Bank and Open-Meteo data are shared under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); Open-Meteo's history is based on
reanalysis data such as ERA5. The World Bank figures are unchanged. The Punjab figures were
copied from the publications above. No reuse terms were found for them, so please check with
the publishers and cite them, not this project. The original PDFs are not included.
