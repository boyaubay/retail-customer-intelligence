"""Deterministic SYNTHETIC fixtures in dunnhumby The Complete Journey schema."""
from pathlib import Path
import numpy as np
import pandas as pd

def create_demo_data(folder, households=350, seed=42):
    folder=Path(folder); folder.mkdir(parents=True,exist_ok=True)
    g=np.random.default_rng(seed)
    prod=pd.DataFrame({'PRODUCT_ID':range(10001,10221),'MANUFACTURER':g.integers(1,40,220),
      'DEPARTMENT':g.choice(['GROCERY','PRODUCE','MEAT','DAIRY','BAKERY','DRUG GM'],220),
      'BRAND':g.choice(['National','Private'],220),'COMMODITY_DESC':g.choice(['STAPLES','SNACKS','DRINKS','FRESH','CLEANING'],220),
      'SUB_COMMODITY_DESC':'DEMO','CURR_SIZE_OF_PRODUCT':'1 EA'})
    prod.to_csv(folder/'product.csv',index=False)
    ids=np.arange(1,households+1)
    demo=pd.DataFrame({'household_key':ids,'AGE_DESC':g.choice(['25-34','35-44','45-54','55-64','65+'],households),
     'MARITAL_STATUS_CODE':g.choice(['A','B','U'],households),'INCOME_DESC':g.choice(['15-24K','35-49K','50-74K','75-99K'],households),
     'HOMEOWNER_DESC':'Unknown','HH_COMP_DESC':'Unknown','HOUSEHOLD_SIZE_DESC':'2','KID_CATEGORY_DESC':'None/Unknown'})
    demo.loc[g.random(households)<.36].to_csv(folder/'hh_demographic.csv',index=False)
    cd=pd.DataFrame({'DESCRIPTION':['TypeA','TypeB','TypeC','TypeA','TypeB','TypeC'],
       'CAMPAIGN':[1,2,3,4,5,6],'START_DAY':[85,180,278,384,479,581],
       'END_DAY':[129,224,322,428,523,625]})
    cd.to_csv(folder/'campaign_desc.csv',index=False)
    camp=[]
    for c in range(1,7):
        for h in g.choice(ids,size=int(households*.38),replace=False):
            camp.append((int(h),c,str(cd.loc[c-1,'DESCRIPTION'])))
    camp=pd.DataFrame(camp,columns=['household_key','CAMPAIGN','DESCRIPTION'])
    camp.to_csv(folder/'campaign_table.csv',index=False)
    coupon=pd.DataFrame({'COUPON_UPC':np.arange(900001,900007),'PRODUCT_ID':prod.PRODUCT_ID[:6],'CAMPAIGN':range(1,7)})
    coupon.to_csv(folder/'coupon.csv',index=False)
    red=[]
    for row in camp.itertuples(index=False):
        if g.random()<.15: red.append((row.household_key,int(cd.loc[row.CAMPAIGN-1,'START_DAY']+g.integers(1,35)),900000+row.CAMPAIGN,row.CAMPAIGN))
    pd.DataFrame(red,columns=['household_key','DAY','COUPON_UPC','CAMPAIGN']).to_csv(folder/'coupon_redempt.csv',index=False)
    rows=[]; basket=500000; intensity=g.lognormal(0,.48,households)
    for i,h in enumerate(ids):
        first=int(g.integers(1,170)); stop=int(g.choice([711,711,711,g.integers(290,610)]))
        prob=min(.18,.060*intensity[i])
        for day in range(first,stop+1):
            if g.random()>=prob: continue
            basket+=1; count=min(9,1+int(g.poisson(2)))
            discount=float(g.choice([0,0,0,.05,.10,.15]))
            for p in g.choice(prod.PRODUCT_ID.to_numpy(),size=count):
                q=int(g.choice([1,1,1,2,3])); gross=float(g.lognormal(1.3,.65)*q)
                rows.append((int(h),basket,day,int(p),q,round(gross*(1-discount),2),int(10+h%8),
                             round(-gross*discount,2),int(g.integers(800,2159)),(day-1)//7+1,0,0))
    cols=['household_key','BASKET_ID','DAY','PRODUCT_ID','QUANTITY','SALES_VALUE','STORE_ID',
          'RETAIL_DISC','TRANS_TIME','WEEK_NO','COUPON_DISC','COUPON_MATCH_DISC']
    tx=pd.DataFrame(rows,columns=cols)
    # deliberate duplication for audit demonstration
    pd.concat([tx,tx.iloc[[0]]],ignore_index=True).to_csv(folder/'transaction_data.csv',index=False)
    return len(tx)+1

def ensure_demo(root):
    folder=Path(root)/'data'/'demo'
    if not (folder/'transaction_data.csv').exists(): return create_demo_data(folder)
    return None
