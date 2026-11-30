"""Recreates the fully guided notebook. User can simply Run All Cells."""
from pathlib import Path
import nbformat as nbf
ROOT=Path(__file__).resolve().parents[1]
nb=nbf.v4.new_notebook()
nb.metadata.update({'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},
                    'language_info':{'name':'python','version':'3.11'}})
cells=[]
def md(s): cells.append(nbf.v4.new_markdown_cell(s.strip()))
def code(s): cells.append(nbf.v4.new_code_cell(s.strip()))
md('''# 🛒 Retail Customer Intelligence | Full JupyterLab case study

**Complete workflow:** business framing → SQL → Pandas data cleaning → EDA → KPI & RFM → cohort retention → promotion analysis → hypothesis testing → LinearRegression → dashboard → executive recommendations.

**Decision maker:** Head of CRM / Retention and Commercial Analytics Lead. **Goal:** identify valuable and at-risk households, understand repeated purchases, and test promotions without inventing missing financial costs.

> ⚠️ All initial numerical notebook outputs are **SYNTHETIC DEMO results**, not facts about dunnhumby. Download original CSVs, change `DATA_MODE='real'` and rerun to get actual source-backed insights. The original dataset is grocery retail, not internet-session analytics.

**Contents:** [Setup](#setup) · [SQL](#sql) · [Cleaning](#clean) · [EDA](#eda) · [KPIs](#kpi) · [RFM](#rfm) · [Cohorts](#cohorts) · [Campaigns](#campaigns) · [Statistics](#stats) · [ML](#ml) · [Executive actions](#actions)''')
md('''<a id="setup"></a>
## 1 · Business problem, hypotheses and Jupyter configuration

**H1:** A minority of high-frequency households contributes a large proportion of observed sales. **H2:** Coupon redeemers and non-redeemers among targeted households have different spend distributions (association only). **H3:** Historical purchasing features help predict next-30-day spend better than a constant benchmark.

There is no real Gregorian date: we analyze sequential 30-day observation blocks.''')
code('''from pathlib import Path
import sys, sqlite3, json
import numpy as np, pandas as pd
import matplotlib.pyplot as plt, seaborn as sns
from IPython.display import display
ROOT=Path.cwd()
if not (ROOT/'src').exists(): ROOT=ROOT.parent
assert (ROOT/'src').is_dir(), 'Please open from the project directory (or its notebooks/ subfolder).'
sys.path.insert(0,str(ROOT))
from src.analysis import run_analysis
DATA_MODE='demo'  # switch to 'real' after copying original data into data/raw/
plt.style.use('ggplot')
sns.set_context('notebook')
pd.set_option('display.max_columns',20)
r=run_analysis(ROOT, DATA_MODE)
print('Mode:',r['reports']['mode'])
print('Generated report location:',r['output_dir'])''')
md('''<a id="sql"></a>
## 2 · SQL with CTE, JOIN, aggregation and window functions

The script imports normalized analytics-ready tables to **SQLite**. Five full queries are provided in `sql/business_queries.sql`: revenue by period, department revenue with `JOIN`, household ranking (`DENSE_RANK`, `NTILE`), share with `SUM() OVER`, and coupon campaign `LEFT JOIN`. Never sum basket-level revenue after an unaggregated 1-to-many join.''')
code('''q="""WITH customer_revenue AS (
    SELECT household_key, SUM(revenue) AS sales, COUNT(*) AS baskets
    FROM baskets GROUP BY household_key
)
SELECT household_key, ROUND(sales,2) AS observed_sales, baskets,
    DENSE_RANK() OVER (ORDER BY sales DESC) AS sales_rank,
    NTILE(5) OVER (ORDER BY sales DESC) AS quintile
FROM customer_revenue ORDER BY sales DESC LIMIT 12;"""
with sqlite3.connect(ROOT/'outputs'/'retail_analytics.sqlite') as con:
    display(pd.read_sql_query(q,con))
print('Complete reproducible SQL:',ROOT/'sql'/'business_queries.sql')''')
md('''<a id="clean"></a>
## 3 · Data cleaning and the before/after audit

Type coercion; exact duplicate removal; missing critical fields removal; purchasing-only exclusion of non-positive quantity or net sales. These exclusions are **counted** and are **not** a returns-refund financial analysis. Do not automatically throw out large legitimate baskets.''')
code('''a=r['audit']
display(pd.DataFrame(list(a.items()),columns=['Quality check','Value']))
assert a['clean_rows']<=a['raw_rows']
assert r['baskets']['BASKET_ID'].is_unique
assert r['transactions']['SALES_VALUE'].gt(0).all()
print(f"Removed {a['data_loss_pct']:.3f}% of original rows; no errors in checks.")''')
md('''<a id="eda"></a>
## 4 · EDA: spending distributions and temporal activity

Each plot is followed by its business interpretation. We use log1p to make skewed basket distributions legible, while preserving the original amounts for KPIs.''')
code('''b=r['baskets']
fig,axes=plt.subplots(1,2,figsize=(13,4))
sns.histplot(np.log1p(b.revenue),bins=45,ax=axes[0],color="#447fa3");axes[0].set(title='Basket revenue distribution',xlabel='log(1 + net basket sales)')
sns.boxplot(x=b.revenue,ax=axes[1],color="#447fa3");axes[1].set(title='Basket sales — boxplot',xlabel='Basket value')
plt.tight_layout();plt.show()
print(f'Business insight: basket value is skewed; mean = {b.revenue.mean():.2f}, median = {b.revenue.median():.2f}.')''')
code('''monthly=r['monthly']
fig,ax=plt.subplots(figsize=(11,4))
sns.lineplot(data=monthly,x='period_30d',y='revenue',marker='o',ax=ax,color='#447fa3')
ax.set(title='Observed revenue over 30-day blocks',xlabel='Block index (NOT calendar month)',ylabel='Net sales')
plt.tight_layout();plt.show()
print('Insight: changes are observable, but we cannot attribute them to named holidays without real dates.')''')
code('''top=r['transactions'].groupby('DEPARTMENT',as_index=False).SALES_VALUE.sum().sort_values('SALES_VALUE',ascending=False)
display(top.head(10))
fig,ax=plt.subplots(figsize=(11,4))
sns.barplot(data=top.head(10),x='SALES_VALUE',y='DEPARTMENT',ax=ax,color='#447fa3')
ax.set(title='Retail departments by observed net sales')
plt.tight_layout();plt.show()
print('Insight: higher department sales do not automatically imply higher contribution margin.')''')
code('''cols=['recency','frequency','monetary']
fig,ax=plt.subplots(figsize=(6,5))
sns.heatmap(r['rfm'][cols].corr(method='spearman'),annot=True,vmin=-1,vmax=1,cmap='vlag',ax=ax)
ax.set(title='Household metrics: Spearman correlation')
plt.tight_layout();plt.show()
print('Insight: R, F and M overlap but are not interchangeable; association is not causality.')''')
md('''<a id="kpi"></a>
## 5 · KPI calculations and financial identification

**Net sales:** sum of valid `SALES_VALUE`. **AOV:** net sales / unique baskets. **Observed household spend:** net sales / distinct households (**not lifetime-forecast LTV**). **Repeat share:** households with 2+ baskets / households with 1+ basket.

**CAC, actual ROI, margin and website CR = unavailable** from this dataset. The dashboard includes only explicitly hypothetical CAC/ROI scenarios.''')
code('''for key,value in r['kpis'].items(): print(f'{key:>35}: {value}')
print('No advertising costs or COGS exist in the source. Never label the hypothetical calculator an observed KPI.')''')
md('''<a id="rfm"></a>
## 6 · RFM customer segmentation

`R` is days since last purchase, `F` is basket count, `M` is historical net sales. Rank into quintiles and create readable, deterministic CRM segment rules. These segment names are analytic labels, **not** validated personas.''')
code('''segments=r['segments'].sort_values('revenue',ascending=False)
display(segments)
fig,axes=plt.subplots(1,2,figsize=(13,4))
sns.barplot(data=segments,x='segment',y='households',ax=axes[0],color='#447fa3');axes[0].tick_params(axis='x',rotation=25)
sns.barplot(data=segments,x='segment',y='revenue',ax=axes[1],color='#447fa3');axes[1].tick_params(axis='x',rotation=25)
axes[0].set(title='Households per segment');axes[1].set(title='Historical revenue by segment')
plt.tight_layout();plt.show()
print('Insight: CRM prioritization should consider segment prevalence AND revenue, then be tested against holdout groups.')''')
md('''<a id="cohorts"></a>
## 7 · Cohort retention with right-censoring

Cohort is the household's **first observed** block. Retention age 1 means purchased in the next block. If the future block has not yet occurred, omit that cell rather than treating it as 0% retention.''')
code('''ret=r['retention']
pivot=ret.pivot(index='cohort',columns='age',values='retention_rate')
fig,ax=plt.subplots(figsize=(11,5))
sns.heatmap(pivot,cmap='YlGnBu',vmin=0,vmax=1,ax=ax)
ax.set(title='30-day repeat-purchase cohort retention (missing = censored)',xlabel='Period age',ylabel='First observed purchase block')
plt.tight_layout();plt.show()
print('Age-1 average of eligible cohort rates:',f"{ret.loc[ret.age==1,'retention_rate'].mean():.1%}")
print('Insight: compare only equivalent follow-up ages and mature cohorts.')''')
md('''<a id="campaigns"></a>
## 8 · Coupon redemption rate as a defined conversion **proxy**

Eligible denominator = distinct `(household_key, CAMPAIGN)` targeted pairs. Numerator = those pairs with an observed coupon redemption. This is **not** site CR, brand checkout CR, campaign profit or causal uplift.''')
code('''camp=r['campaigns'].sort_values('redeemer_rate',ascending=False)
display(camp)
fig,ax=plt.subplots(figsize=(10,4))
sns.barplot(data=camp,x='CAMPAIGN',y='redeemer_rate',ax=ax,color='#447fa3')
ax.set(title='Coupon redemption among contacted households',ylabel='Redemption rate')
plt.tight_layout();plt.show()
print('Insight: redemption efficiency is measurable. Profitability requires cost / incremental margin data.')''')
md('''<a id="stats"></a>
## 9 · Statistical testing: Welch t-test and Mann–Whitney U

**Null hypothesis:** Mean historical spend is equal for targeted households who have **ever** redeemed versus not redeemed a coupon. **Unit is household**, not campaign assignment. Welch handles unequal variances, Mann–Whitney compares ranks. Self-selection and purchasing opportunity confound the association.''')
code('''hyp=r['hypothesis']
display(pd.DataFrame(list(hyp.items()),columns=['Metric','Result']))
if 'welch_p' in hyp:
    print(f"Welch p={hyp['welch_p']:.5f}. " + ('Association evidence at α=.05' if hyp['welch_p']<.05 else 'No mean-difference evidence at α=.05'))
print('Interpretation: This analysis does NOT demonstrate that a campaign caused a revenue increase.')''')
md('''<a id="ml"></a>
## 10 · LinearRegression for next-30-observed-day household spending

Historical features only from before `max(DAY) - 30`; target measured afterward; one row per household. Use `StandardScaler` fitted on the training split and `LinearRegression`, report holdout R² / MAE and train-mean baseline. Poor or negative R² is a valid result.''')
code('''model_report=r['ml']; display(pd.DataFrame(list(model_report.items()),columns=['Metric','Value']))
print(f"R² = {model_report['r2']:.4f}; MAE = {model_report['mae']:.2f}; baseline MAE = {model_report['baseline_mae']:.2f}")
print('Insight:', 'better than mean baseline on MAE' if model_report['mae'] < model_report['baseline_mae'] else 'model does not outperform baseline on MAE')''')
code('''coef=r['ml_coefs'].sort_values('standardized_coefficient')
display(coef)
fig,axes=plt.subplots(1,2,figsize=(13,5))
sns.barplot(data=coef,x='standardized_coefficient',y='feature',ax=axes[0],color='#447fa3');axes[0].set(title='Standardized LinearRegression coefficients')
p=r['ml_predictions'];axes[1].scatter(p.actual,p.prediction,alpha=.5,s=15)
lim=float(max(p.actual.max(),p.prediction.max()));axes[1].plot([0,lim],[0,lim],'k--',linewidth=1)
axes[1].set(title='Holdout actual vs predicted',xlabel='Observed next-30-day sales',ylabel='Predicted sales')
plt.tight_layout();plt.show()
print('Insight: coefficients are associative and are not promotion uplift estimates.')''')
md('''## 11 · Example only: scenario CAC and ROI calculator

Marketing expenses, attribution, COGS, contribution margin and incremental profit **do not exist in the original transaction files**. Illustrative calculator teaches definitions without misrepresenting measured performance.''')
code('''example_spend=1500.0; example_acquired_households=60
example_incremental_revenue=6000.0; assumed_margin=.30
scenario_cac=example_spend/example_acquired_households
scenario_roi=(example_incremental_revenue*assumed_margin-example_spend)/example_spend
print('HYPOTHETICAL ONLY (NOT DATA-BASED):')
print(f'Illustrative CAC: {scenario_cac:.2f} | ROI: {scenario_roi:.1%}')''')
md('''<a id="actions"></a>
## 12 · Management summary — what to do next

1. **Test a new retention offer with an actual randomized A/B holdout** for `At risk` households. Primary outcome: incremental **contribution profit**, not only redemption.
2. Protect `Champions` / `Loyal` with tailored messaging and watch cohort repurchase against an untouched control group.
3. Explore high-volume departments for cross-sell; assess product costs before investing.
4. Start collecting *real* marketing acquisition cost, attribution, and COGS before reporting CAC / ROI / gross margin.
5. Monitor the next-period regression against a naive benchmark and backtest in several sequential time windows before production.

**Final outputs:** SQLite database, SQL scripts, cleaned aggregate CSVs, saved model coefficients, hypothesis results, interactive Streamlit dashboard, README and tests. This notebook deliberately shows synthetic demo outputs until the source is changed to `real`.
''')
code('''print('✅ Completed:',r['reports']['mode'])
print('Outputs:',ROOT/'outputs')
print('Launch dashboard in another terminal: streamlit run dashboard/app.py')
print("Real-data run: DATA_MODE='real' after obtaining and placing CSVs in data/raw/")''')
nb.cells=cells
nbf.validate(nb)
out=ROOT/'notebooks'/'01_retail_customer_intelligence.ipynb';nbf.write(nb,out)
print('Notebook written',out,'cells',len(cells))
