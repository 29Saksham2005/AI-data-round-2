# Zippto Night Owl — Round 2

A reproducible pandas analysis of the supplied Zippto Night Owl dataset, plus a Streamlit dashboard.

## Quick start

1. Create a Python environment and install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Open `Zippto_Night_Owl_Analysis.ipynb` in Jupyter and choose **Run All**. The notebook loads the ZIP in `data/raw/`, cleans the source data, calculates the 12 answers, checks the experiment, and exports files to `outputs/`.

3. Launch the dashboard after the notebook completes:

   ```bash
   streamlit run app.py
   ```

## Main deliverables

- `Zippto_Night_Owl_Analysis.ipynb` — data-quality audit, pandas analysis, experiment inference, weekly novelty check, CFO memo, and exports.
- `REPORT.md` — written findings and the 12-answer table.
- `outputs/answers_12.csv` — every business question, answer, and pandas query.
- `outputs/data_quality_log.csv` — issues, affected rows, and fixes.
- `outputs/unit_economics_city_hour_band.csv` — contribution margin by city and hour band.
- `outputs/experiment_effects_with_ci.csv` — experiment effects, confidence intervals, and p-values.
- `outputs/experiment_weekly_lift.csv` — week-by-week free-delivery lift.
- `outputs/cleaned_launch_orders.csv.gz` — cleaned order-level dashboard dataset.
- `outputs/experiment_user_metrics.csv` — assigned-user experiment dataset.
- `outputs/CFO_Memo.md` — one-page CFO recommendation.

## Method decisions

- Night is `[00:00, 04:00)` IST: hours 0–3 are night; hour 4 is day.
- UTC `Z` timestamps are converted to Asia/Kolkata before classifying hour or launch date. Naive app timestamps are treated as IST.
- Duplicate rows are removed by `order_id`; the app copy is preferred when both systems contain the same logical order. The duplicate copies were validated to have the same normalized timestamp and key business fields.
- Test orders and cancelled orders are excluded from delivered-order analysis.
- Refund rows have `-R` order IDs. They are joined back to the original delivered order and reduce net GMV.
- Net revenue = 22% × (net GMV − discount) + delivery fee.
- Contribution margin subtracts rider cost by IST hour, packaging, and every night-enabled store-night's fixed cost. The store-night grid is built across the complete launch period, including any zero-order store-nights.

## Public repository note

The raw ZIP in `data/raw/` is ignored by `.gitignore`. The cleaned dashboard dataset is in `outputs/` so the deployed dashboard can load without running the notebook at startup.
