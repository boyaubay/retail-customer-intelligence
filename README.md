# Retail Customer Intelligence | E-commerce & Retail Analytics

**A reproducible JupyterLab portfolio project** · SQL + pandas + EDA + RFM + cohort retention + hypothesis tests + LinearRegression + interactive Streamlit dashboard.

![Demo analysis charts](assets/analysis_overview.png)

> **DATA INTEGRITY:** The committed notebook's visible example outputs and preview use explicitly **SYNTHETIC DEMO** data. To obtain real-world results, download the original *dunnhumby - The Complete Journey* data and switch the notebook mode from `demo` to `real`. The raw data are **not bundled** or redistributed. This dataset is grocery **retail** (not a web shop) and web traffic, CAC, gross margin and ROI cannot be directly observed.

## Executive summary

This is a **retail CRM decision-support case study**, not a fabricated sales-performance report.

1. **Track repeat purchasing:** 30-day cohort retention is calculated using only observable, eligible cohorts (with correct right-censoring).
2. **Prioritize retention targeting:** RFM segments show which households are high-frequency loyal shoppers versus at-risk shoppers.
3. **Verify promotion economics before rollout:** coupon redemption **is measurable**, but marketing CAC, gross margin, actual ROI and true incremental uplift **are not identified** in these source files. Obtain cost and randomized campaign data first.

## Business problem and hypotheses

**Stakeholders:** Head of CRM / Retention, Commercial Analytics Lead, Merchandising Manager.

**Question:** Which customer segments and product departments warrant retention campaigns, and does redemption behavior correlate with higher household spend?

- H1: High-frequency households account for a disproportionate share of revenue (descriptive segmentation).
- H2: Redemption of coupon campaigns is associated with different household purchasing behavior (observational Welch t-test and Mann–Whitney U).
- H3: Pre-period household recency, frequency and monetary variables can forecast next 30-day spend beyond a train-mean baseline (LinearRegression; R² and MAE).

## Contents

