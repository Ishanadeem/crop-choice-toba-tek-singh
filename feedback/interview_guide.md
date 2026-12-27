# Stage 4: Feedback from real users — interview guide

## Why this stage matters

The dashboard uses **Punjab-average** costs and **district-average** yields. Talking to
people who farm in Toba Tek Singh does two things:

1. **Checks the numbers.** Are the default yield, costs, rent and prices close to what
   farmers really see?
2. **Checks the tool.** Can a farmer actually use the calculator, and does the answer
   make sense to them?

The dashboard is then changed based on what is learned, and each change is written down.

**Status:** five people have answered questions about their own numbers (part C). Nobody has tried the calculator yet (part D).

## Who to talk to

Aim for **5 to 8 people**. A mix is better than many of one kind:

| Who | How many | Why |
|---|---|---|
| Farmers who own their land | 2–3 | Profit without rent |
| Farmers who rent land (theka) | 2–3 | Rent is the cost that decides profit |
| A commission agent (arhti) or grain dealer | 1 | Prices, selling months, marketing costs |
| An agriculture officer, teacher or agriculture student | 1 | Checks the method |

Family members, neighbours and teachers who farm are fine. Include at least one
sugarcane grower if you can.

## Doing it from home (no visits needed)

Everything here works by phone call or WhatsApp:

1. Ask family, neighbours or classmates to put you in touch with people who farm.
2. Call them, or send the introduction and questions B and C as a voice note.
3. For the tasks in part D, share the dashboard link once it is online. Before that,
   send the Urdu sheet (`reports/share/wheat_breakeven_urdu.png`) and ask: "What is
   the lowest price for your yield?" Leave T1 and T3 empty in the log.
4. Ask the ratings and opinion questions in the same call.

The report must say that the interviews were done by phone or WhatsApp.

## Ethics: rules for every interview

- Explain it is a **student project** and the tool is **not financial advice**.
- Ask for permission before starting. Stop if they want to stop.
- **Do not write names, phone numbers or village names.** Use codes: P1, P2, P3...
- Do not record audio unless they clearly agree.
- Do not tell anyone what another person earned.
- In the report, describe people only by role ("a tenant farmer growing 12 acres").

## What to bring

- [ ] Laptop with the dashboard running (`streamlit run app/streamlit_app.py`).
      If you have already published it online (Stage 5), a phone link works too.
- [ ] Printed answer sheets (`feedback/answer_sheet.html` → open in a browser → Print),
      one per person
- [ ] Pen
- [ ] Charged battery. Rural internet is not needed if you run the dashboard on the laptop.

## The session (about 25 minutes)

| Part | Time | What you do |
|---|---|---|
| A. Introduction and permission | 2 min | Read the introduction below |
| B. About their farm | 3 min | Questions B1–B3 |
| C. Check the numbers | 7 min | Questions C1–C6 (before showing the tool) |
| D. Try the calculator | 8 min | Tasks T1–T3 — watch, do not help unless they are stuck |
| E. Ratings and opinions | 5 min | Questions R1–R4 and O1–O4 |

Ask part C **before** showing the dashboard, so their answers are not influenced by
the default numbers on the screen.

### A. Introduction (read this aloud)

> Assalam-o-alaikum. My name is ____. I am a student and I am making a computer
> program for farmers in Toba Tek Singh that calculates profit on wheat and sugarcane.
> I would like to talk to you for about 20 minutes to find out whether it is useful.
> I will not write down your name or phone number. You can skip any question and stop
> at any time. This is a student project, not advice. Shall we start?

> السلام علیکم۔ میرا نام ____ ہے۔ میں ایک طالب علم ہوں اور ٹوبہ ٹیک سنگھ کے کسانوں کے
> لیے ایک کمپیوٹر پروگرام بنا رہا/رہی ہوں جو گندم اور گنے کے منافع کا حساب لگاتا ہے۔ میں
> آپ سے تقریباً بیس منٹ بات کرنا چاہتا/چاہتی ہوں تاکہ پتہ چلے کہ یہ آپ کے کام کا ہے یا نہیں۔
> میں آپ کا نام یا فون نمبر نہیں لکھوں گا/گی۔ آپ کسی سوال کا جواب نہ دینا چاہیں تو کوئی
> بات نہیں، اور جب چاہیں بات روک سکتے ہیں۔ یہ ایک طالب علم کا منصوبہ ہے، کوئی مشورہ نہیں۔
> کیا ہم شروع کریں؟

### B. About their farm

| # | English | اردو |
|---|---|---|
| B1 | Which crops do you grow? | آپ کون سی فصلیں اگاتے ہیں؟ |
| B2 | How many acres do you farm? | آپ کتنے ایکڑ پر کاشت کرتے ہیں؟ |
| B3 | Is the land your own or rented? If rented, what is the yearly rent (theka) per acre? | زمین اپنی ہے یا ٹھیکے پر؟ ٹھیکہ ہو تو سالانہ فی ایکڑ کتنا؟ |

### C. Check the numbers (before showing the tool)

