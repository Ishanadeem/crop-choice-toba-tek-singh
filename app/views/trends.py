import matplotlib.pyplot as plt
import streamlit as st

from common import a, cached, source_note

st.title("📈 Crop trends in Toba Tek Singh")

stats = cached("crop_stats")
crops = sorted(stats.crop.unique())
measures = {"Area (thousand hectares)": "area_thousand_ha",
            "Yield (tonnes per hectare)": "yield_per_ha"}

c1, c2 = st.columns([2, 1])
chosen = c1.multiselect("Crops", crops, default=crops)
measure = c2.radio("Show", list(measures), horizontal=True)

if chosen:
    t = stats[stats.crop.isin(chosen)].pivot(index="season", columns="crop", values=measures[measure])
    st.line_chart(t, y_label=measure, color=[a.COLORS[c] for c in t.columns])
    source_note("Punjab Agriculture Statistics (Bureau of Statistics Punjab) and Crop Reporting "
                "Service via AMIS. Wheat 2020-21 is missing in all sources found.")

st.subheader("Which crops change the most?")
st.markdown("*Average yearly swing* is the typical size of a one-year change in area, up or down. "
            "A large swing means farmers often switch in and out of that crop.")
st.dataframe(cached("area_change_summary"), hide_index=True, use_container_width=True,
             column_config={
                 "first_season": "from", "last_season": "to",
                 "first_area": "first area (k ha)", "last_area": "last area (k ha)",
                 "total_change_pct": st.column_config.NumberColumn("total change", format="%.1f%%"),
                 "avg_yearly_swing_pct": st.column_config.NumberColumn("avg yearly swing", format="%.1f%%"),
                 "biggest_yearly_change_pct": st.column_config.NumberColumn("biggest 1-year change", format="%.1f%%"),
                 "yearly_changes_counted": "years compared"})

st.subheader("Do farmers plant more wheat after prices rise?")
resp = cached("price_response")
left, right = st.columns([3, 2])
with left:
    fig, ax = plt.subplots(figsize=(7, 4.5))
    a.chart_price_response(ax)
    fig.tight_layout()
    st.pyplot(fig)
with right:
    st.dataframe(resp[["season", "price_change_pct", "area_change_pct", "same_direction"]],
                 hide_index=True, use_container_width=True,
                 column_config={"price_change_pct": "price %", "area_change_pct": "area %",
                                "same_direction": "same way?"})
    corr = resp.price_change_pct.corr(resp.area_change_pct)
    st.markdown(f"Area moved with the price in **{resp.same_direction.sum()} of {len(resp)}** seasons "
                f"(correlation {corr:.2f}). With only {len(resp)} seasons this is a pattern, not proof.")
st.caption("Price = Faisalabad wheat, average of August-October before sowing, in 2025 rupees.")
