from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs'
st.set_page_config(page_title='Retail Intelligence Dashboard',page_icon='🛒',layout='wide')
st.title('🛒 Retail Customer Intelligence')
st.caption('RFM · Cohort retention · Sales · Campaigns · Linear regression')
if not (OUT/'analysis_report.json').exists():
    import sys
    sys.path.insert(0,str(ROOT))
    from src.analysis import run_analysis
    with st.spinner('Generating reproducible SYNTHETIC demo on first launch...'):
        run_analysis(ROOT, 'demo')
rep=json.loads((OUT/'analysis_report.json').read_text(encoding='utf-8'))
if rep['source']=='demo': st.warning('SYNTHETIC DEMO: all numbers below are fictional demonstration outputs.')
else: st.info('Original retailer data. This is not a website traffic data source.')
def read(n): return pd.read_csv(OUT/(n+'.csv'))
monthly=read('monthly_metrics');departments=read('department_monthly')
segments=read('rfm_segments');retention=read('cohort_retention')
campaigns=read('campaign_metrics');coefs=read('ml_coefficients')
k=rep['kpis'];a,b,c,d=st.columns(4)
a.metric('Observed sales',f"{k['revenue']:,.0f}")
b.metric('AOV',f"{k['average_basket_value']:.2f}")
c.metric('Households',f"{k['active_households']:,}")
d.metric('Repeat share',f"{k['repeat_household_share']:.1%}")
lo,hi=int(monthly.period_30d.min()),int(monthly.period_30d.max())
pr=st.slider('Observation period (30-day blocks)',lo,hi,(lo,hi))
filtered=monthly[monthly.period_30d.between(*pr)]
left,right=st.columns(2)
with left: st.plotly_chart(px.line(filtered,x='period_30d',y='revenue',markers=True,title='Net sales over time'),use_container_width=True)
with right: st.plotly_chart(px.line(filtered,x='period_30d',y='aov',markers=True,title='Average basket value'),use_container_width=True)
left,right=st.columns(2)
with left:
    st.subheader('Department mix')
    choices=st.multiselect('Departments',sorted(departments.DEPARTMENT.unique()),default=sorted(departments.DEPARTMENT.unique())[:5])
    df=departments[departments.DEPARTMENT.isin(choices)&departments.period_30d.between(*pr)]
    st.plotly_chart(px.area(df,x='period_30d',y='revenue',color='DEPARTMENT'),use_container_width=True)
with right:
    st.subheader('RFM segments')
    st.plotly_chart(px.bar(segments,x='segment',y='households',color='segment'),use_container_width=True)
st.subheader('Cohort retention (missing cells are not yet observed)')
max_age=int(retention.age.max());age=st.slider('Maximum follow-up periods',0,max_age,min(6,max_age))
heat=retention[retention.age<=age].pivot(index='cohort',columns='age',values='retention_rate')
st.plotly_chart(px.imshow(heat,zmin=0,zmax=1,aspect='auto',title='30-day block retention'),use_container_width=True)
left,right=st.columns(2)
with left:
    st.subheader('Campaign coupon redemption')
    st.plotly_chart(px.bar(campaigns,x='CAMPAIGN',y='redeemer_rate',color='DESCRIPTION'),use_container_width=True)
with right:
    st.subheader('Next 30-day spend forecast')
    st.write(f"LinearRegression R²: **{rep['model']['r2']:.3f}**, MAE: **{rep['model']['mae']:.2f}**, baseline MAE: **{rep['model']['baseline_mae']:.2f}**")
    st.plotly_chart(px.bar(coefs.sort_values('standardized_coefficient'),x='standardized_coefficient',y='feature',orientation='h'),use_container_width=True)
st.subheader('Hypothetical economics — NOT measured CAC or ROI')
m,cost,new=st.columns(3)
margin=m.slider('Assumed contribution margin %',5,70,30,5)/100
spend=cost.number_input('Assumed acquisition cost total',min_value=0.0,value=1000.0,step=100.0)
new_customers=new.number_input('Assumed new households',min_value=1,value=50)
sales=st.number_input('Assumed incremental sales',min_value=0.0,value=5000.0,step=500.0)
roi=(sales*margin-spend)/spend if spend else None
st.write(f'Scenario CAC: **{spend/new_customers:.2f}** | Scenario ROI: **{roi:.1%}**' if roi is not None else 'Scenario ROI: undefined if spend = 0')
st.caption('No marketing spend, COGS, attribution, site sessions or causal uplift is available in the actual source. Sliders are hypothetical.')
st.subheader('Hypothesis and data quality audit');st.json({'hypothesis':rep['hypothesis'],'audit':rep['audit']})