| # | English | اردو | Dashboard default |
|---|---|---|---|
| C1 | What was your last wheat yield, in maunds per acre? | پچھلی گندم کی فی ایکڑ پیداوار کتنے من تھی؟ | 38.4 maunds |
| C2 | What does wheat cost you per acre, **without rent**? (seed, fertilizer, water, harvesting...) | ٹھیکے کے علاوہ گندم پر فی ایکڑ کل خرچہ کتنا آتا ہے؟ (بیج، کھاد، پانی، کٹائی وغیرہ) | Rs 65,859 |
| C3 | In 2024, in which month and at what price did you sell your wheat? Why then? | 2024 میں گندم کس مہینے میں اور کس ریٹ پر بیچی؟ اسی وقت کیوں بیچی؟ | Apr 2024: Rs 3,640 / 40 kg (Toba Tek Singh market) |
| C4 | What does it cost per maund to take wheat to market? (transport, commission, bags) | منڈی تک لے جانے کا فی من خرچہ کتنا آتا ہے؟ (کرایہ، آڑھت، بوریاں) | Rs 50 |
| C5 | Sugarcane growers: what price per maund did the mill pay, and how late was the payment? | گنا: مل نے فی من کتنا ریٹ دیا، اور ادائیگی میں کتنی دیر لگی؟ | Rs 400; delay not included |
| C6 | After wheat, which summer crop do you grow, and what profit per acre does it leave? | گندم کے بعد گرمیوں میں کون سی فصل لگاتے ہیں، اور اس سے فی ایکڑ کتنا بچتا ہے؟ | Not known — user enters it |

C6 matters: the "Wheat or sugarcane?" comparison needs the summer-crop profit, and
no published data gives it.

### D. Try the calculator

Open the **Profit calculator**. Read each task, then **watch without helping**. Note
where they hesitate. Help only if they are stuck for about a minute, and write down
that you helped.

| # | Task (English) | اردو | Success looks like |
|---|---|---|---|
| T1 | Enter your own price and yield. What is your profit per acre? | اپنا ریٹ اور پیداوار ڈال کر بتائیں کہ فی ایکڑ کتنا منافع ہوا۔ | Reads the "Profit per acre" number |
| T2 | What is the lowest price at which you would not lose money? | کم از کم کس ریٹ پر آپ کا نقصان نہیں ہوگا؟ | Finds "Break-even price" |
| T3 | On your land, is wheat plus your summer crop better than sugarcane? | اپنی زمین پر گندم اور گرمیوں کی فصل بہتر ہے یا گنا؟ | Uses the "Wheat or sugarcane?" tab |

Record each task as **done** (alone), **help** (needed help) or **failed**.

### E. Ratings and opinions

Ratings are 1 to 5: 1 = not at all (بالکل نہیں), 5 = very much (بہت زیادہ).

| # | English | اردو |
|---|---|---|
| R1 | How easy was it to understand? | سمجھنا کتنا آسان تھا؟ |
| R2 | How close to reality were the numbers? | نمبر حقیقت کے کتنے قریب لگے؟ |
| R3 | Would you use it before deciding what to plant or when to sell? | کیا آپ فصل یا بیچنے کا وقت طے کرنے سے پہلے اسے استعمال کریں گے؟ |
| R4 | Would you show it to another farmer? | کیا آپ یہ کسی دوسرے کسان کو دکھائیں گے؟ |
| O1 | What was confusing? | کون سی بات سمجھ نہیں آئی؟ |
| O2 | What is missing? | اس میں اور کیا ہونا چاہیے؟ |
| O3 | Phone or computer? Urdu, English or Punjabi? | موبائل یا کمپیوٹر؟ اردو، انگریزی یا پنجابی؟ |
| O4 | Is there a cost this calculation leaves out? | کوئی ایسا خرچہ جو اس حساب میں شامل نہیں؟ |

Thank them. If they ask for advice, say the tool is for learning and they should
check with the agriculture department or people they trust.

### F. Leave the break-even sheet

Offer the one-page Urdu sheet (`reports/share/wheat_breakeven_urdu.png`): print it,
or send it on WhatsApp if they give you the number themselves. Do not write the
number on the answer sheet or in the log.

About 2–4 weeks later, ask once (in person, or by a short message if they agreed):
*"Did you look at the sheet again, or show it to anyone?"*
(*"کیا آپ نے وہ صفحہ دوبارہ دیکھا یا کسی کو دکھایا؟"*). Record the answer in the
`used_sheet_later` column. Honest "no" answers are useful too.

## After each interview

Within the same day, type the answer sheet into `feedback/feedback_log.csv`
(one row per person; see the column guide below). Keep the paper sheets private.

## After all interviews

1. Run `python scripts/summarize_feedback.py`. It writes `reports/feedback_summary.md`:
   task success, average ratings, and how farmers' numbers compare with the dashboard
   defaults.
2. Decide what to change. Typical examples: a confusing label, a default that is
   clearly wrong, a missing cost.
3. Make the changes, and fill in the **changes_made** column, e.g.
   "P3 could not find break-even → moved it next to profit".
4. Report who was asked, what they said, what changed, and what could not be changed and why.

## Column guide for `feedback_log.csv`

| Column | What to enter |
|---|---|
| participant | P1, P2... (never a name) |
| date | 2026-12-15 |
| role | owner farmer, tenant farmer, arhti, expert, other |
| crops | e.g. wheat; rice; sugarcane |
| acres | number |
| land | own, rented, both |
| rent_rs_acre_year | yearly theka per acre, if rented |
| wheat_yield_maunds | C1 |
| wheat_cost_no_rent_rs_acre | C2 |
| wheat_sale_month_2024 | C3, e.g. 2024-05 |
| wheat_price_2024_rs_40kg | C3 |
| marketing_rs_40kg | C4 |
| cane_price_rs_40kg | C5 |
| cane_payment_delay_months | C5 |
| summer_crop | C6, e.g. rice |
| summer_profit_rs_acre | C6 |
| t1_profit / t2_breakeven / t3_compare | done, help or failed |
| r1_easy / r2_realistic / r3_would_use / r4_would_share | 1 to 5 |
| device / language | O3 |
| confusing | O1 |
| missing | O2 and O4 |
| quote | One short sentence they said (no names) |
| got_sheet | yes or no |
| used_sheet_later | looked again, forwarded, no, or empty if not asked yet |
| changes_made | What you changed because of this person's feedback |

Leave a cell empty if the person did not answer. Do not write "NA" or "0".
