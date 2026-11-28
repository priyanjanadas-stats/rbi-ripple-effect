from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats
P=Path(__file__).resolve().parent
p=pd.read_csv(P/'prices.csv',parse_dates=['Date']).set_index('Date').sort_index()
e=pd.read_csv(P/'events.csv',parse_dates=['date'])
assert p.index.is_unique and e.date.is_unique and (p.min()>0).all()
r=p.pct_change(fill_method=None)*100
a=r.iloc[:,:6].sub(r['Nifty 50'],axis=0)
rows=[]
for ev in e.itertuples():
 i=p.index.get_loc(ev.date)
 for w in [0,1,3]:
  for j,bank in enumerate(a.columns):
   z=a[bank].iloc[i-w:i+w+1]
   rows.append([ev.date,ev.decision,ev.change_bps,w,bank,'Public' if j<3 else 'Private',z.sum(min_count=2*w+1),((p[bank].iloc[i+w]/p[bank].iloc[i-w-1])-(p['Nifty 50'].iloc[i+w]/p['Nifty 50'].iloc[i-w-1]))*100])
d=pd.DataFrame(rows,columns=['date','decision','change_bps','window','bank','sector','car_pct','compounded_difference_pct']);assert d.car_pct.notna().all();d.to_csv(P/'event_returns.csv',index=False)
results=[]
for w,g in d.groupby('window'):
 for metric in ['car_pct','compounded_difference_pct']:
  for sample,h in [('all',g),('exclude_2020',g[g.date.dt.year!=2020])]:
   x=h.groupby(['date','sector'])[metric].mean().unstack(); both=x.mean(axis=1); diff=x.Public-x.Private
   for name,v in [('All banks',both),('Public minus private',diff)]:
    t=stats.ttest_1samp(v,0); ci=t.confidence_interval();results.append([w,metric,sample,name,len(v),v.mean(),ci.low,ci.high,t.pvalue])
   c=stats.pearsonr(e.set_index('date').loc[both.index,'change_bps'],both);results.append([w,metric,sample,'Correlation',len(both),c.statistic,*c.confidence_interval(),c.pvalue])
out=pd.DataFrame(results,columns=['window','metric','sample','test','n','estimate','ci_low','ci_high','p']);out.to_csv(P/'tests.csv',index=False)
g=d[d.window==1];g.groupby('sector').car_pct.agg(['count','mean','std','var','skew',pd.Series.kurt]).to_csv(P/'descriptive.csv');g.groupby('decision').car_pct.agg(['count','mean','std']).to_csv(P/'decision_summary.csv');print(out[(out.metric=='car_pct') & (out['sample']=='all')].to_string(index=False));print(out[(out.window==1)&(out['sample']=='exclude_2020')].to_string(index=False))
