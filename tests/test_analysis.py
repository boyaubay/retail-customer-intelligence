import tempfile
from pathlib import Path
from src.demo_data import create_demo_data
from src.analysis import read_sources,clean_sources,cohort_retention,campaign_metrics,run_analysis
import pandas as pd

def test_cleaning():
    with tempfile.TemporaryDirectory() as folder:
        create_demo_data(folder,households=50)
        tx,baskets,_,audit=clean_sources(read_sources(folder))
        assert audit['duplicates_removed']>=1
        assert tx.SALES_VALUE.gt(0).all()
        assert baskets.BASKET_ID.is_unique
        assert abs(tx.SALES_VALUE.sum()-baskets.revenue.sum())<.000001

def test_cohort_right_censoring():
    data=pd.DataFrame({'household_key':[1,1,2], 'period_30d':[0,1,1]})
    r=cohort_retention(data,3)
    assert (r.loc[r.age==0,'retention_rate']==1).all()
    assert (r.cohort+r.age<=1).all()

def test_campaign_denominator():
    with tempfile.TemporaryDirectory() as folder:
        create_demo_data(folder,households=60)
        metrics,pairs=campaign_metrics(read_sources(folder))
        assert metrics.redeemer_rate.between(0,1).all()
        assert not pairs.duplicated(['household_key','CAMPAIGN']).any()

def test_full_pipeline():
    with tempfile.TemporaryDirectory() as folder:
        result=run_analysis(folder,'demo')
        assert result['kpis']['baskets']>0
        assert result['ml']['mae']>=0
        assert (Path(folder)/'outputs'/'retail_analytics.sqlite').is_file()
