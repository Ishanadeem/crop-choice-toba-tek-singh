import pandas as pd
import streamlit as st

from common import a, cached, rs

st.title("🧮 Profit calculator · منافع کا حساب")
st.markdown("Enter your own numbers. Starting values are the district's 2023-24 yield, "
            "the latest Toba Tek Singh market price, and the government's 2023-24 average costs for Punjab.")

tab_crop, tab_compare = st.tabs(["My crop", "Wheat or sugarcane?"])

# ============================================================ tab 1: one crop
with tab_crop:
    crop = st.radio("Crop · فصل", ["Wheat", "Sugarcane"], horizontal=True,
                    format_func={"Wheat": "Wheat · گندم", "Sugarcane": "Sugarcane · گنا"}.get)
    d = cached("default_inputs", crop)

    c1, c2, c3 = st.columns(3)
    price = c1.number_input("Price you get (Rs per 40 kg) · ریٹ فی من", min_value=0.0,
                            value=d["price_40kg"], step=50.0 if crop == "Wheat" else 10.0,
                            format="%.0f", key=f"p_{crop}", help=f"Starting value: {d['price_source']}.")
    yld = c2.number_input("Yield (maunds per acre) · پیداوار فی ایکڑ", min_value=0.1,
                          value=d["yield_maunds"], step=1.0 if crop == "Wheat" else 10.0, format="%.1f",
                          key=f"y_{crop}", help="Starting value: Toba Tek Singh average, 2023-24.")
    acres = c3.number_input("Acres · ایکڑ", min_value=0.5, value=5.0, step=0.5, format="%.1f", key=f"a_{crop}")

    c4, c5 = st.columns(2)
    land = c4.radio("Land · زمین", ["Rented (theka)", "Own land"], horizontal=True, key=f"l_{crop}")
    own = land == "Own land"
    mkt = c5.number_input("Marketing cost (Rs per 40 kg: transport, commission, bags)",
                          min_value=0.0, value=d["marketing_40kg"], step=5.0, format="%.0f", key=f"m_{crop}")

    c6, c7 = st.columns(2)
    rent_year = c6.number_input("Rent for one year (Rs per acre) · سالانہ ٹھیکہ", min_value=0.0,
                                value=d["rent_year"], step=5000.0, format="%.0f", key=f"r_{crop}", disabled=own,
                                help="Starting value: worked out from the government's 2023-24 Punjab average.")
    share = c7.number_input("Share of the year's rent for this crop (%)", min_value=0, max_value=100,
                            value=round(a.RENT_SHARE[crop] * 100), step=5, key=f"s_{crop}", disabled=own,
                            help="Wheat starts at 50% because a summer crop can pay the other half. "
                                 "Use 100% if you grow nothing else on the field that year.")
    if not own:
        st.caption(f"Rent counted for this crop: **{rs(rent_year * share / 100)} per acre**. Enter the rent you "
                   "really pay: two local tenants reported about Rs 105,000 a year, well above the starting value.")

    with st.expander("Edit other costs per acre · خرچہ (default: Punjab average 2023-24)"):
        st.caption("Change any number to match your farm. Straw/tops value is a negative cost "
                   "because you can sell it. Land rent is set in the box above.")
        base = cached("cost_items", crop)
        items = st.data_editor(base[base.item != "Land rent"], key=f"c_{crop}", hide_index=True,
                               column_config={"item": st.column_config.TextColumn("Cost item", disabled=True),
                                              "rs_per_acre": st.column_config.NumberColumn("Rs per acre", format="%.0f")},
                               use_container_width=True)
        items = a.with_yearly_rent(items.fillna(0), rent_year, share / 100)

    b = a.farm_budget(price, yld, items, mkt, own_land=own, acres=acres)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Profit per acre · منافع", rs(b["profit_acre"]))
    m2.metric(f"Profit on {acres:g} acres", rs(b["profit_total"]))
    m3.metric("Break-even price (per 40 kg)", rs(b["breakeven_price_40kg"]),
              help="The lowest price at which you do not lose money, with your yield and costs.")
    m4.metric("Break-even yield (maunds/acre)", "—" if b["breakeven_yield_maunds"] is None
              else f"{b['breakeven_yield_maunds']:.1f}",
              help="The lowest yield at which you do not lose money, at your price.")

    if b["profit_acre"] < 0:
        st.error(f"At these numbers you lose {rs(-b['profit_acre'])} per acre. "
                 f"You need at least {rs(b['breakeven_price_40kg'])} per 40 kg to cover costs.")
    else:
        st.success(f"Each maund costs you about {rs(b['cost_per_maund'])} to grow; you sell it for "
                   f"{rs(price - mkt)} after marketing.")

    st.subheader("What if things go wrong?")
    cases = {"Your numbers": (price, yld), "Price 20% lower": (price * 0.8, yld),
             "Yield 20% lower": (price, yld * 0.8), "Both 20% lower": (price * 0.8, yld * 0.8),
             "Price 20% higher": (price * 1.2, yld)}
    rows = [{"case": k, "price per 40 kg (Rs)": round(p), "yield (maunds/acre)": round(y, 1),
             "profit per acre (Rs)": round(a.farm_budget(p, y, items, mkt, own)["profit_acre"])}
            for k, (p, y) in cases.items()]
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True,
                 column_config={c: st.column_config.NumberColumn(format="localized")
                                for c in ("price per 40 kg (Rs)", "profit per acre (Rs)")})

    st.subheader("Profit at different prices")
    lo, hi = price * 0.5, price * 1.5
    grid = pd.DataFrame({"price per 40 kg": [lo + (hi - lo) * i / 40 for i in range(41)]})
    for label, is_own in (("Rented land", False), ("Own land", True)):
        grid[label] = [a.farm_budget(p, yld, items, mkt, is_own)["profit_acre"] for p in grid["price per 40 kg"]]
    st.line_chart(grid, x="price per 40 kg", y=["Rented land", "Own land"],
                  y_label="profit per acre (Rs)")
    st.caption("Above zero = profit. The line crosses zero at the break-even price.")

