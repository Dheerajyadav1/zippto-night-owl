# Operating contribution | INR | 28 Sep to 22 Nov 2026

## Observed
|                      |           Day |         Night |
|:---------------------|--------------:|--------------:|
| orders               |   144383.0000 |    29343.0000 |
| on_time_orders       |    96136.0000 |    23566.0000 |
| within_ten           |    96136.0000 |     8319.0000 |
| minutes_sum          |  1317054.0000 |   367210.0000 |
| nights               |        0.0000 |      896.0000 |
| gmv                  | 83063651.1800 | 13940154.2600 |
| refund               |  1503782.7500 |   378998.2800 |
| discount             |  1693106.8200 |   318078.9400 |
| fee                  |  2165745.0000 |   339725.0000 |
| revenue              | 20067264.7592 |  3336581.5704 |
| rider                |  5026270.0000 |  1701894.0000 |
| packaging            |  1010681.0000 |   205401.0000 |
| variable_cm          | 14030313.7592 |  1429286.5704 |
| fixed_cost           |        0.0000 |  2060800.0000 |
| net_gmv              | 81559868.4300 | 13561155.9800 |
| cm                   | 14030313.7592 |  -631513.4296 |
| cm_order             |       97.1743 |      -21.5218 |
| aov                  |      575.3008 |      475.0760 |
| on_time_pct          |       66.5840 |       80.3122 |
| ten_min_pct          |       66.5840 |       28.3509 |
| mean_minutes         |        9.1219 |       12.5144 |
| refund_pct           |        1.8104 |        2.7188 |
| variable_order       |       97.1743 |       48.7096 |
| break_even_orders    |      n/a      |    42308.0000 |
| orders_per_night     |      n/a      |       32.7489 |
| break_even_per_night |      n/a      |       47.2186 |

The cost sheet defines revenue as 0.22 x (GMV less recorded discount) plus the fee collected. A promo label adds no extra charge. Rider rates use the original local hour. Packaging applies once per delivery. Net GMV and refund rates use original-order attribution. The sheet gives no rule for returned inventory, fees, recoveries or promo funding. Applying its literal formula to delivered baskets yields INR -21.52 at night. If each refunded rupee instead reverses 22 paise of goods margin, this falls to INR -24.36. Neither scenario includes overhead or unspecified costs.

All 896 enabled store-nights cost INR 2,060,800.00, including 0 idle. Active costs follow orders on that store-date with the final fractional units distributed by order ID. Empty nights remain in the original store, city and week, split equally across four hours and two arms. Hour and arm shares are allocations, not savings from closing an hour or withdrawing a waiver. Effective nights in filtered views equal fixed cost divided by the nightly tariff.

## City economics
| city      |   orders |   variable_cm |   fixed_cost |         cm |   cm_order |   orders_per_night |   break_even_per_night |
|:----------|---------:|--------------:|-------------:|-----------:|-----------:|-------------------:|-----------------------:|
| Hyderabad |     5061 |     251303.83 |    515200.00 | -263896.17 |     -52.14 |              22.59 |                  46.32 |
| Gurugram  |     5239 |     249820.05 |    515200.00 | -265379.95 |     -50.65 |              23.39 |                  48.23 |
| Mumbai    |     8973 |     430778.42 |    515200.00 |  -84421.58 |      -9.41 |              40.06 |                  47.91 |
| Bengaluru |    10070 |     497384.28 |    515200.00 |  -17815.72 |      -1.77 |              44.96 |                  46.57 |

## Stores ranked by contribution per order, lowest first
| city      | store_id   |   orders |   variable_cm |   fixed_cost |        cm |   cm_order |   orders_per_night |   break_even_per_night |
|:----------|:-----------|---------:|--------------:|-------------:|----------:|-----------:|-------------------:|-----------------------:|
| Hyderabad | SHYD02     |     1240 |      61779.42 |    128800.00 | -67020.58 |     -54.05 |              22.14 |                  46.16 |
| Hyderabad | SHYD00     |     1260 |      60986.51 |    128800.00 | -67813.49 |     -53.82 |              22.50 |                  47.52 |
| Gurugram  | SGUR00     |     1269 |      61383.37 |    128800.00 | -67416.63 |     -53.13 |              22.66 |                  47.55 |
| Hyderabad | SHYD01     |     1263 |      62729.85 |    128800.00 | -66070.15 |     -52.31 |              22.55 |                  46.31 |
| Gurugram  | SGUR01     |     1340 |      61363.18 |    128800.00 | -67436.82 |     -50.33 |              23.93 |                  50.23 |
| Gurugram  | SGUR03     |     1322 |      62508.34 |    128800.00 | -66291.66 |     -50.14 |              23.61 |                  48.64 |
| Gurugram  | SGUR02     |     1308 |      64565.16 |    128800.00 | -64234.84 |     -49.11 |              23.36 |                  46.59 |
| Hyderabad | SHYD03     |     1298 |      65808.05 |    128800.00 | -62991.95 |     -48.53 |              23.18 |                  45.37 |
| Mumbai    | SMUM03     |     2245 |     102739.10 |    128800.00 | -26060.90 |     -11.61 |              40.09 |                  50.26 |
| Mumbai    | SMUM00     |     2169 |     106967.30 |    128800.00 | -21832.70 |     -10.07 |              38.73 |                  46.64 |
| Mumbai    | SMUM01     |     2248 |     106810.26 |    128800.00 | -21989.74 |      -9.78 |              40.14 |                  48.41 |
| Mumbai    | SMUM02     |     2311 |     114261.75 |    128800.00 | -14538.25 |      -6.29 |              41.27 |                  46.52 |
| Bengaluru | SBEN02     |     2494 |     121944.40 |    128800.00 |  -6855.60 |      -2.75 |              44.54 |                  47.04 |
| Bengaluru | SBEN00     |     2517 |     122847.38 |    128800.00 |  -5952.62 |      -2.36 |              44.95 |                  47.12 |
| Bengaluru | SBEN03     |     2471 |     123155.88 |    128800.00 |  -5644.12 |      -2.28 |              44.12 |                  46.15 |
| Bengaluru | SBEN01     |     2588 |     129436.62 |    128800.00 |    636.62 |       0.25 |              46.21 |                  45.99 |

## Scenarios, not predictions
At constant basket, fee mix and unit variable cost, contribution turns nonnegative at 42,308 orders across this calendar, or 47.22 per store-night on average. A nonpositive variable margin has no finite positive break-even with fixed costs. Avoid interpreting allocated subgroup thresholds as operating commitments. The grid shows INR contribution. Rows change demand, columns change fixed cost, both in percent.

|   demand_change_pct |        -20 |        -10 |          0 |          10 |          20 |
|--------------------:|-----------:|-----------:|-----------:|------------:|------------:|
|                 -20 | -505210.74 | -711290.74 | -917370.74 | -1123450.74 | -1329530.74 |
|                   0 | -219353.43 | -425433.43 | -631513.43 |  -837593.43 | -1043673.43 |
|                  20 |   66503.88 | -139576.12 | -345656.12 |  -551736.12 |  -757816.12 |
|                  40 |  352361.20 |  146281.20 |  -59798.80 |  -265878.80 |  -471958.80 |
|                  60 |  638218.51 |  432138.51 |  226058.51 |    19978.51 |  -186101.49 |
