from pathlib import Path
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parent
I=P/'inputs'; O=P/'outputs'
O.mkdir(exist_ok=True)
x=pd.read_csv(I/'comparison_monthly_panel.csv',dtype={'hs4':str})
f=x[x.hs4.isin(['0808','0809'])].copy()
f['month']=pd.PeriodIndex(f.month,freq='M')
assert len(f)==4704 and not f.duplicated(['hs4','destination','month']).any()
assert f.groupby(['hs4','destination']).size().eq(84).all()
assert f.quantity_unit.eq('kg').all() and f[['usd_thousands','quantity']].notna().all().all()
assert f[['usd_thousands','quantity']].ge(0).all().all()
R='Federatia Rusa';B='Belarus';K='Kazahstan';U='Ucraina'
groups={'2014 bloc':[R,B,K],'Russia+Belarus':[R,B],'Russia+Kazakhstan':[R,K],'bloc+Ukraine':[R,B,K,U]}
f['region']=np.select([f.destination.eq(R),f.destination.isin([B,K])],['Russia','Belarus+Kazakhstan'],'Outside')
def window(h,start,end,col,exclude_july=False):
    z=f[(f.hs4==h)&f.month.between(pd.Period(start),pd.Period(end))]
    if exclude_july: z=z[z.month.dt.month!=7]
    return z.groupby('destination')[col].sum()
def conc(z,g):
    s=z/z.sum()
    c=(s*s).sum(); reg=s.reindex(g,fill_value=0).sum()
    cross=reg*reg-(s.reindex(g,fill_value=0)**2).sum()
    return np.array([c,c+cross,reg,cross])
# Each period matches seasonal calendar. Two-year baseline average of complete prior cycles (2010–2012), or repeated latest year.
windows=[('acute','2014-08','2015-01','2013-08','2014-01'),
         ('year1','2014-08','2015-07','2013-08','2014-07'),
         ('year2','2015-08','2016-07','2013-08','2014-07'),
         ('pooled','2014-08','2016-07','2013-08','2014-07'),
         ('year1_nojul','2014-08','2015-07','2013-08','2014-07'),
         ('year2_nojul','2015-08','2016-07','2013-08','2014-07'),
         ('pooled_nojul','2014-08','2016-07','2013-08','2014-07')]
rows=[]; pers=[]; scen=[]; recov=[]
for h in ['0808','0809']:
 for name,ps,pe,bs,be in windows:
  for col in ['usd_thousands','quantity']:
   drop_july=name.endswith('_nojul')
   post=window(h,ps,pe,col,drop_july)
   ma=pd.period_range(bs,be,freq='M')
   prior=window(h,bs,be,col,drop_july)*(len(pd.period_range(ps,pe,freq='M'))/len(ma))
   older=pd.concat([window(h,str(pd.Period(bs)-12*i),str(pd.Period(be)-12*i),col,drop_july) for i in [1,2,3]],axis=1).mean(axis=1)*(len(pd.period_range(ps,pe,freq='M'))/len(ma))
   for baseline,pre in [('latest',prior),('older',older)]:
    for label,g in groups.items():
     a=conc(pre,g);b=conc(post,g);delta=b-a
     assert np.isclose(delta[1],delta[0]+delta[3])
     rows.append([h,name,col,baseline,label,*a,*b,*delta,delta[3]/(-delta[0]) if delta[0]<0 else np.nan])
    sums=lambda z: np.array([z.get(R,0),z.reindex([B,K],fill_value=0).sum(),z.drop([R,B,K],errors='ignore').sum()])
    a=sums(pre);b=sums(post);d=b-a
    recov.append([h,name,col,baseline,*a,*b,*d,d[1]/-d[0] if d[0]<0 else np.nan,d[2]/-d[0] if d[0]<0 else np.nan])
    # sensitivity assuming direct Russia and outside shipments remain final in their respective regions; only BK leakage varies.
    for leakage in [0,.1,.25,.5,.75,1]:
     scen.append([h,name,col,baseline,leakage,(b[0]+(1-leakage)*b[1])/b.sum(),a[:2].sum()/a.sum()])
  # Persistent external destination criterion: >= 1% of total in both post years and >= 1% relative to own annual aggregate, report both years.
