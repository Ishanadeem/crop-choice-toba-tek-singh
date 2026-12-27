"""Make a one-page Urdu break-even sheet for farmers (HTML + WhatsApp image).

All numbers come from analysis.py, so running this again after updating the
data gives an up-to-date sheet.

    python scripts/make_breakeven_sheet.py
    python scripts/make_breakeven_sheet.py --link https://your-app.streamlit.app

Writes reports/share/wheat_breakeven_urdu.html and, if Microsoft Edge is
installed, reports/share/wheat_breakeven_urdu.png (1080 x 1350, for WhatsApp).
"""
import argparse
import subprocess
from pathlib import Path
from string import Template

import analysis as a

OUT_DIR = a.ROOT / "reports" / "share"
EDGE = [Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")]
URDU_MONTHS = ["جنوری", "فروری", "مارچ", "اپریل", "مئی", "جون",
               "جولائی", "اگست", "ستمبر", "اکتوبر", "نومبر", "دسمبر"]
YIELDS_MAUNDS = [30, 35, 40, 45, 50]


def n(x):
    return f"{x:,.0f}"


def numbers():
    """Everything the sheet shows, calculated from the database."""
    w = a.costs("Wheat")
    y_local = a.local_yield_kg_acre("Wheat")
    rows = []
    for m in YIELDS_MAUNDS:
        rows.append((m, a.breakeven_price("Wheat", m * 40) / 2.5,
                     a.breakeven_price("Wheat", m * 40, own_land=True) / 2.5))
    tts = a.monthly_prices("Wheat")["Toba Tek Singh"].dropna()
    latest_month = tts.index[-1]
    sell = a.selling_month_profit()
    return {
        "local_maunds": y_local / 40,
        "be_rented": a.breakeven_price("Wheat") / 2.5,
        "be_own": a.breakeven_price("Wheat", own_land=True) / 2.5,
        "rows": rows,
        "cost": w.net_cost_rs_acre, "rent": w.land_rent_rs_acre, "marketing": w.marketing_cost_rs_40kg,
        "cost_year": w.year,
        "latest_price": tts.iloc[-1] / 2.5,
        "latest_month": f"{URDU_MONTHS[int(latest_month[5:7]) - 1]} {latest_month[:4]}",
        "apr_profit": sell.loc["2024-04", "profit_rented_Toba Tek Singh"],
        "jun_loss": -sell.loc["2024-06", "profit_rented_Toba Tek Singh"],
        "cane_be": a.cane_breakeven_40kg(),
        "cane_maunds": a.local_yield_kg_acre("Sugarcane") / 40,
    }


PAGE = Template("""<!DOCTYPE html>
<html lang="ur" dir="rtl">
<head>
<meta charset="utf-8">
<title>گندم: کم از کم ریٹ</title>
<style>
  @page { size: A4; margin: 10mm; }
  * { box-sizing: border-box; }
  body { margin: 0; background: #fffdf6; color: #1d1d1d;
         font-family: "Noto Nastaliq Urdu", "Jameel Noori Nastaleeq", "Urdu Typesetting", "Segoe UI", Tahoma, sans-serif; }
  .page { width: 1080px; height: 1350px; padding: 36px 56px; display: flex; flex-direction: column; gap: 16px; }
  h1 { margin: 0; font-size: 52px; color: #7a4f00; line-height: 1.3; }
  .sub { font-size: 28px; color: #555; margin-top: -10px; }
  .big { display: flex; gap: 24px; }
  .card { flex: 1; border-radius: 22px; padding: 22px 26px; color: #fff; }
  .card.rent { background: #b03a2e; }
  .card.own { background: #1e7d4f; }
  .card .label { font-size: 30px; }
  .card .value { font-size: 70px; font-weight: 700; direction: ltr; text-align: right; line-height: 1.15; }
  .card .unit { font-size: 24px; opacity: .9; }
  .note { font-size: 24px; line-height: 1.5; }
  table { width: 100%; border-collapse: collapse; font-size: 27px; }
  th { background: #f1e3c4; font-weight: 600; padding: 6px 10px; }
  td { padding: 5px 10px; text-align: center; border-bottom: 1px solid #e3d6b8; direction: ltr; }
  tr.mark td { background: #fff1c9; font-weight: 700; }
  .box { border: 3px dashed #7a4f00; border-radius: 18px; padding: 12px 24px; font-size: 25px; line-height: 1.6; }
  .row { display: flex; gap: 22px; }
  .row > div { flex: 1; background: #f4f4f4; border-radius: 16px; padding: 14px 20px; font-size: 24px; line-height: 1.6; }
  .foot { margin-top: auto; font-size: 18px; color: #555; line-height: 1.55; }
  b.num { direction: ltr; unicode-bidi: embed; white-space: nowrap; }
</style>
</head>
<body><div class="page">

<h1>گندم: نقصان سے بچنے کا کم از کم ریٹ</h1>
<div class="sub">ٹوبہ ٹیک سنگھ کے کسانوں کے لیے · ایک من (40 کلو) کا ریٹ</div>

<div class="big">
  <div class="card rent"><div class="label">ٹھیکے کی زمین</div>
    <div class="value">Rs $be_rented</div><div class="unit">فی من سے کم پر بیچیں گے تو نقصان</div></div>
  <div class="card own"><div class="label">اپنی زمین</div>
    <div class="value">Rs $be_own</div><div class="unit">فی من سے کم پر بیچیں گے تو نقصان</div></div>
</div>
<div class="note">یہ ریٹ ضلع کی اوسط پیداوار <b class="num">$local_maunds</b> من فی ایکڑ پر ہے۔
پیداوار کم ہو تو کم از کم ریٹ زیادہ ہو جاتا ہے — نیچے اپنی پیداوار دیکھیں:</div>

<table>
  <tr><th>پیداوار (من فی ایکڑ)</th><th>ٹھیکے کی زمین</th><th>اپنی زمین</th></tr>
  $rows
</table>

<div class="row">
  <div><b>2024 کا سبق:</b> ٹھیکے کی زمین پر اپریل میں بیچنے والوں کو تقریباً
    <b class="num">Rs $apr_profit</b> فی ایکڑ منافع ہوا، جون میں بیچنے والوں کو تقریباً
    <b class="num">Rs $jun_loss</b> نقصان۔</div>
  <div><b>آج کا منڈی ریٹ:</b> ٹوبہ ٹیک سنگھ، $latest_month:
    <b class="num">Rs $latest_price</b> فی من۔<br>
    <b>گنا:</b> کم از کم ریٹ تقریباً <b class="num">Rs $cane_be</b> فی من
    (ٹھیکے کی زمین، <b class="num">$cane_maunds</b> من فی ایکڑ)۔</div>
</div>

<div class="box"><b>اپنا حساب خود لگائیں:</b><br>
  فی ایکڑ کل خرچہ ÷ فی ایکڑ پیداوار (من) + فی من منڈی کا خرچہ = آپ کا کم از کم ریٹ<br>
  مثال (ٹھیکے کی زمین، 40 من): <bdi dir="ltr"><b>$cost ÷ 40 + $marketing = $ex_40</b></bdi></div>

<div class="foot">
  خرچہ: حکومتِ پاکستان کا زرعی پالیسی ادارہ (API)، سروے <bdi dir="ltr">$cost_year</bdi>، پنجاب اوسط — فی ایکڑ
  <b class="num">Rs $cost</b>، جس میں گندم کے موسم کا ٹھیکہ <b class="num">Rs $rent</b> اور منڈی خرچہ
  <b class="num">Rs $marketing</b> فی من شامل ہے۔ آپ کا خرچہ مختلف ہو سکتا ہے۔
  منڈی ریٹ: AMIS پنجاب۔<br>
  یہ ایک طالب علم کا منصوبہ ہے، مالی مشورہ نہیں۔ $link
</div>

</div></body></html>
""")


def build(link=""):
    v = numbers()
    rows = "\n  ".join(
        f'<tr{" class=mark" if abs(m - v["local_maunds"]) < 2.5 else ""}>'
        f"<td>{m}</td><td>Rs {n(r)}</td><td>Rs {n(o)}</td></tr>"
        for m, r, o in v["rows"])
    html = PAGE.substitute(
        be_rented=n(v["be_rented"]), be_own=n(v["be_own"]), local_maunds=f"{v['local_maunds']:.0f}",
        rows=rows, apr_profit=n(round(v["apr_profit"], -2)), jun_loss=n(round(v["jun_loss"], -2)),
        latest_month=v["latest_month"], latest_price=n(v["latest_price"]),
        cane_be=n(v["cane_be"]), cane_maunds=n(v["cane_maunds"]),
        ex_40=n(v["cost"] / 40 + v["marketing"]),
        cost=n(v["cost"]), rent=n(v["rent"]), marketing=n(v["marketing"]), cost_year=v["cost_year"],
        link=f"<br>مکمل حساب: <b class='num'>{link}</b>" if link else "")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    page = OUT_DIR / "wheat_breakeven_urdu.html"
    page.write_text(html, encoding="utf-8")
    print("wrote", page)

    edge = next((e for e in EDGE if e.exists()), None)
    if edge is None:
        print("Microsoft Edge not found: open the HTML file and take a screenshot instead.")
        return
    png = OUT_DIR / "wheat_breakeven_urdu.png"
    subprocess.run([str(edge), "--headless", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", "--window-size=1080,1350",
                    f"--screenshot={png}", page.as_uri()], check=True, capture_output=True, timeout=60)
    print("wrote", png)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--link", default="", help="dashboard address, once it is online")
    build(parser.parse_args().link)
