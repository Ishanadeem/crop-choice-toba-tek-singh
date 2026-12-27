import pandas as pd
import streamlit as st

from common import a, cached, source_note

st.title("💰 Prices and costs")

# ---------------------------------------------------------------- market prices
st.subheader("Wholesale market prices")
c1, c2, c3 = st.columns(3)
crop = c1.selectbox("Crop", ["Wheat", "Maize", "Paddy (Basmati)"])
unit = c2.radio("Unit", ["Rs per 40 kg", "Rs per 100 kg"], horizontal=True)
real = c3.toggle("Adjust for inflation (2025 rupees)",
                 help="Shows what each price would be worth in 2025 money, using the World Bank "
                      "consumer price index. 2026 is not shown when this is on (no index yet).")

p = cached("monthly_prices", crop).copy()
p.index = pd.to_datetime(p.index)
if real:
    f = cached("cpi_factor")
    p = p.mul(p.index.year.map(f).values, axis=0).dropna(how="all")
if unit == "Rs per 40 kg":
    p = p / 2.5
st.line_chart(p, y_label=unit + (" (2025 rupees)" if real else ""),
              color=[a.COLORS[m] for m in p.columns])
source_note("AMIS Punjab, one observed day per month. Prices that failed the cleaning rules are left out, "
            "so gaps are real gaps. Faisalabad is usually higher than Toba Tek Singh; do not mix the two.")

if crop == "Wheat":
    st.markdown("**Official wheat prices, Rs per 40 kg** — as announced, and in 2025 rupees")
    o = cached("official_real_prices")
    t = pd.DataFrame({
        "support price": o[o.price_type == "support price"].set_index("season").rs_100kg / 2.5,
        "support price (2025 Rs)": o[o.price_type == "support price"].set_index("season").real_2025_rs_100kg / 2.5,
        "Punjab average market price": o[o.price_type != "support price"].set_index("season").rs_100kg / 2.5,
        "market price (2025 Rs)": o[o.price_type != "support price"].set_index("season").real_2025_rs_100kg / 2.5,
    }).round()
    st.dataframe(t, use_container_width=True,
                 column_config={c: st.column_config.NumberColumn(format="localized") for c in t.columns})

with st.expander("Prices excluded by the cleaning rules"):
    ex = cached("read", "SELECT market, date, crop, min_rs_100kg, max_rs_100kg, flags "
                        "FROM market_prices WHERE usable = 0")
    st.dataframe(ex, hide_index=True, use_container_width=True)

# ---------------------------------------------------------------- fertilizer
st.subheader("Fertilizer: how much wheat buys one bag?")
fert = cached("fertilizer_affordability").rename(columns={
    "wheat_rs_100kg": "wheat (Rs/100 kg)", "urea_bag": "urea (Rs/bag)", "dap_bag": "DAP (Rs/bag)",
    "kg_wheat_per_urea_bag": "kg wheat per urea bag", "kg_wheat_per_dap_bag": "kg wheat per DAP bag"})
st.line_chart(fert, x="year", y=["kg wheat per DAP bag", "kg wheat per urea bag"],
              y_label="kg of wheat per 50 kg bag", color=["#C0392B", "#7FB3D5"])
st.dataframe(fert, hide_index=True, use_container_width=True)
source_note("Punjab average fertilizer retail prices (Punjab Agriculture Statistics); "
            "wheat = Faisalabad average over the same July-June year.")

# ---------------------------------------------------------------- costs
st.subheader("Cost of growing one acre (Punjab average, 2023-24)")
cw, cs = st.columns(2)
for col, c in ((cw, "Wheat"), (cs, "Sugarcane")):
    items = cached("cost_items", c)
    col.markdown(f"**{c}** — net cost Rs {items.rs_per_acre.sum():,.0f} per acre "
                 f"(after subtracting {'straw' if c == 'Wheat' else 'tops'} value)")
    col.bar_chart(items[items.rs_per_acre > 0], x="item", y="rs_per_acre", horizontal=True,
                  y_label="Rs per acre", x_label="", color=a.COLORS[c])
source_note("Agricultural Policy Institute, Wheat Policy Analysis 2023-24 (Series 287) and "
            "Sugarcane Policy Analysis 2023-24 (Series 286).")