for h in ['0808','0809']:
 for col in ['usd_thousands','quantity']:
  z0=window(h,'2013-08','2014-07',col)
  z1=window(h,'2014-08','2015-07',col)
  z2=window(h,'2015-08','2016-07',col)
  for c in z0.index:
   p0,p1,p2=z0[c]/z0.sum(),z1[c]/z1.sum(),z2[c]/z2.sum()
   pers.append([h,col,c,c not in [R,B,K],z0[c],z1[c],z2[c],p0,p1,p2,p1>=.01 and p2>=.01,p0<.01 and p1>=.01 and p2>=.01])
cols=['hs4','window','measure','baseline','group']+[f'{p}_{m}' for p in ['pre','post','delta'] for m in ['country_hhi','group_hhi','region_share','within_cross_term']]+['attenuation_fraction']
pd.DataFrame(rows,columns=cols).to_csv(O/'concentration_decomposition.csv',index=False)
pd.DataFrame(pers,columns=['hs4','measure','destination','outside_bloc','pre','year1','year2','pre_share','year1_share','year2_share','persistent_material','new_persistent_material']).to_csv(O/'persistent_markets.csv',index=False)
pd.DataFrame(scen,columns=['hs4','window','measure','baseline','assumed_BK_leakage_fraction','scenario_post_region_share','observed_pre_region_share']).to_csv(O/'final_region_scenarios.csv',index=False)
pd.DataFrame(recov,columns=['hs4','window','measure','baseline']+[f'{p}_{r}' for p in ['pre','post','delta'] for r in ['Russia','BK','Outside']]+['BK_offset_fraction','outside_offset_fraction']).to_csv(O/'route_accounting.csv',index=False)
# Historical no-policy forecasts: identical August-Jan season each year. All preceding same season(s), no post information.
# Two pre-period forecasting rules: last year's same season and mean of all available earlier same seasons; actual placebo errors kept unpooled and signed.
z=f.groupby(['hs4','region','month'])[['usd_thousands','quantity']].sum()
def season(h,r,y,c):
    return z.loc[h,r].loc[pd.Period(f'{y}-08'):pd.Period(f'{y+1}-01'),c].sum()
fore=[]
for h in ['0808','0809']:
 for r in ['Russia','Belarus+Kazakhstan','Outside']:
  for c in ['usd_thousands','quantity']:
   for y in range(2011,2015):
    hist=[season(h,r,k,c) for k in range(2010,y)]
    actual=season(h,r,y,c)
    for method,pred in [('last_season',hist[-1]),('historical_mean',np.mean(hist)),('historical_median',np.median(hist))]:
     fore.append([h,r,c,y,'policy' if y==2014 else 'placebo',method,pred,actual,actual-pred,(actual-pred)/pred if pred>0 else np.nan,min(hist),max(hist)])
d=pd.DataFrame(fore,columns=['hs4','region','measure','season_start','type','forecast_rule','forecast','actual','error','relative_error','historical_min','historical_max'])
d.to_csv(O/'seasonal_forecast_backtest.csv',index=False)
check=[]
for keys,w in d.groupby(['hs4','region','measure','forecast_rule']):
    p=w[w.type=='placebo']; o=w[w.type=='policy'].iloc[0]
    check.append([*keys,o.forecast,o.actual,o.error,o.relative_error,p.error.abs().max(),abs(o.error)>p.error.abs().max(),p.relative_error.abs().max(),abs(o.relative_error)>p.relative_error.abs().max(),o.actual<o.historical_min,o.actual>o.historical_max])
pd.DataFrame(check,columns=['hs4','region','measure','forecast_rule','forecast','actual','error','relative_error','max_abs_placebo_error','outside_abs_placebo','max_abs_relative_placebo','outside_relative_placebo','below_all_prior','above_all_prior']).to_csv(O/'forecast_diagnostics.csv',index=False)
# Export concentration for every 12-month August-July cycle, prior and post, for non-overlapping calendar-matched validation.
hist=[]
for h in ['0808','0809']:
 for c in ['usd_thousands','quantity']:
  for y in range(2010,2016):
   v=window(h,f'{y}-08',f'{y+1}-07',c)
   for label,g in groups.items():
    a=conc(v,g)
    hist.append([h,c,y,label,*a,v.sum()])
pd.DataFrame(hist,columns=['hs4','measure','season_start','group','country_hhi','group_hhi','region_share','within_cross_term','total']).to_csv(O/'historical_concentration.csv',index=False)
print('Completed',len(rows),'concentration specifications,',len(fore),'forecast comparisons; exact identity checks passed.')
