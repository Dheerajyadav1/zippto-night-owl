# The waiver buys orders at a cost

The offer raises night frequency by 14.85% but reduces night variable contribution by INR 12.48 per assigned user (95% interval -14.16 to -10.80). Across all hours the estimated contribution change is INR -7.47 (-13.77 to -1.16). Treat offsetting daytime effects as uncertain. Do not scale the blanket waiver.

## Why the fee waiver falls short
The free arm earned INR 16.25 less in fees per assigned user. Goods margin after rider and packaging charges increased by INR 3.78, leaving a net change of INR -12.48. At the observed free-order contribution, the offer needs 1.082 night orders per assignment to match control, compared with 0.747 observed. That implies 66.37% lift over control. This threshold compares pricing strategies before fixed expenses. It assumes the same contribution on each additional order.

## Integrity and balance
The customer and assignment keys match exactly. No missing or duplicate assignments. Control has 20,902 users, free delivery 21,098. There are 4,420 with no deliveries after launch and 33,032 with no night delivery. All stay in the denominator. The hypothesized equal split gives chi-square 0.915, p=0.3389. City composition p=0.4925. Observed night fee exceptions to INR 25 control / 0 free are 0. Delivery records cannot verify whether nonbuyers saw the offer.

| feature    |    control |   free_delivery |      smd |
|:-----------|-----------:|----------------:|---------:|
| pre_orders |    3.41412 |         3.40757 | -0.00215 |
| pre_gmv    | 1972.91063 |      1961.77944 | -0.00607 |
| tenure     |  256.56880 |       253.61717 | -0.02555 |
| Bengaluru  |    0.34059 |         0.34387 |  0.00692 |
| Gurugram   |    0.18171 |         0.17675 | -0.01293 |
| Hyderabad  |    0.17850 |         0.17665 | -0.00484 |
| Mumbai     |    0.29921 |         0.30273 |  0.00768 |

SMD divides the arm difference by the root mean of the two sample variances. Tenure measures days from signup to launch. A small imbalance can occur by chance. Check absolute magnitude alongside the assignment test.

## Intention to treat
Each mean covers the full eight weeks per assigned user. Conversion and repeat mean at least one and at least two night orders, in percent of all assignments. Differences use free minus control. Percentage differences are in points. Lift uses positive control means only. AOV is total night GMV over night deliveries and can reflect changes in buyer mix. All financial figures are INR.

| metric             |     control |   free_delivery |   difference |   lift_pct |         low |        high |            p | method         |
|:-------------------|------------:|----------------:|-------------:|-----------:|------------:|------------:|-------------:|:---------------|
| conversion_pct     |   21.175    |       21.5281   |    0.3531    |   1.66753  |  -0.430705  |   1.1369    | 0.377279     | proportion z   |
| night_orders       |    0.650129 |        0.746706 |    0.0965767 |  14.855    |   0.06696   |   0.126193  | 1.66098e-10  | Welch          |
| repeat_pct         |   17.6299   |       18.9686   |    1.33873   |   7.59353  |   0.599306  |   2.07816   | 0.000388879  | proportion z   |
| night_gmv          |  308.514    |      355.085    |   46.5714    |  15.0954   |  32.0306    |  61.1122    | 3.47328e-10  | Welch          |
| night_cm           |   40.2984   |       27.8211   |  -12.4774    | -30.9625   | -14.1554    | -10.7993    | 5.50278e-48  | Welch          |
| allocated_night_cm |   -5.40577  |      -24.5768   |  -19.1711    | n/a        | -20.5       | -17.8421    | 4.88092e-174 | Welch          |
| all_orders         |    4.07143  |        4.20064  |    0.129207  |   3.17349  |   0.0635284 |   0.194885  | 0.000115484  | Welch          |
| all_gmv            | 2272.46     |     2346.43     |   73.9667    |   3.25492  |  35.9851    | 111.948     | 0.000135269  | Welch          |
| all_cm             |  371.836    |      364.371    |   -7.46503   |  -2.00762  | -13.7721    |  -1.15795   | 0.0203525    | Welch          |
| allocated_all_cm   |  326.131    |      311.973    |  -14.1587    |  -4.34141  | -20.3886    |  -7.92885   | 8.4277e-06   | Welch          |
| day_orders         |    3.4213   |        3.45393  |    0.0326299 |   0.953728 |  -0.0259775 |   0.0912373 | 0.27517      | Welch          |
| day_cm             |  331.537    |      336.55     |    5.01236   |   1.51185  |  -1.06873   |  11.0934    | 0.106199     | Welch          |
| night_aov          |  474.543    |      475.536    |    0.993219  |   0.2093   |  -4.13376   |   6.28905   | 0.708398     | user bootstrap |

