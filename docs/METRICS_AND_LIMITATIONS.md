# Assumptions, exact definitions and limitations

**Source:** dunnhumby [The Complete Journey](https://www.dunnhumby.com/source-files/) — 2 years of groceries by ~2,500 frequent households. Community Kaggle mirror: https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey. Raw data use rights belong to original provider; MIT covers original project source code only.

**Data grain:** one product line per transaction row, one `BASKET_ID` per purchase basket, `household_key` represents a household. `DAY`/`WEEK_NO` are sequential indexes, **not** Gregorian timestamps. Month-like analysis periods are exactly consecutive blocks of 30 observed days. Data are **brick-and-mortar retail**, not website sessions.

- Revenue: sum of positive `SALES_VALUE` line items; negative rows (possible returns) excluded only from purchasing metrics and counted in audit. No arbitrary high-quantity clipping. COGS unknown.
- AOV: net sales / distinct baskets.
- Observed household revenue: net sales / households. It is **not** forecast lifetime profit or forward LTV.
- Repeat share: households with ≥2 observed baskets divided by households with ≥1 basket.
- RFM: days since last purchase; distinct basket count; observed net sales. Sample-based quintile segmentation; no causal claims.
- Cohort: first observed 30-day block. Retention at age t: active households at that period / initial cohort size; cells whose future age has not been observed or whose final 30-day block is incomplete are **omitted** (right censoring).
- Coupon redemption rate: distinct targeted household × campaign pairs with redemption / all targeted household × campaign pairs. **Not** web conversion, not incremental uplift.
- True CAC/ROI/margin: **not identifiable** — no real marketing spend, acquisition attribution, COGS, or experiment-based incremental revenue. The dashboard contains a *hypothetical* CAC/ROI calculator, clearly labeled assumptions.

**Test:** Welch unequal-variance t-test and two-sided Mann–Whitney U compare per-household observed cumulative revenue for targeted redeemers versus targeted non-redeemers. These are observational groups subject to selection bias; even significant p-values DO NOT prove promotion uplift. Mann–Whitney is a rank-based distribution comparison, not necessarily a general test of medians.

**Forecast:** One split at `max(DAY)-30`: all household features are computed strictly before cutoff; campaign assignments are included only if their campaign had started by the cutoff; target is total spending after cutoff through max day (0 if no purchase). Each household is one row; 75% train / 25% holdout, seeded. StandardScaler fitted on training data only; LinearRegression predictions clipped to nonnegative and scored on test R² and MAE vs constant train-mean baseline. Coefficients are standardized **associations**, not causal effects. This is not rolling-origin backtesting.

**Data cleaning:** audit contains raw row count, exact duplicates, missing required fields, nonpositive sales/quantities, removed rows and remaining households/baskets. Products joined on unique `PRODUCT_ID` and validated many-to-one to prevent row multiplication. Original observations are not redistributed in the repository.
