# CFO memo — Zippto Night Owl
**Decision: Do not scale unconditional free night delivery. Keep the night service, but redesign pricing and city-level operations before expanding the waiver.**

## Three pieces of evidence
1. **Night unit economics are negative.** There were 29,343 night orders (16.89% of post-launch delivered orders). Fully loaded contribution margin was ₹-24.36 per night order versus ₹94.88 per day order. The model includes ₹2,060,800 of fixed night-store costs across 16 enabled stores and 56 nights.
2. **Free delivery buys frequency, not proven conversion or basket growth.** Night orders per assigned user were 0.7467 in free delivery versus 0.6501 in control, a 14.85% lift (p=1.66e-10). Conversion differed by only +0.35 percentage points (95% CI -0.43 to +1.14; p=0.377); order-weighted AOV was ₹475.54 vs ₹474.54 (difference ₹+0.99; p=0.708). Fully loaded night contribution margin per assigned user was ₹-26.69 vs ₹-7.26, a difference of ₹-19.43 (95% CI ₹-20.81 to ₹-18.05).
3. **The lift fades over time.** The free-delivery frequency lift fell from 36.57% in week 1 to -0.03% in week 8. The customer-clustered treatment-by-week interaction test gives p=5.27e-12. Night service still has a strong repeat signal: 7,687 of 8,968 night customers (85.72%) placed at least two night orders. That repeat rate alone does not prove the waiver caused the behavior.

## Operational focus
All four cities have negative night contribution margin. Hyderabad is worst at ₹-54.67 per night order; Bengaluru is least negative at ₹-4.69. Night on-time performance is 80.31% versus 66.58% in the day, so the service-quality proposition is promising even though it is not paying for itself.

## Recommendation
Stop blanket free delivery. Retain the night service while testing a minimum basket threshold, partial delivery fee, targeted offers for repeat/high-basket users, and city/store-level staffing or rider-cost changes. Prioritize controlled tests in Bengaluru first, but do not call any city margin-positive yet.

## Risks and caveats
- The test covers eight launch weeks; the week-8 fade may reflect novelty, time effects, or changing demand mix.
- AOV and conversion effects are not statistically significant; do not claim the waiver creates more buyers or larger baskets.
- Contribution margin depends on the provided 22% gross-margin assumption and the supplied rider, packaging, and store-cost sheet; unlisted costs would make economics worse.
- The randomization city mix is balanced (p=0.492); signup-date standardized difference is small (SMD=0.026), although statistically detectable in this sample.
- Night repeat rate is conditional on having tried night delivery and is not, by itself, evidence of incremental long-term retention.
