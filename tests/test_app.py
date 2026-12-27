"""Run every dashboard page without a browser and check for errors and key numbers.

    python tests/test_app.py
"""
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py")
PAGES = ["views/overview.py", "views/calculator.py", "views/trends.py",
         "views/prices.py", "views/about.py"]
failures = []


def run_page(page):
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    if page != PAGES[0]:
        at.switch_page(page)
        at.run()
    return at


def expect(ok, message):
    print(("PASS " if ok else "FAIL ") + message)
    if not ok:
        failures.append(message)


for page in PAGES:
    at = run_page(page)
    expect(not at.exception, f"{page} runs without errors {[e.value for e in at.exception]}")

# Calculator: default wheat numbers and the own-land switch.
at = run_page("views/calculator.py")
profit = at.metric[0].value
expect(profit.startswith("Rs "), f"calculator shows a wheat profit ({profit})")
at.radio(key="l_Wheat").set_value("Own land").run()
own = at.metric[0].value
gain = int(own.replace("Rs ", "").replace(",", "")) - int(profit.replace("Rs ", "").replace(",", ""))
expect(gain == 35000, f"own land adds back the Rs 35,000 wheat land rent (got {gain:,})")

# Sugarcane at Rs 400 and 740 maunds: break-even should be about Rs 288.
at.radio[0].set_value("Sugarcane").run()
expect(at.metric[2].value == "Rs 288", f"sugarcane break-even is Rs 288 ({at.metric[2].value})")

# Yearly rent: wheat pays half of it by default, sugarcane all of it.
def rupees(text):
    return int(text.replace("Rs ", "").replace(",", ""))


at = run_page("views/calculator.py")
before, wheat0, cane0 = (rupees(at.metric[i].value) for i in (0, 4, 5))
at.number_input(key="r_Wheat").set_value(105000.0).run()
drop = before - rupees(at.metric[0].value)
expect(drop == 17500, f"rent of 105,000 a year costs wheat 17,500 more (got {drop:,})")
at.number_input(key="s_Wheat").set_value(100).run()
drop = before - rupees(at.metric[0].value)
expect(drop == 70000, f"charging the full year's rent costs wheat 70,000 more (got {drop:,})")
at.radio(key="l_Wheat").set_value("Own land").run()
expect(rupees(at.metric[0].value) == before + 35000, "rent is ignored on own land")
at.number_input(key="rent_cmp").set_value(105000.0).run()
drops = wheat0 - rupees(at.metric[4].value), cane0 - rupees(at.metric[5].value)
expect(drops == (17500, 45417), f"comparison charges wheat half and sugarcane all of the rent {drops}")
expect(not at.exception, "calculator runs without errors after rent changes")

# Prices page with every crop and the inflation switch on.
at = run_page("views/prices.py")
for crop in ("Maize", "Paddy (Basmati)"):
    at.selectbox[0].set_value(crop).run()
    expect(not at.exception, f"prices page works for {crop}")
at.toggle[0].set_value(True).run()
expect(not at.exception, "prices page works with inflation adjustment")

print(f"\n{len(failures)} failures")
sys.exit(1 if failures else 0)
