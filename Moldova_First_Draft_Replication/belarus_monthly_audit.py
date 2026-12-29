"""Monthly HS0808 Belarus reporting and influence checks; inputs are NBS aggregates."""
from pathlib import Path
import pandas as pd
import numpy as np
P=Path(__file__).resolve().parent
x=pd.read_csv(P/'inputs/comparison_monthly_panel.csv',dtype={'hs4':str})
x=x.loc[(x.hs4=='0808')&(x.destination=='Belarus')].copy()
assert x.quantity_unit.str.lower().eq('kg').all()
x['usd']=x.usd_thousands*1000
x['unit_value']=x.usd/x.quantity.replace(0,np.nan)
x['month_number']=x.month.str[-2:].astype(int)
x['season']=x.month.str[:4].astype(int)-(x.month_number<7)
x=x[x.season.isin([2013,2014,2015])&(x.month_number!=7)].copy()
assert len(x)==33 and not x.month.duplicated().any()
# Directly recheck each archived cell against the original source export.
raw=pd.read_csv(P/'inputs/moldova_comparison_domestic_raw.csv',sep=';',header=None,dtype=str,keep_default_na=False,encoding='utf-8-sig')
r=raw[(raw[0]=='Belarus')&raw[3].str.startswith('0808 - ')]
assert len(r)==1
months=pd.period_range('2010-01','2016-12',freq='M').astype(str).tolist()
def parse(v): return float(v.replace('–','0').replace(' ','').replace('\xa0','').replace(',','.'))
for a in x.itertuples():
 i=months.index(a.month)
 assert np.isclose(parse(r.iloc[0,5+2*i]),a.quantity,rtol=0,atol=1e-9)
 assert np.isclose(parse(r.iloc[0,6+2*i]),a.usd_thousands,rtol=0,atol=1e-9)
assert ((x.quantity==0)==(x.usd==0)).all()
assert (x.quantity>=0).all() and (x.usd>=0).all()
pre=x[x.season==2013].set_index('month_number').unit_value
x['baseline_uv']=x.month_number.map(pre)
x['matched_change_pct']=100*(x.unit_value/x.baseline_uv-1)
res=[]
for y,z in x.groupby('season'):
 q=z.quantity.sum();v=z.usd.sum()
 x.loc[z.index,'volume_share']=z.quantity/q
 x.loc[z.index,'leave_one_month_out_uv']=(v-z.usd)/(q-z.quantity)
 pos=x.loc[z.index].query('quantity>0')
 drop=z[~z.month_number.isin([1,2])]
 res.append(dict(season=y,quantity_kg=q,usd=v,pooled_uv=v/q,positive_months=len(pos),
 min_uv=pos.unit_value.min(),max_uv=pos.unit_value.max(),
 leave_one_out_min=pos.leave_one_month_out_uv.min(),leave_one_out_max=pos.leave_one_month_out_uv.max(),
 jan_feb_share=z[z.month_number.isin([1,2])].quantity.sum()/q,
 nov_feb_share=z[z.month_number.isin([11,12,1,2])].quantity.sum()/q,
 excluding_jan_feb_uv=drop.usd.sum()/drop.quantity.sum(),
 positive_zero_mismatches=0,raw_cells_checked=2*len(z)))
x.to_csv(P/'outputs/belarus_monthly_audit.csv',index=False)
pd.DataFrame(res).to_csv(P/'outputs/belarus_monthly_summary.csv',index=False)
print(pd.DataFrame(res).to_string(index=False))
