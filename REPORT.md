# Zippto Night Owl — Analysis Report

**Project:** Data Analyst (Gen AI), Round 2  
**Analysis stack:** Python, pandas, NumPy, SciPy, statsmodels, Matplotlib  
**Launch cutoff:** 28 September 2026, 00:00 IST  
**Night definition:** 00:00–03:59 IST (`[00:00, 04:00)`)  
**Population:** cleaned, unique, non-test delivered orders; refunds are linked to original orders.

## Executive conclusion

Night delivery is delivering a service-quality advantage but is not currently profitable on a fully loaded basis. Night orders account for **16.89%** of launch-period delivered orders and have **80.31% on-time delivery**, versus **66.58%** during the day. However, fully loaded contribution margin is **−₹24.36 per night order**, compared with **+₹94.88 per day order**.

The free-delivery treatment raises night-order frequency by **14.85% per assigned user**, but does not produce a statistically significant improvement in conversion or AOV. It also makes contribution margin per assigned user **₹19.43 worse** than control. The frequency lift fades from **36.57% in week 1 to approximately zero in week 8**.

**Recommendation:** retain the night service only while redesigning economics; do not scale blanket free delivery. Test a delivery fee or basket threshold, and prioritize city/store-level operating improvements.

## 1. The 12 required business questions

|   Q | Business question                                                      | Answer                                                                                                             | Pandas query                                                                                                       |
|----:|:-----------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------|
|   1 | How many delivered orders are there after cleaning (all 16 weeks)?     | 316,981                                                                                                            | len(delivered)                                                                                                     |
|   2 | Net GMV by city since launch, ranked.                                  | 1. Bengaluru: ₹32,123,771.74; 2. Mumbai: ₹29,164,027.49; 3. Gurugram: ₹17,017,372.66; 4. Hyderabad: ₹16,815,852.52 | since.groupby("city_clean")["net_gmv"].sum().sort_values(ascending=False)                                          |
|   3 | Share of orders since launch that are night orders (%).                | 16.89%                                                                                                             | since["is_night"].mean() * 100                                                                                     |
|   4 | Average order value (GMV) of night and day orders since launch.        | Night ₹475.08; Day ₹575.30                                                                                         | since.groupby("period")["gmv"].mean()                                                                              |
|   5 | On-time % for night and day orders since launch.                       | Night 80.31%; Day 66.58%                                                                                           | since.assign(on_time=since.delivered_minutes <= since.promised_minutes).groupby("period")["on_time"].mean() * 100  |
|   6 | Contribution margin per order for night and day orders since launch.   | Night ₹-24.36; Day ₹94.88                                                                                          | (since.groupby("period")["variable_cm"].sum() - pd.Series({"Night": total_fixed_store_cost, "Day": 0.0})) / since.groupby("period").size() |
|   7 | Which city has the most negative contribution margin per night order?  | Hyderabad: ₹-54.67 per night order                                                                                 | night_city["contribution_margin_per_night_order"].idxmin()                                                         |
|   8 | Night repeat rate: of night customers, what % placed 2 or more orders? | 85.72% (7,687 of 8,968 customers)                                                                                  | night_orders.groupby("customer_id")["order_id"].nunique().ge(2).mean() * 100                                       |
|   9 | Refund rate (refunded GMV as % of GMV) for night and day orders.       | Night 2.72%; Day 1.81%                                                                                             | (-since.groupby("period")["refund_gmv"].sum() / since.groupby("period")["gmv"].sum()) * 100                        |
|  10 | How many duplicate order rows did you remove?                          | 3,702                                                                                                              | orders.duplicated("order_id", keep="first").sum()                                                                  |
|  11 | How many raw rows have timestamps in UTC?                              | 102,224                                                                                                            | orders_raw["created_at"].astype(str).str.endswith("Z").sum()                                                       |
|  12 | Night orders per assigned user: free-delivery vs control, and % lift.  | Free delivery 0.7467; Control 0.6501; Lift 14.85%                                                                  | experiment_users.groupby("experiment_group")["night_orders"].mean(); lift = (free_delivery / control - 1) * 100    |

