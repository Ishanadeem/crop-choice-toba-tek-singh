import streamlit as st

from common import cached, rs

st.title("🌾 Crop choice and profit risk in Toba Tek Singh")
st.markdown(
    "Which crops pay off for farmers in Toba Tek Singh, and how much do **price, yield, "
    "land rent and the month of sale** change the answer? This dashboard uses only public "
    "data (2017–2026) to help farmers and students check the numbers for themselves."
)

# ---- headline numbers, all calculated live from the database
area = cached("area_change_summary").set_index("crop")
be = cached("breakeven_table").set_index("yield")
sell = cached("selling_month_profit")
fert = cached("fertilizer_affordability")
wheat = area.loc["Wheat"]
be_local = be.iloc[1].breakeven_rented_land / 2.5

apr, jun = sell.loc["2024-04", "profit_rented_Toba Tek Singh"], sell.loc["2024-06", "profit_rented_Toba Tek Singh"]
c1, c2, c3, c4 = st.columns(4)
with c1, st.container(border=True):
    st.metric(f"Wheat area, {wheat.last_season}", f"{wheat.last_area:.0f}k ha",
              f"{wheat.total_change_pct:+.0f}% since {wheat.first_season}")
with c2, st.container(border=True):
    st.metric("Wheat break-even (rented land)", rs(be_local))
    st.caption("per 40 kg, at the district's 2023-24 yield")
with c3, st.container(border=True):
    st.metric("2024 wheat profit per acre", f"{apr / 1000:+.0f}k → {jun / 1000:+.0f}k")
    st.caption("Rs, rented land, sold in April vs June")
with c4, st.container(border=True):
    st.metric("Wheat to buy 1 DAP bag", f"{fert.kg_wheat_per_dap_bag.iloc[-1]} kg")
    st.caption(f"in {fert.year.iloc[-1]}; was {fert.kg_wheat_per_dap_bag.iloc[0]} kg in {fert.year.iloc[0]}")

st.subheader("What the data shows")
st.markdown(f"""
1. **Wheat is shrinking slowly, cotton is collapsing.** Wheat area fell
   {abs(wheat.total_change_pct):.0f}%, cotton {abs(area.loc['Cotton'].total_change_pct):.0f}%.
   Rabi maize more than doubled and rice grew {area.loc['Rice'].total_change_pct:.0f}%.
2. **When you sell matters as much as what you grow.** In 2024 a farmer on rented land
   who sold wheat in April made about {rs(apr)} per acre; one who sold in June lost about
   {rs(abs(jun))}.
3. **Land rent decides profit.** Farmers who own their land stayed profitable in every month of 2024.
4. **Sugarcane only wins at a high mill price.** At Rs 400 per 40 kg it earned about twice what
   wheat earned per month on the land at 2024 wheat prices; at Rs 310 it barely matches wheat alone.
   With higher wheat prices the answer flips — try it in the calculator.
5. **Wheat has lost buying power.** After inflation the wheat price is below its 2017 level,
   and DAP fertilizer now costs much more wheat per bag.
""")

st.info("👉 Try the **Profit calculator** with your own price, yield and costs.", icon="🧮")
st.caption("Costs are Punjab averages for 2023-24 (Agricultural Policy Institute). "
           "See *Data and methods* for sources and limits.")