# ============================================================ tab 2: wheat vs sugarcane
with tab_compare:
    st.markdown(
        f"Sugarcane holds the land for about **{a.CANE_MONTHS} months**. Wheat takes about "
        f"**{a.WHEAT_MONTHS} months**, leaving the field free for a summer crop such as rice or maize. "
        "So the fair question is: *is one year of sugarcane worth more than wheat plus a summer crop?*"
    )
    dw, dc = cached("default_inputs", "Wheat"), cached("default_inputs", "Sugarcane")
    c1, c2, c3 = st.columns(3)
    wp = c1.number_input("Wheat price (Rs per 40 kg)", value=dw["price_40kg"], step=50.0, format="%.0f")
    cp = c2.number_input("Sugarcane mill price (Rs per 40 kg)", value=dc["price_40kg"], step=10.0, format="%.0f")
    summer = c3.number_input("Profit from your summer crop after wheat (Rs per acre)",
                             value=0.0, step=5000.0, format="%.0f",
                             help="Rice or maize profit on the same field. No cost data for these crops "
                                  "is published, so enter your own estimate, after paying its half of the rent.")
    c4, c5, c6 = st.columns(3)
    wy = c4.number_input("Wheat yield (maunds/acre)", value=dw["yield_maunds"], step=1.0, format="%.1f")
    cy = c5.number_input("Sugarcane yield (maunds/acre)", value=dc["yield_maunds"], step=10.0, format="%.0f")
    own2 = c6.radio("Land", ["Rented (theka)", "Own land"], key="land_cmp") == "Own land"
    rent2 = st.number_input("Rent for one year (Rs per acre) · سالانہ ٹھیکہ", min_value=0.0, value=None, step=5000.0,
                            format="%.0f", key="rent_cmp", disabled=own2, placeholder="Empty = Punjab averages",
                            help="Wheat is charged half of this and sugarcane all of it. If left empty, the "
                                 "government's 2023-24 averages are used.")

    wi, si = cached("cost_items", "Wheat"), cached("cost_items", "Sugarcane")
    if rent2 is not None:
        wi = a.with_yearly_rent(wi, rent2, a.RENT_SHARE["Wheat"])
        si = a.with_yearly_rent(si, rent2, a.RENT_SHARE["Sugarcane"])
    w = a.farm_budget(wp, wy, wi, dw["marketing_40kg"], own2)
    s = a.farm_budget(cp, cy, si, dc["marketing_40kg"], own2)
    wheat_year = w["profit_acre"] + summer

    k1, k2, k3 = st.columns(3)
    k1.metric("Wheat + summer crop, per acre per year", rs(wheat_year))
    k2.metric("Sugarcane, per acre per year", rs(s["profit_acre"]))
    k3.metric("Summer crop must earn at least", rs(max(s["profit_acre"] - w["profit_acre"], 0)),
              help="How much profit the summer crop needs for wheat + summer crop to match sugarcane.")

    if wheat_year >= s["profit_acre"]:
        st.success("At these numbers, **wheat plus your summer crop** earns more than sugarcane.")
    else:
        st.warning(f"At these numbers **sugarcane** earns more, unless your summer crop makes "
                   f"more than {rs(s['profit_acre'] - w['profit_acre'])} per acre.")

    st.markdown("**Profit per acre for each month the crop is on the land**")
    p1, p2 = st.columns(2)
    p1.metric(f"Wheat ({a.WHEAT_MONTHS} months)", rs(w["profit_acre"] / a.WHEAT_MONTHS))
    p2.metric(f"Sugarcane ({a.CANE_MONTHS} months)", rs(s["profit_acre"] / a.CANE_MONTHS))
    st.caption("Not included: delays in mill payments, the risk that the mill refuses cane, "
               "and the cost of storing wheat. Sugarcane break-even with these numbers: "
               f"{rs(s['breakeven_price_40kg'])} per 40 kg.")
