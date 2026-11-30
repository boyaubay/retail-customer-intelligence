# Retail Customer Intelligence

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://retail-customer-intelligence-123.streamlit.app/)

**Live Dashboard:** [Explore the interactive demo](https://retail-customer-intelligence-123.streamlit.app/)

The public dashboard uses synthetic demonstration data due to dataset redistribution restrictions. The notebook and reported analytical findings are based on the original dunnhumby dataset.

**Retail analytics portfolio project** | Python · SQL · Pandas · JupyterLab · Scikit-learn · Streamlit

An end-to-end customer analytics case study using dunnhumby — The Complete Journey to support CRM, customer retention and campaign evaluation in grocery retail.

## Executive summary

| Key performance indicator | Original dataset result |
|---|---:|
| Observed sales | 8,057,444 |
| Average basket value (AOV) | 29.24 |
| Households | 2,500 |
| Observed repeat-purchase share | 99.9% |
| Distinct baskets | 275,539 |

**Key findings**

1. **Customer segmentation:** Hibernating and Champions are the two largest RFM segments. This suggests testing reactivation offers for inactive customers while protecting the existing high-value customer base.
2. **Coupon redemption:** Redeemers had higher observed mean household spend (6,615.32) than non-redeemers (3,690.66). Both Welch's t-test and the Mann–Whitney U test indicate statistically significant differences. This is an observational association, not a causal estimate of campaign impact.
3. **Spend forecasting:** Linear regression achieved an R² of 0.565 and a holdout MAE of 84.58, compared with 140.26 for the training-mean baseline.

![Retail analytics overview](assets/analysis_overview.png)

> **Data integrity:** The numerical results reported here come from a completed run on the original dunnhumby dataset, not synthetic demo data. The source covers an observed panel of households in grocery retail, not website visitors. Actual CAC, gross margin, marketing ROI and causal campaign uplift are not identifiable from the available inputs. Raw source files are not redistributed.

## Contents

- [Business problem and hypotheses](#business-problem-and-hypotheses)
- [Data source and quality](#data-source-and-quality)
- [Analytical workflow](#analytical-workflow)
- [Statistical analysis](#statistical-analysis)
- [Predictive model](#predictive-model)
- [Business recommendations](#business-recommendations)
- [Dashboard](#dashboard)
- [Run in JupyterLab](#run-in-jupyterlab)
- [Project structure](#project-structure)
- [Metric definitions and limitations](#metric-definitions-and-limitations)
- [Testing and license](#testing-and-license)

## Business problem and hypotheses

**Stakeholders:** Head of CRM / Retention, Commercial Analytics Lead and Merchandising Manager.

**Business question:** Which household segments and product departments warrant further retention analysis, and how can historical purchasing behavior support CRM decisions?

- **H1:** High-frequency households account for a disproportionate share of observed sales (descriptive segmentation).
- **H2:** Coupon redeemers and non-redeemers differ in observed household spending (Welch's t-test and Mann–Whitney U test).
- **H3:** Historical household purchasing behavior predicts next-30-day spend more accurately than a training-mean baseline.

## Data source and quality

**Source:** [dunnhumby — The Complete Journey](https://www.dunnhumby.com/source-files/) | [Community Kaggle mirror](https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey).

The dataset covers approximately two years of purchase activity for 2,500 households, with line-item transactions, product attributes, demographic information, campaigns and coupon redemptions.

### Data cleaning audit

| Check | Result |
|---|---:|
| Original transaction rows | 2,595,732 |
| Duplicate rows removed | 0 |
| Rows removed for missing critical values | 0 |
| Non-positive rows removed | 18,917 |
| Retained transaction rows | 2,576,815 |
| Data loss | 0.729% |

Non-positive line items were excluded under the analytical cleaning rule. Consequently, the sales metric describes the retained purchase records and should not be interpreted as accounting net revenue after all returns or adjustments.

The dataset uses sequential `DAY` and `WEEK_NO` values rather than actual calendar dates. Time-series and cohort analyses use sequential 30-day periods; edge periods may contain fewer observed days.

## Analytical workflow

| Stage | Implementation |
|---|---|
| Data collection | Six source CSV tables; local SQLite database |
| SQL | JOINs, CTEs, aggregate queries and window functions |
| Data cleaning | Pandas validation, duplicate checks, missing-value and non-positive-value checks |
| Exploratory analysis | Sales and basket-value dynamics, distributions, customer profiles and department mix |
| Customer segmentation | Recency, Frequency, Monetary (RFM) analysis |
| Retention | 30-day cohort retention with unobserved follow-up periods excluded |
| Statistical inference | Welch's t-test and Mann–Whitney U test |
| Predictive analytics | Linear regression, holdout evaluation and baseline comparison |
| Visualization | Matplotlib, Seaborn and an interactive Streamlit dashboard |

The [analysis notebook](notebooks/01_retail_customer_intelligence.ipynb) contains the step-by-step workflow, calculations, charts and interpretation. Reusable Python logic is separated from the notebook in `src/analysis.py`.

### Customer segmentation and retention

The RFM analysis separates households into Champions, Loyal, Potential, At risk and Hibernating segments. Champions and Hibernating are the largest groups in the original-data run.

Cohort retention measures purchasing activity in subsequent 30-day blocks relative to the first observed purchase period. Missing future observation periods are left unobserved rather than treated as churn. The first observed purchase does not necessarily represent the household's true acquisition date.

The 99.9% observed repeat-purchase share describes this particular household panel over the observation window; it is not a general customer retention rate for the entire retailer.

## Statistical analysis

**Question:** Do observed household spending patterns differ between coupon redeemers and non-redeemers?

| Group | Households | Mean observed spend |
|---|---:|---:|
| Coupon redeemers | 434 | 6,615.32 |
| Non-redeemers | 1,150 | 3,690.66 |

| Test | Statistic | p-value |
|---|---:|---:|
| Welch's t-test | 13.9495 | 1.72 × 10⁻³⁸ |
| Mann–Whitney U | 380,675.5 | 1.14 × 10⁻⁵⁸ |

Both tests indicate differences between the analyzed groups at the 5% significance level. The Mann–Whitney test evaluates rank distributions, while Welch's test compares group means.

**Interpretation:** Coupon redemption is associated with higher observed spend. Selection bias and pre-existing customer differences may explain part or all of this association. Randomized holdout experiments are needed before claiming incremental revenue or profit from coupons.

## Predictive model

**Target:** Household spending over the next 30-day period.

**Approach:** Linear regression using historical behavioral features, including recency, frequency, monetary value, purchase rate and other available predictors. Evaluation uses a per-household holdout split and a training-mean baseline.

| Evaluation metric | Linear regression | Baseline |
|---|---:|---:|
| R² | 0.565 | — |
| MAE | 84.58 | 140.26 |

The model improves on the baseline in the evaluated holdout. This is not evidence of performance across multiple future time windows. Correlated purchasing features may make individual regression coefficients unstable; they should not be interpreted as causal effects.

## Business recommendations

1. Test targeted reactivation offers for Hibernating and At-risk households using a randomized holdout and incremental contribution profit as the primary outcome.
2. Protect Champions and Loyal households with controlled loyalty messaging and monitor cohort retention.
3. Investigate department-level sales trends alongside customer segments before making assortment or cross-selling decisions.
4. Collect actual campaign costs, product costs and acquisition attribution before reporting CAC, gross margin or marketing ROI.
5. Validate the spending model across additional sequential time windows before using it to prioritize CRM actions in production.

## Dashboard

The Streamlit application includes sales KPIs, period filters, basket-value dynamics, department selection, RFM segmentation, cohort retention, campaign coupon redemption, model evaluation and a hypothetical CAC/ROI scenario calculator.

From the project root on Windows:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

On macOS or Linux, with the environment activated:

```bash
python -m streamlit run dashboard/app.py
```

Open the local URL displayed in the terminal (normally `http://localhost:8501`).

- To view **original-data results**, run the original-data notebook or pipeline before starting the dashboard.
- If local output files are absent, the application generates explicitly labeled synthetic demo outputs.
- A public hosted dashboard URL is not included. A fresh deployment without approved original-data output files will display demo results rather than the figures reported in this README.

## Run in JupyterLab

### 1. Set up the environment

Clone or download the repository. Run the following commands from the project root. Python 3.13 was used for the local Windows workflow.

**Windows PowerShell**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

Direct module invocation avoids reliance on PowerShell activation scripts and the `jupyter-lab.exe` launcher.

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab
```

### 2. Obtain the original dataset

Download the source from the links in [Data source and quality](#data-source-and-quality), respecting its access and usage terms. Extract these six CSVs directly into `data/raw/`:

```text
data/raw/
├── transaction_data.csv
├── product.csv
├── campaign_table.csv
├── campaign_desc.csv
├── coupon_redempt.csv
└── hh_demographic.csv
```

The optional `coupon.csv` and `causal_data.csv` are not needed. An alternative downloader is available at `scripts/download_real_data.py` and requires Kaggle access and an internet connection.

### 3. Execute the notebook

Open [`notebooks/01_retail_customer_intelligence.ipynb`](notebooks/01_retail_customer_intelligence.ipynb) and select the project's Python kernel.

Set `DATA_MODE = 'real'` for original data, or `DATA_MODE = 'demo'` to run without downloading the dataset. Use **Kernel → Restart Kernel and Run All Cells**.

The demo mode creates deterministic synthetic data for reproducibility and testing; its results must not be presented as real business findings.

Alternatively, execute the pipeline from the project root with the project Python environment:

```bash
python scripts/run_pipeline.py --source real
```

For a demo-only run, use `--source demo` instead. Running either mode regenerates local outputs for that mode.

## Project structure

```text
retail_customer_intelligence/
├── notebooks/01_retail_customer_intelligence.ipynb
├── src/
│   ├── analysis.py
│   └── demo_data.py
├── sql/business_queries.sql
├── dashboard/app.py
├── scripts/
│   ├── make_demo.py
│   ├── run_pipeline.py
│   └── download_real_data.py
├── tests/test_analysis.py
├── docs/METRICS_AND_LIMITATIONS.md
├── assets/analysis_overview.png
├── .github/workflows/tests.yml
├── data/README.md
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

Raw data, generated data, the virtual environment and local pipeline outputs are excluded from Git. They can be recreated locally where access to the source data permits.

## Metric definitions and limitations

| KPI / analysis | Definition or limitation |
|---|---|
| Observed sales | Sum of `SALES_VALUE` for retained positive retail sale line items |
| AOV | Observed sales divided by distinct baskets (`BASKET_ID`) |
| Historical LTV proxy | Observed sales per household; not a forecast of lifetime profit |
| RFM | Recency in days, frequency in baskets, monetary value in observed sales |
| Cohort retention | Active households at cohort age t divided by initial cohort size, for eligible observation periods |
| Coupon redemption | Distinct household-campaign redemptions divided by distinct targeted household-campaign pairs |
| CAC, actual ROI, gross margin, website CR | Not measurable from these source tables; required spend, COGS, attribution or session data are absent |
| Forecast | Historical-feature linear regression evaluated using a household holdout and mean baseline |
| Campaign effect | Observational associations only; no causal uplift estimate |

See the [metric dictionary](docs/METRICS_AND_LIMITATIONS.md) for additional methodological details.

## Testing and license

Run the automated tests from the project root using the project Python environment:

```bash
python -m pytest -q
```

On Windows, without activating the environment:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The GitHub Actions workflow uses the demo pipeline for reproducible testing without redistributing the source dataset.

The [MIT license](LICENSE) covers the original project code, not the third-party dataset. Source files are subject to the upstream provider's terms. Verify that those terms permit public sharing of derived results and notebook outputs before publishing them.