Two-sided 95% intervals cover absolute differences. Conversion and repeat use pooled two-proportion z tests with unpooled Wald intervals. User means use Welch tests. AOV uses 2,500 independent within-arm user resamples including zeros, percentile intervals and a normal test with bootstrap standard error (seed 92826). Absolute changes are the business effect sizes. Frequency and variable night contribution are the main decision measures. Other tests are exploratory, without multiplicity adjustment. These priorities were selected retrospectively.

Shared active costs follow order shares. Idle cost is halved across arms then divided by assignments. Allocated outcomes are accounting comparisons conditional on that split. Their nominal intervals ignore allocation dependence. Variable contribution measures incremental pricing economics at unchanged capacity. A fee experiment cannot identify the effect of opening stores or lifetime value. City congestion and spillovers may link users.

## Novelty
Volume lift moves from 36.6% in week one to -0.03% in week eight. The change in the weekly treatment gap is -0.0119 orders per user (95% interval -0.0159 to -0.0079). This is consistent with fading novelty. Seasonality or changing participation could also affect the pattern.

| period           | metric     |   control |   free_delivery |   difference |   lift_pct |         low |       high |          p | method       |
|:-----------------|:-----------|----------:|----------------:|-------------:|-----------:|------------:|-----------:|-----------:|:-------------|
| 1                | orders     | 0.07937   |        0.1084   |   0.029029   |  36.573    |  0.022236   |  0.035821  | 5.6076e-17 | Welch        |
| 1                | margin     | 4.7378    |        3.9701   |  -0.76771    | -16.204    | -1.2037     | -0.33174   | 0.00055816 | Welch        |
| 1                | conversion | 6.6118    |        8.5743   |   1.9625     |  29.681    |  1.4563     |  2.4686    | 3.2121e-14 | proportion z |
| 2                | orders     | 0.078892  |        0.10034  |   0.021449   |  27.188    |  0.014909   |  0.02799   | 1.3071e-10 | Welch        |
| 2                | margin     | 5.0124    |        3.8356   |  -1.1767     | -23.476    | -1.6138     | -0.73959   | 1.3245e-07 | Welch        |
| 2                | conversion | 6.7458    |        8.143    |   1.3972     |  20.712    |  0.89538    |  1.899     | 4.9506e-08 | proportion z |
| 3                | orders     | 0.085111  |        0.095364 |   0.010253   |  12.047    |  0.0036518  |  0.016854  | 0.0023335  | Welch        |
| 3                | margin     | 5.2624    |        3.5068   |  -1.7555     | -33.36     | -2.186      | -1.3251    | 1.3507e-15 | Welch        |
| 3                | conversion | 7.0854    |        7.669    |   0.58353    |   8.2356   |  0.083608   |  1.0834    | 0.022183   | proportion z |
| 4                | orders     | 0.079035  |        0.090435 |   0.0114     |  14.423    |  0.005114   |  0.017685  | 0.00037884 | Welch        |
| 4                | margin     | 4.8671    |        3.3681   |  -1.499      | -30.798    | -1.9162     | -1.0817    | 1.9318e-12 | Welch        |
| 4                | conversion | 6.7458    |        7.4841   |   0.73836    |  10.945    |  0.24674    |  1.23      | 0.0032535  | proportion z |
| 5                | orders     | 0.080136  |        0.088302 |   0.0081663  |  10.191    |  0.0018535  |  0.014479  | 0.011233   | Welch        |
| 5                | margin     | 4.9641    |        3.3137   |  -1.6504     | -33.247    | -2.0764     | -1.2243    | 3.2041e-14 | Welch        |
| 5                | conversion | 6.784     |        7.3135   |   0.52945    |   7.8043   |  0.039915   |  1.019     | 0.034064   | proportion z |
| 6                | orders     | 0.081475  |        0.091667 |   0.010192   |  12.509    |  0.0038111  |  0.016573  | 0.0017452  | Welch        |
| 6                | margin     | 5.0972    |        3.4703   |  -1.6269     | -31.918    | -2.0578     | -1.196     | 1.3896e-13 | Welch        |
| 6                | conversion | 6.8893    |        7.541    |   0.65171    |   9.4597   |  0.15689    |  1.1465    | 0.0098599  | proportion z |
| 7                | orders     | 0.081858  |        0.08797  |   0.0061122  |   7.4668   | -0.00030566 |  0.01253   | 0.061954   | Welch        |
| 7                | margin     | 5.049     |        3.2176   |  -1.8314     | -36.272    | -2.2547     | -1.4081    | 2.3284e-17 | Welch        |
| 7                | conversion | 6.7697    |        7.1903   |   0.42057    |   6.2125   | -0.06677    |  0.90791   | 0.090808   | proportion z |
| 8                | orders     | 0.08425   |        0.084226 |  -2.4318e-05 |  -0.028864 | -0.0063167  |  0.0062681 | 0.99396    | Welch        |
| 8                | margin     | 5.3086    |        3.1387   |  -2.1698     | -40.874    | -2.5949     | -1.7447    | 1.5474e-23 | Welch        |
| 8                | conversion | 7.1668    |        6.9248   |  -0.24195    |  -3.376    | -0.73147    |  0.24757   | 0.33264    | proportion z |
| early            | orders     | 0.080602  |        0.098635 |   0.018033   | n/a        |  0.013728   |  0.022337  | 2.2506e-16 | Welch        |
| early            | margin     | 4.9699    |        3.6702   |  -1.2997     | n/a        | -1.5545     | -1.045     | 1.6396e-23 | Welch        |
| early            | conversion | 6.7972    |        7.9676   |   1.1704     | n/a        |  0.83151    |  1.5093    | 1.3096e-11 | Welch        |
| late             | orders     | 0.08193   |        0.088042 |   0.0061116  | n/a        |  0.002      |  0.010223  | 0.0035769  | Welch        |
| late             | margin     | 5.1047    |        3.2851   |  -1.8196     | n/a        | -2.0717     | -1.5676    | 2.4174e-45 | Welch        |
| late             | conversion | 6.9024    |        7.2424   |   0.33994    | n/a        |  0.011731   |  0.66816   | 0.042355   | Welch        |
| late minus early | orders     | 0.0013276 |       -0.010593 |  -0.011921   | n/a        | -0.015926   | -0.0079156 | 5.4684e-09 | Welch        |
| late minus early | margin     | 0.13479   |       -0.38511  |  -0.51989    | n/a        | -0.80429    | -0.23549   | 0.00034007 | Welch        |
| late minus early | conversion | 0.10525   |       -0.72519  |  -0.83044    | n/a        | -1.1298     | -0.53104   | 5.4642e-08 | Welch        |

Early and late average four weekly outcomes per person, including zero weeks. The final contrast compares each person's late-minus-early change across arms. Conversion uses weekly percent. Relative lift is omitted on these contrasts. See [weekly results](experiment_weekly.csv).