The reproducible pandas queries are also available in [`outputs/answers_12.csv`](outputs/answers_12.csv).

## 2. Data quality audit

| Issue                             |   Rows before |   Rows affected | Rows after / outcome                                 | Fix                                                                                                                                 |
|:----------------------------------|--------------:|----------------:|:-----------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------|
| Duplicate order rows              |        340249 |            3702 | 336547                                               | Deduplicate on order_id after validating the duplicate copies; prefer app row if both app and legacy copies exist.                  |
| City spelling / casing aliases    |            13 |          102359 | 4                                                    | Trim whitespace, lowercase for matching, map aliases to Bengaluru, Mumbai, Gurugram, Hyderabad.                                     |
| UTC timestamps mixed with IST     |        340249 |          102224 | All parseable timestamps represented as IST          | Convert Z-suffixed UTC timestamps to Asia/Kolkata; parse naive app timestamps as IST before hour/date logic.                        |
| Refunds recorded as negative rows |         10128 |           10128 | 10,005 unique refund rows linked to delivered orders | Deduplicate, remove -R suffix to find the base order_id, aggregate negative GMV, and subtract it from original delivered order GMV. |
| Test orders                       |           917 |             900 | 335,647 non-test rows after removal                  | Remove is_test=True rows after deduplication; all 917 raw customer-key misses were test rows.                                       |
| Non-delivered statuses            |         18921 |           18666 | 316,981 delivered orders retained                    | Exclude cancellations; keep refunds as a separate negative-GMV table linked to the delivered order.                                 |

Additional validations:
- **340,249 raw order rows** reduced to **336,547 unique order IDs** after removing 3,702 duplicate rows.
- **316,981 delivered orders** remain across all 16 weeks after removing test orders and excluding refunds/cancellations.
- All 10,005 unique refund rows link to a delivered order via the `-R` suffix.
- After excluding test orders, customer/store/rider city joins have zero city mismatches.
- There are 18,921 raw rows with missing `delivered_minutes`, exactly the cancelled and refund status rows; delivered orders have no missing delivered time.

## 3. Unit economics

Cost build:
- Net revenue = **22% × (net GMV − discount) + delivery fee**.
- Contribution margin = net revenue − rider cost by IST hour − ₹7 packaging − night store cost allocation.
- Night-store cost = ₹2,300 per enabled store per night. The complete calendar grid contains **16 enabled stores × 56 nights = 896 store-nights**, totaling **₹2,060,800**. This dataset has zero empty store-nights; the full grid still ensures zero-order store-nights would not be dropped.

| period   |   orders |   gross_gmv |     net_gmv |   net_revenue |   rider_cost |   packaging_cost |   night_store_cost |   contribution_margin_per_order |
|:---------|---------:|------------:|------------:|--------------:|-------------:|-----------------:|-------------------:|--------------------------------:|
| Day      |   144383 | 8.30637e+07 | 8.15599e+07 |   1.97364e+07 |  5.02627e+06 |      1.01068e+06 |         0          |                         94.8829 |
| Night    |    29343 | 1.39402e+07 | 1.35612e+07 |   3.2532e+06  |  1.70189e+06 | 205401           |         2.0608e+06 |                        -24.3633 |

### Night contribution margin by city

| city_clean   |   orders |   variable_contribution |   fixed_store_cost_full |   contribution_margin_per_night_order |
|:-------------|---------:|------------------------:|------------------------:|--------------------------------------:|
| Bengaluru    |    10070 |                  467947 |                  515200 |                              -4.69244 |
| Gurugram     |     5239 |                  234978 |                  515200 |                             -53.4877  |
| Hyderabad    |     5061 |                  238500 |                  515200 |                             -54.6731  |
| Mumbai       |     8973 |                  404482 |                  515200 |                             -12.339   |

All four cities are negative at night. Hyderabad is worst (**−₹54.67/order**); Bengaluru is least negative (**−₹4.69/order**).

Full city × hour-band output: [`outputs/unit_economics_city_hour_band.csv`](outputs/unit_economics_city_hour_band.csv).

