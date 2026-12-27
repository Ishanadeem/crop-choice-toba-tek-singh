# Can the wheat price be predicted?

Faisalabad wheat, one price per month. Each prediction uses only earlier prices.
Predicted months: Feb 2020 to Nov 2026.

| months ahead | method | tests | average error (Rs/40 kg) | average error (%) | vs no change |
|---|---|---|---|---|---|
| 1 | No change | 81 | 188 | 6.4 | +0% |
| 1 | Same month last year | 81 | 986 | 30.3 | +424% |
| 1 | Linear model | 81 | 222 | 7.3 | +18% |
| 3 | No change | 79 | 413 | 13.9 | +0% |
| 3 | Same month last year | 79 | 994 | 30.2 | +140% |
| 3 | Linear model | 79 | 446 | 15.3 | +8% |
| 6 | No change | 76 | 643 | 20.4 | +0% |
| 6 | Same month last year | 76 | 1020 | 30.6 | +59% |
| 6 | Linear model | 76 | 725 | 23.6 | +13% |

The recorded price was identical to the month before in 32% of the one-month tests. Some of these are probably prices that were not updated, which makes "no change" look better than it really is.
