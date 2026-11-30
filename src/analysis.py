"""Retail customer analytics; original CSV shape from dunnhumby The Complete Journey."""
from pathlib import Path
import json
import sqlite3
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score

FILENAMES={'transactions':'transaction_data.csv','products':'product.csv','campaigns':'campaign_table.csv',
           'campaign_desc':'campaign_desc.csv','redemptions':'coupon_redempt.csv','demographics':'hh_demographic.csv'}
NEEDED=['household_key','BASKET_ID','DAY','PRODUCT_ID','QUANTITY','SALES_VALUE','WEEK_NO','RETAIL_DISC']

def read_sources(folder):
    folder=Path(folder)
    missing=[file for file in FILENAMES.values() if not (folder/file).exists()]
    if missing: raise FileNotFoundError(f'Missing {missing}; download original source or run the demo generator.')
    raw={key:pd.read_csv(folder/file,low_memory=False) for key,file in FILENAMES.items()}
    assert set(NEEDED).issubset(raw['transactions'].columns), 'Transaction schema mismatch'
    return raw

def clean_sources(raw):
    tx=raw['transactions'].copy(); n0=len(tx)
    dups=int(tx.duplicated().sum()); tx=tx.drop_duplicates()
    for name in NEEDED: tx[name]=pd.to_numeric(tx[name],errors='coerce')
    miss=int(tx[NEEDED].isna().any(axis=1).sum());tx=tx.dropna(subset=NEEDED)
    invalid=(tx.QUANTITY<=0)|(tx.SALES_VALUE<=0)|(tx.DAY<=0)
    invalid_count=int(invalid.sum());tx=tx.loc[~invalid].copy()
    for key in ['household_key','BASKET_ID','DAY','PRODUCT_ID','QUANTITY','WEEK_NO']:
        tx[key]=tx[key].astype('int64')
    tx['period_30d']=((tx.DAY-1)//30).astype('int32')
    products=raw['products'].copy().drop_duplicates('PRODUCT_ID')
    products['PRODUCT_ID']=pd.to_numeric(products['PRODUCT_ID'],errors='coerce')
    products=products.dropna(subset=['PRODUCT_ID']);products['PRODUCT_ID']=products.PRODUCT_ID.astype('int64')
    for col in ['DEPARTMENT','BRAND']: products[col]=products[col].fillna('Unknown').astype(str)
    tx=tx.merge(products[['PRODUCT_ID','DEPARTMENT','BRAND']],how='left',on='PRODUCT_ID',validate='many_to_one')
    tx[['DEPARTMENT','BRAND']]=tx[['DEPARTMENT','BRAND']].fillna('Unknown')
    baskets=tx.groupby(['household_key','BASKET_ID'],as_index=False).agg(DAY=('DAY','min'),
          period_30d=('period_30d','min'),revenue=('SALES_VALUE','sum'),items=('QUANTITY','sum'),
          line_items=('PRODUCT_ID','size'))
    # original precision kept to avoid dropping tenths/cents
    audit={'raw_rows':n0,'duplicates_removed':dups,'missing_critical_removed':miss,
          'non_positive_removed':invalid_count,'clean_rows':len(tx),'baskets':len(baskets),
          'households':int(tx.household_key.nunique()),'max_day':int(tx.DAY.max()),
          'data_loss_pct':round(100*(n0-len(tx))/max(1,n0),3)}
    return tx,baskets,products,audit

def compute_kpis(tx,baskets):
    rev=float(tx.SALES_VALUE.sum());n=len(baskets); h=int(baskets.household_key.nunique())
    last_day=int(tx.DAY.max());frequencies=baskets.groupby('household_key').size()
    return dict(revenue=round(rev,2),baskets=n,active_households=h,
       average_basket_value=round(rev/n,2),observed_revenue_per_household=round(rev/h,2),historical_ltv_proxy=round(rev/h,2),
       repeat_household_share=round(float((frequencies>=2).mean()),4),
       recent_30d_active_households=int(baskets.loc[baskets.DAY>last_day-30,'household_key'].nunique()),
       gross_margin=None,cac=None,marketing_roi=None,web_conversion=None)

def cohort_retention(baskets,horizon=8):
    purchases=baskets[['household_key','period_30d']].drop_duplicates()
    first=purchases.groupby('household_key').period_30d.min().rename('cohort')
    purchases=purchases.join(first,on='household_key');purchases['age']=purchases.period_30d-purchases.cohort
    size=first.value_counts().rename_axis('cohort').reset_index(name='cohort_size')
    count=purchases.groupby(['cohort','age']).household_key.nunique().reset_index(name='retained')
    idx=pd.MultiIndex.from_product([sorted(first.unique()),range(horizon+1)],names=['cohort','age']).to_frame(index=False)
    result=idx.merge(size,on='cohort').merge(count,on=['cohort','age'],how='left')
    last_complete_period=(int(baskets.DAY.max())//30)-1 if 'DAY' in baskets.columns else int(baskets.period_30d.max())
    result=result.loc[result.cohort+result.age<=last_complete_period].copy()
    result['retained']=result.retained.fillna(0).astype(int)
    result['retention_rate']=result.retained/result.cohort_size
    return result

def rfm_segments(baskets):
    last=int(baskets.DAY.max())
    h=baskets.groupby('household_key').agg(last_purchase=('DAY','max'),first_purchase=('DAY','min'),
         frequency=('BASKET_ID','size'),monetary=('revenue','sum')).reset_index()
    h['recency']=last-h.last_purchase
    for col,scores in [('recency',[5,4,3,2,1]),('frequency',[1,2,3,4,5]),('monetary',[1,2,3,4,5])]:
        h[col[0]+'_score' if col!='recency' else 'r_score']=pd.qcut(h[col].rank(method='first'),5,labels=scores).astype(int)
    # Explicit standard r/f/m aliases
    h['f_score']=pd.qcut(h.frequency.rank(method='first'),5,labels=[1,2,3,4,5]).astype(int)
    h['m_score']=pd.qcut(h.monetary.rank(method='first'),5,labels=[1,2,3,4,5]).astype(int)
    h['segment']=np.select([(h.r_score>=4)&(h.f_score>=4),
             (h.r_score>=3)&(h.f_score>=3),(h.r_score<=2)&(h.f_score>=3),
             (h.r_score<=2)&(h.f_score<=2)],
            ['Champions','Loyal','At risk','Hibernating'],default='Potential')
    return h

def campaign_metrics(raw):
    campaign=raw['campaigns'][['household_key','CAMPAIGN']].dropna().drop_duplicates().copy()
    redemption=raw['redemptions'][['household_key','CAMPAIGN']].dropna().drop_duplicates().copy()
    redemption['redeemed']=1
    joined=campaign.merge(redemption,on=['household_key','CAMPAIGN'],how='left',validate='one_to_one')
    joined['redeemed']=joined.redeemed.fillna(0).astype(int)
    by=joined.groupby('CAMPAIGN',as_index=False).agg(targeted=('household_key','size'),redeemed=('redeemed','sum'))
    by['redeemer_rate']=by.redeemed/by.targeted
    by=by.merge(raw['campaign_desc'][['CAMPAIGN','DESCRIPTION']].drop_duplicates('CAMPAIGN'),on='CAMPAIGN',how='left')
    return by,joined

def test_hypothesis(rfm,pairs):
    red=pairs.groupby('household_key').redeemed.max().reset_index()
    compare=rfm[['household_key','monetary']].merge(red,on='household_key',how='inner')
    a=compare.loc[compare.redeemed==1,'monetary'].to_numpy()
    b=compare.loc[compare.redeemed==0,'monetary'].to_numpy()
    if min(len(a),len(b))<3: return {'error':'Not enough observations'}
    t=stats.ttest_ind(a,b,equal_var=False);u=stats.mannwhitneyu(a,b,alternative='two-sided')
    return {'group_a_n':len(a),'group_b_n':len(b),'mean_redeemers':round(float(a.mean()),2),
       'mean_nonredeemers':round(float(b.mean()),2),'welch_t':round(float(t.statistic),4),
       'welch_p':float(t.pvalue),'mannwhitney_u':float(u.statistic),'mannwhitney_p':float(u.pvalue),
       'conclusion':'Association detected' if t.pvalue<.05 else 'Insufficient evidence of a mean difference',
       'caveat':'Observational / selection bias. Not causal uplift.'}

def train_forecast(baskets,tx,pairs,campaign_descriptions=None):
    boundary=int(baskets.DAY.max())-30
    past=baskets.loc[baskets.DAY<=boundary]
    future=baskets.loc[baskets.DAY>boundary].groupby('household_key').revenue.sum().rename('next_30d_spend')
    features=past.groupby('household_key').agg(last_day=('DAY','max'),first_day=('DAY','min'),
       frequency=('BASKET_ID','size'),monetary=('revenue','sum'),avg_basket=('revenue','mean')).reset_index()
    features['recency']=boundary-features.last_day;features['tenure']=boundary-features.first_day+1
    discounts=tx.loc[tx.DAY<=boundary].groupby('household_key').RETAIL_DISC.sum().rename('retail_discount')
    features=features.join(discounts,on='household_key')
    past_pairs=pairs
    if campaign_descriptions is not None:
        available=set(campaign_descriptions.loc[campaign_descriptions.START_DAY<=boundary,'CAMPAIGN'])
        past_pairs=pairs.loc[pairs.CAMPAIGN.isin(available)]
    contacts=past_pairs.groupby('household_key').CAMPAIGN.nunique().rename('num_campaigns')
    features=features.join(contacts,on='household_key').join(future,on='household_key')
    features[['num_campaigns','next_30d_spend']]=features[['num_campaigns','next_30d_spend']].fillna(0)
    features['discount_ratio']=(-features.retail_discount/features.monetary.clip(lower=.01)).clip(0,4)
    features['purchase_rate']=features.frequency/features.tenure.clip(lower=1)*30
    cols=['frequency','monetary','avg_basket','recency','tenure','discount_ratio','purchase_rate','num_campaigns']
    features[cols]=features[cols].fillna(0)
    if len(features)<25: raise ValueError('Need at least 25 households to fit model')
    Xtr,Xtest,ytr,ytest=train_test_split(features[cols],features.next_30d_spend,test_size=.25,random_state=42)
    model=make_pipeline(StandardScaler(),LinearRegression());model.fit(Xtr,ytr)
    predictions=np.clip(model.predict(Xtest),0,None)
    baseline=np.full(len(ytest),ytr.mean())
    rep={'r2':round(float(r2_score(ytest,predictions)),4),
         'mae':round(float(mean_absolute_error(ytest,predictions)),4),
         'baseline_mae':round(float(mean_absolute_error(ytest,baseline)),4),
         'train_households':len(Xtr),'test_households':len(Xtest),'cutoff_day':boundary,
         'target':'Household net spend in next 30 observed days','model':'StandardScaler + LinearRegression'}
    weights=pd.DataFrame({'feature':cols,'standardized_coefficient':model.named_steps['linearregression'].coef_})
    prediction=pd.DataFrame({'actual':ytest.to_numpy(),'prediction':predictions})
    return rep,weights,prediction,features

def build_sqlite(baskets,tx,raw,path):
    with sqlite3.connect(path) as cx:
        baskets.to_sql('baskets',cx,if_exists='replace',index=False)
        tx[['household_key','BASKET_ID','period_30d','PRODUCT_ID','DEPARTMENT','SALES_VALUE','QUANTITY']].to_sql('line_items',cx,if_exists='replace',index=False)
        raw['products'][['PRODUCT_ID','DEPARTMENT','COMMODITY_DESC']].drop_duplicates('PRODUCT_ID').to_sql('products',cx,if_exists='replace',index=False)
        raw['campaigns'][['household_key','CAMPAIGN']].drop_duplicates().to_sql('campaigns',cx,if_exists='replace',index=False)
        raw['redemptions'][['household_key','CAMPAIGN']].drop_duplicates().to_sql('redemptions',cx,if_exists='replace',index=False)
        cx.executescript('CREATE INDEX IF NOT EXISTS idx_household ON baskets(household_key);'
                         'CREATE INDEX IF NOT EXISTS idx_items ON line_items(BASKET_ID);')

def run_analysis(root,source='demo'):
    root=Path(root).resolve()
    if source=='demo':
        from src.demo_data import ensure_demo
        ensure_demo(root)
    folder=root/'data'/('demo' if source=='demo' else 'raw')
    raw=read_sources(folder);tx,baskets,products,audit=clean_sources(raw)
    kpis=compute_kpis(tx,baskets);retention=cohort_retention(baskets)
    rfm=rfm_segments(baskets);camp,pairs=campaign_metrics(raw);hyp=test_hypothesis(rfm,pairs)
    ml,coefs,preds,features=train_forecast(baskets,tx,pairs,raw['campaign_desc'])
    monthly=baskets.groupby('period_30d',as_index=False).agg(revenue=('revenue','sum'),
               baskets=('BASKET_ID','size'),households=('household_key','nunique'))
    monthly['aov']=monthly.revenue/monthly.baskets
    departments=tx.groupby(['period_30d','DEPARTMENT'],as_index=False).agg(revenue=('SALES_VALUE','sum'),units=('QUANTITY','sum'))
    segments=rfm.groupby('segment',as_index=False).agg(households=('household_key','size'),
                 revenue=('monetary','sum'),average_revenue=('monetary','mean'))
    out=root/'outputs';out.mkdir(exist_ok=True)
    for name,frame in {'monthly_metrics':monthly,'department_monthly':departments,
              'cohort_retention':retention,'rfm_customers':rfm,'rfm_segments':segments,
              'campaign_metrics':camp,'ml_coefficients':coefs,'ml_predictions':preds}.items():
        frame.to_csv(out/(name+'.csv'),index=False)
    report={'mode':'SYNTHETIC DEMO - NOT REAL INSIGHTS' if source=='demo' else 'DUNNHUMBY ORIGINAL',
            'source':source,'audit':audit,'kpis':kpis,'hypothesis':hyp,'model':ml,
            'limitations':['No actual CAC, ROI, COGS or website traffic','Sequential day index, not calendar',
                          'Observed cumulative revenue is not true future LTV','Campaign association is not causal uplift']}
    (out/'analysis_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    build_sqlite(baskets,tx,raw,out/'retail_analytics.sqlite')
    return {'raw':raw,'transactions':tx,'baskets':baskets,'audit':audit,'kpis':kpis,
        'retention':retention,'rfm':rfm,'campaigns':camp,'pairs':pairs,'hypothesis':hyp,
        'ml':ml,'ml_coefs':coefs,'ml_predictions':preds,'ml_features':features,
        'monthly':monthly,'departments':departments,'segments':segments,'reports':report,'output_dir':out}