## 4. Experiment readout

All **42,000 assigned customers** are included in the intent-to-treat denominator, including users with zero night orders. Assignment counts are 21,098 free-delivery and 20,902 control users.

Randomization checks:
- Treatment allocation vs 50/50: p = 0.341.
- City distribution: chi-square p = 0.492.
- Signup-date standardized mean difference = 0.0255 (small); p = 0.0088 due to the large sample.

| Metric                                      | Free delivery   | Control   | Difference (free - control)   | 95% CI             |      p-value | Significant at 5%   |
|:--------------------------------------------|:----------------|:----------|:------------------------------|:-------------------|-------------:|:--------------------|
| Night conversion                            | 21.53%          | 21.18%    | +0.35 pp                      | [-0.43, +1.14] pp  | 0.377278     | False               |
| Night orders per assigned user              | 0.7467          | 0.6501    | +0.0966                       | [+0.0670, +0.1262] | 1.66098e-10  | True                |
| AOV per night order                         | ₹475.54         | ₹474.54   | ₹+0.99                        | [₹-4.21, ₹+6.19]   | 0.708119     | False               |
| Night contribution margin per assigned user | ₹-26.69         | ₹-7.26    | ₹-19.43                       | [₹-20.81, ₹-18.05] | 5.10152e-166 | True                |
| Night contribution margin per night order   | ₹-35.74         | ₹-11.17   | ₹-24.57                       | [₹-26.15, ₹-22.99] | 1.11681e-203 | True                |

Delivery-fee compliance is clear in the order data: the free-delivery group paid **₹0 average delivery fee**, while control paid **₹25** per night order.

### Novelty effect

|   week_number |   control |   free_delivery |   lift_pct |
|--------------:|----------:|----------------:|-----------:|
|             1 | 0.0793704 |       0.108399  |  36.5735   |
|             2 | 0.078892  |       0.100341  |  27.1882   |
|             3 | 0.0851115 |       0.0953645 |  12.0466   |
|             4 | 0.0790355 |       0.0904351 |  14.4234   |
|             5 | 0.0801359 |       0.0883022 |  10.1906   |
|             6 | 0.0814755 |       0.0916675 |  12.5093   |
|             7 | 0.0818582 |       0.0879704 |   7.46685  |
|             8 | 0.0842503 |       0.084226  |  -0.028864 |

The treatment-control lift in night orders per assigned user decays from **36.57% in week 1** to **−0.03% in week 8**. A customer-clustered treatment × week interaction test gives **p = 5.27 × 10⁻¹²**, indicating the treatment effect changes materially over time.

## 5. Bonus: daytime behaviour of night users

Customers with a night order placed **3.439 daytime orders per customer**, versus **3.437** for customers with no night order. Difference = **+0.0018** daytime orders per customer; 95% CI **[−0.0694, +0.0731]**, p = **0.960**. In this period, night users do not order more during the day.

## 6. CFO memo

See [`CFO_Memo.md`](CFO_Memo.md) for the one-page decision, three evidence points, operating focus, and risks.

## 7. AI judgment

- **Where AI helped:** drafting the first-pass pandas workflow, suggesting audit tests for duplicate IDs and timestamp handling, structuring the experiment analysis, and tightening the CFO memo.
- **How the results were checked:** raw-to-cleaned row-count reconciliation; duplicate-pair validation after IST conversion; refund-to-order key validation; reconciliation of the full 896 store-night cost grid to ₹2,060,800; and treatment fee compliance check.
- **One place AI could be wrong:** naive timestamp parsing can misclassify `Z`-suffixed UTC rows as IST and shift orders across the 00:00–04:00 boundary or the launch cutoff. The notebook explicitly counts and converts these rows before computing any time-based metric.

## Reproducibility

Run [`Zippto_Night_Owl_Analysis.ipynb`](Zippto_Night_Owl_Analysis.ipynb) from the project root. The notebook writes all CSV outputs under `outputs/`. Start the dashboard with `streamlit run app.py`.