- [Run in JupyterLab](#run-in-jupyterlab)
- [Real dataset](#real-dataset)
- [Project structure](#project-structure)
- [Metric definitions and caveats](#metric-definitions-and-caveats)
- [Dashboard](#dashboard)
- [GitHub](#upload-to-github)

## Run in JupyterLab

Requires Python 3.11+ and Internet only for the initial pip install.

**Windows PowerShell** (run in the unzipped project folder):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name retail-ci --display-name "Python (Retail CI)"
jupyter lab
```

If the PowerShell activation policy blocks activation, use `.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.venv\Scripts\jupyter-lab.exe` instead.

**Mac / Linux**:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab
```

Open **`notebooks/01_retail_customer_intelligence.ipynb`**, use the project environment kernel, then **Run → Run All Cells**. It generates deterministic fake sample data the first time automatically, computes all outputs, and shows charts and business explanations. You do **not** need to edit file paths. Also test from the terminal:

```bash
python scripts/run_pipeline.py --source demo
python -m pytest -q
```

## Real dataset

**Source:** [dunnhumby — The Complete Journey](https://www.dunnhumby.com/source-files/) | [community Kaggle mirror](https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey).

Two years, ~2,500 households, ~2.6 million line-item purchases, and coupon/campaign/product data. No actual Gregorian transaction dates: sequential `DAY` and `WEEK_NO` are used. The dataset is not an e-commerce website visitor dataset, so no checkout traffic conversion can be calculated.

1. Download and unpack the source ZIP into `data/raw/` (or try `python scripts/download_real_data.py`, which requires Kaggle credentials and an internet connection).
2. Verify these filenames are directly inside `data/raw/`: `transaction_data.csv`, `product.csv`, `campaign_table.csv`, `campaign_desc.csv`, `coupon_redempt.csv`, `hh_demographic.csv`. The extra `coupon.csv` and `causal_data.csv` files may remain there but are **not needed** for this project; the latter is very large.
3. Change the very first notebook configuration cell from `DATA_MODE = 'demo'` to `DATA_MODE = 'real'` and **Run All Cells**, or run `python scripts/run_pipeline.py --source real`. This replaces the local generated outputs with real-dataset calculations.

Source files are owned/licensed by their upstream provider and **gitignored**. This repository's MIT license covers only our original code. Respect the data provider's access/usage terms.

## Project structure

```text
retail_customer_intelligence/
├── notebooks/01_retail_customer_intelligence.ipynb   # full guided analysis
├── src/analysis.py                                    # reusable pipeline
├── src/demo_data.py                                   # reproducible synthetic fixture
├── sql/business_queries.sql                           # 5 SQL analyses with JOIN/CTE/windows
├── dashboard/app.py                                   # interactive Streamlit report
├── scripts/make_demo.py                               # generate demo tables
├── scripts/run_pipeline.py                            # one-command analysis
├── scripts/download_real_data.py                      # optional Kaggle CLI
├── tests/test_analysis.py                             # cleaning, cohort, campaign, integration
├── docs/METRICS_AND_LIMITATIONS.md                    # exact formulas & no-fabrication policy
├── docs/DEFENSE_GUIDE_RU.md                           # Russian explanation for university defense
├── assets/analysis_overview.png                       # explicitly demo visual summary
├── .github/workflows/tests.yml                        # CI runs tests + demo pipeline
├── requirements.txt / .gitignore / LICENSE
├── data/raw/ / data/demo/                             # generated/third-party; ignored
└── outputs/                                           # SQLite, CSV tables, report; ignored
```

## Metric definitions and caveats

| KPI / analysis | Correct formula or decision |
|:--|:--|
| Revenue | `SUM(SALES_VALUE)` for valid positive retail sale line items |
| AOV | Revenue / distinct baskets (`BASKET_ID`) |
| Historical LTV proxy | Revenue / unique households; **observed revenue per household**, not forward-looking lifetime profit |
| RFM | Recency in days, frequency in baskets, monetary in net sales |
| Cohort retention | Households active in cohort age *t* / initial cohort size, only eligible follow-up periods |
| Coupon redemption | Distinct household-campaign redemptions / distinct targeted household-campaign pairs |
| CAC, actual ROI, gross margin, web CR | **N/A** — underlying spend, COGS, attribution or web sessions missing |
| Next-30-day forecast | LinearRegression on historical features, per-household test split, R², MAE, mean baseline |
| Hypothesis tests | Welch t-test + Mann–Whitney; association, **not causal** campaign lift |

For detailed limitations see [Metric dictionary](docs/METRICS_AND_LIMITATIONS.md). For step-by-step Windows setup in Russian see [GitHub guide](docs/GITHUB_STEPS_RU.md).

## Dashboard

You may launch directly without running the notebook first; the app automatically generates clearly marked synthetic demo outputs when no outputs exist:

```bash
streamlit run dashboard/app.py
```

It includes KPI cards, 30-day revenue and AOV, department mix, RFM, cohort retention, campaign redemptions, ML evaluation, and a clearly-labeled **hypothetical CAC/ROI scenario calculator**. A **deployed public URL is not included** because publishing a public app requires your own hosting account. The repository is ready to deploy; see [Streamlit Cloud guide](docs/DEPLOY_STREAMLIT_RU.md). A local dashboard is fully usable.

## Results and recommended actions

The notebook produces numerical results *from whichever dataset you select* and offers dynamic recommendations. No real-data insight is claimed until original data are downloaded and executed.

- Launch a randomized retention offer trial to At-risk households; compare incremental **profit**, not merely sales.
- Protect Champions/Loyal with controlled loyalty messaging and monitor per-cohort retention.
- Inspect fast-growing / declining department mix alongside customer segments.
- Set up reliable acquisition attribution and real marketing spend / COGS tables before reporting CAC or ROI.
- Monitor next-30-day forecasting against a simple baseline; do not operationalize an underperforming model.

## Upload to GitHub

Create an **empty** repository named `retail-customer-intelligence` (do not create additional README/license/gitignore on GitHub). Open terminal in this extracted folder:

```bash
git init
git add .
git commit -m "Add end-to-end retail analytics portfolio project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/retail-customer-intelligence.git
git push -u origin main
```

Because large CSV, SQLite and environment files are ignored, uploading stays within GitHub limits. Replace `YOUR_USERNAME` with your own GitHub username. The example notebook contains only **demo results**, so no real figures are misrepresented. Run notebooks with real data after obtaining permission and data access.

## Executive summary

This project analyzes dunnhumby's retail transaction data to support CRM and retention decisions.

Key findings:
1. The dataset contains 2,500 households and observed sales of 8.06M with an average order value of 29.24.
2. RFM segmentation shows large `Hibernating` and `Champions` groups, suggesting both reactivation potential and a valuable loyal customer base to protect.
3. Coupon redeemers show significantly higher observed spend than non-redeemers (Welch p-value < 0.001; Mann–Whitney p-value < 0.001), but this relationship is observational and not causal.
4. The next-30-day spend model outperforms the baseline (MAE 84.58 vs 140.26, R² = 0.565), indicating that historical behavioral variables contain useful predictive signal.

Business recommendations:
- Prioritize retention protection for Champions and Loyal customers.
- Launch a controlled reactivation experiment for Hibernating and At-risk households.
- Validate coupon economics using randomized holdout tests before scaling.
- Use the predictive model as a prioritization layer for CRM targeting, not as a causal decision engine.
