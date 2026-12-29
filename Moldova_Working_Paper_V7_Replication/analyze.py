from pathlib import Path
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent; I=P/'inputs'; O=P/'outputs'; F=P/'figures'
x=pd.read_csv(I/'comparison_monthly_panel.csv',dtype={'hs4':str})
# Reconstruct all 60,900 records independently from the raw NBS extraction.
raw=pd.read_csv(I/'moldova_comparison_domestic_raw.csv',sep=';',header=None,dtype=str,keep_default_na=False,encoding='utf-8-sig')
months=pd.period_range('2010-01','2016-12',freq='M')
assert raw.iloc[0,5::2].replace('',np.nan).ffill().astype(int).tolist()==[m.year for m in months]
assert raw.iloc[2,5::2].eq('Cantitatea').all() and raw.iloc[2,6::2].eq('mii USD').all()
def num(a):return pd.to_numeric(a.str.replace('–','0').str.replace(' ','').str.replace('\xa0','').str.replace(',','.'),errors='raise')
records=[]
for _,row in raw.iloc[3:].iterrows():
 h=row.iloc[3].split(' - ')[0]
 if len(h)!=4 or not h.isdigit():continue
 for m,q,v in zip(months,num(row.iloc[5::2]),num(row.iloc[6::2])):records.append((h,row.iloc[0],str(m),q,v))
a=pd.DataFrame(records,columns=['hs4','destination','month','q','v'])
z=a.merge(x,on=['hs4','destination','month'],validate='one_to_one',how='outer',indicator=True)
assert len(z)==60900 and z._merge.eq('both').all()
assert np.allclose(z.q,z.quantity,atol=1e-10,rtol=0,equal_nan=True) and np.allclose(z.v,z.usd_thousands,atol=1e-10,rtol=0,equal_nan=True)
pd.DataFrame([{'raw_rows':len(a),'matched_rows':len(z),'quantity_discrepancies':0,'value_discrepancies':0}]).to_csv(O/'raw_audit.csv',index=False)
x=x[x.hs4.isin(['0808','0809'])].copy(); x['date']=pd.to_datetime(x.month); x['year']=x.date.dt.year; x['m']=x.date.dt.month; x['season']=x.year-(x.m<7); x['tonnes']=x.quantity/1000
assert len(x)==4704 and not x.duplicated(['month','hs4','destination']).any() and x[['quantity','usd_thousands']].notna().all().all()
EU={'Austria','Belgia','Bulgaria','Cehia','Cipru','Croatia','Danemarca','Estonia','Finlanda','Franta','Germania','Grecia','Irlanda','Italia','Letonia','Lituania','Luxemburg','Malta','Olanda','Polonia','Portugalia','Regatul Unit al Marii Britanii si Irlandei de Nord','Romania','Slovacia','Slovenia','Spania','Suedia','Ungaria'}
group={'Federatia Rusa':'Russia','Belarus':'Belarus','Kazahstan':'Kazakhstan'}
x['route']=x.destination.map(group).fillna(pd.Series(np.where(x.destination.isin(EU),'EU28','Other'),index=x.index))
routes=['Russia','Belarus','Kazakhstan','EU28','Other']
x['region']=x.route.isin(routes[:3])
def window(y,typ):
 if typ=='Aug-Jun':return x[(x.season==y)&(x.m!=7)]
 if typ=='Aug-Jan':return x[(x.season==y)&((x.m>=8)|(x.m==1))]
 if typ=='Calendar':return x[x.year==y]
 if typ=='Aug-Dec':return x[(x.year==y)&(x.m>=8)]
 if typ=='Jul-Jun':return x[x.season==y]
rows=[];con=[];uv=[]
for typ,ys in [('Aug-Jun',range(2010,2016)),('Aug-Jan',range(2010,2016)),('Calendar',range(2010,2017)),('Aug-Dec',range(2010,2017)),('Jul-Jun',range(2010,2016))]:
 for y in ys:
  for hs,g in window(y,typ).groupby('hs4'):
   for route in routes+['World']:
    z=g if route=='World' else g[g.route==route]
    q=z.tonnes.sum();v=z.usd_thousands.sum()
    rows.append([typ,y,hs,route,q,v,q/g.tonnes.sum(),v/g.usd_thousands.sum(),v/q if q else np.nan])
   for basis in ['tonnes','usd_thousands']:
    a=g.groupby(['destination','region'])[basis].sum()
    s=a/a.sum(); S=s[s.index.get_level_values('region')].sum(); hr=(s[s.index.get_level_values('region')]/S).pow(2).sum() if S else np.nan
    ho=(s[~s.index.get_level_values('region')]/(1-S)).pow(2).sum() if S<1-1e-12 else np.nan
    hc=s.pow(2).sum(); hg=S*S+s[~s.index.get_level_values('region')].pow(2).sum(); assert np.isclose(hc,S*S*hr+(1-S)**2*ho) or np.isnan(ho)
    con.append([typ,y,hs,basis,S,hc,hr,ho,hg,1/hc,1/hg,1/hr if hr else np.nan,1/ho if ho else np.nan])
   # destination-level UV and support; do not treat missing quantity as zero unit value
   for dest,z in g.groupby('destination'):
    q=z.tonnes.sum();v=z.usd_thousands.sum();uv.append([typ,y,hs,dest,q,v,v/q if q>0 else np.nan])
r=pd.DataFrame(rows,columns=['window','year','hs4','route','tonnes','usd_thousands','quantity_share','value_share','usd_per_kg'])
c=pd.DataFrame(con,columns=['window','year','hs4','basis','S','country_HHI','within_HHI','outside_HHI','grouped_HHI','effective_country','effective_grouped','effective_within','effective_outside'])
u=pd.DataFrame(uv,columns=['window','year','hs4','destination','tonnes','usd_thousands','usd_per_kg'])
for name,t in [('route_seasons',r),('concentration',c),('destination_unit_values',u)]:t.to_csv(O/f'{name}.csv',index=False)
# matched month, route and product unit values; quantity-weighted pooled, same month/route support
a=x.groupby(['hs4','season','m','route'])[['tonnes','usd_thousands']].sum().reset_index();a['uv']=a.usd_thousands/a.tonnes.replace(0,np.nan)
b=a[a.season==2013].set_index(['hs4','m','route'])
m=[]
for y in [2014,2015]:
 for (hs,route),g in a[(a.season==y)&(a.m!=7)].groupby(['hs4','route']):
  j=g.set_index(['hs4','m','route']).join(b[['uv','tonnes']],rsuffix='_pre')
  j=j[(j.uv>0)&(j.uv_pre>0)&(j.tonnes>=1)&(j.tonnes_pre>=1)]
  if len(j):
   ch=np.log(j.uv/j.uv_pre); w=j.tonnes_pre
   m.append([y,hs,route,len(j),np.exp(np.average(ch,weights=w))-1,np.exp(ch.median())-1,w.sum(),j.tonnes.sum()])
pd.DataFrame(m,columns=['year','hs4','route','matched_months','baseline_weighted_geometric_change','median_change','pre_tonnes_supported','post_tonnes_supported']).to_csv(O/'matched_month_uv.csv',index=False)
# concentration of shipment times as proxy, not shelf life (calendar 2010–13)
t=x[x.year.between(2010,2013)].groupby(['hs4','year','m']).tonnes.sum().reset_index();t['share']=t.tonnes/t.groupby(['hs4','year']).tonnes.transform('sum')
s=t.groupby(['hs4','year']).apply(lambda z:pd.Series({'month_hhi':sum(z.share**2),'top_three_share':z.share.nlargest(3).sum(),'jul_oct_share':z[z.m.between(7,10)].share.sum()}),include_groups=False)
s.reset_index().to_csv(O/'pre_ship_seasonality.csv',index=False)
# Historical distribution of product contrast in extra-regional share and quantities: levels not estimates of treatment
h=c[(c.window=='Aug-Jun')&(c.basis=='tonnes')].pivot(index='year',columns='hs4',values='S');h['gap_outside_0809_minus_0808']=h['0808']-h['0809'];h['change_gap']=h.gap_outside_0809_minus_0808.diff();h.to_csv(O/'historical_gap.csv')
# external data (published table 3; calendar years; keep separate from NBS sample)
ext=pd.DataFrame([['apple',2013,196711,3312,474],['apple',2014,118744,1646,613],['plum',2013,29126,399,134],['plum',2014,24451,4154,786]],columns=['product','year','world_tonnes','eu_tonnes','eu_value_thousand_usd'])
ext['eu_share']=ext.eu_tonnes/ext.world_tonnes;ext['eu_usd_per_kg']=ext.eu_value_thousand_usd/ext.eu_tonnes;ext.to_csv(O/'external_apple_plum.csv',index=False)
# selected bilateral quantities, 2018 FARM charts: transcription of published series, not full HS6 panel
farm=pd.DataFrame([['apple','Romania',1524,474,39],['apple','Russia',31582,19801,107051],['apple','Belarus',64252,53685,22662],['plum','Romania',3572,4382,4947],['plum','Russia',1579,3755,25195],['plum','Belarus',17441,10390,2101]],columns=['product','route','2014','2015','2016']);farm.to_csv(O/'external_selected_routes.csv',index=False)
# accounting comparison matched July–June; apple-only displacement context
im=pd.read_csv(I/'prior_russian_imports.csv');ap=im[(im['product']=='apple')&(im.MY<=2014)].set_index('MY').copy(); ap['Other_unlisted_or_listed']=ap.World-ap[['Belarus','Moldova','Serbia','China','Azerbaijan','Poland']].sum(axis=1);ap[['World','Belarus','Moldova','Serbia','China','Azerbaijan','Poland','Other_unlisted_or_listed']].diff().to_csv(O/'russian_apple_supplier_changes.csv')
rr=r[(r.window=='Jul-Jun')&(r.hs4=='0808')&(r.route=='Belarus')].set_index('year').tonnes
imp=im[im.MY.isin([2013,2014,2015])].groupby('MY').Belarus.sum()
bounds=pd.DataFrame({'mda_BLR_tonnes':rr.loc[2013:2015],'russian_BLR_apple_pear_tonnes':imp});bounds['change_mda']=bounds.mda_BLR_tonnes.diff();bounds['change_rus']=bounds.russian_BLR_apple_pear_tonnes.diff();bounds['increment_ratio']=bounds.change_mda/bounds.change_rus;bounds['level_ratio']=bounds.mda_BLR_tonnes/bounds.russian_BLR_apple_pear_tonnes;bounds.index.name='MY';bounds.to_csv(O/'bounds.csv')
# plots
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.17,'axes.axisbelow':True})
colors=['#234b70','#b56c35','#d7ad70','#3d8b7d','#606a74']
fig,axs=plt.subplots(1,2,figsize=(9,3.4),sharey=True)
for ax,hs in zip(axs,['0808','0809']):
 z=r[(r.window=='Aug-Jun')&(r.hs4==hs)&(r.year>=2010)&(r.route!='World')].pivot(index='year',columns='route',values='quantity_share')
 base=np.zeros(len(z))
 for k,clr in zip(routes,colors):v=z[k].values*100;ax.bar(np.arange(len(z)),v,bottom=base,color=clr,label=k);base+=v
 ax.set_xticks(np.arange(len(z)),[f'{i%100}/{(i+1)%100:02}' for i in z.index]);ax.axvline(3.5,color='gray',ls=':');ax.set_title('HS '+hs);ax.set_ylim(0,100)
axs[0].set_ylabel('Share of recorded export weight (%)');fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',ncol=5,frameon=False);fig.tight_layout(rect=[0,.10,1,1]);fig.savefig(F/'route_shares.png',dpi=210);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(9,3.2),sharey=True)
for ax,hs in zip(axs,['0808','0809']):
 z=r[(r.window=='Aug-Dec')&(r.hs4==hs)&(r.year>=2010)&(r.route!='World')].pivot(index='year',columns='route',values='tonnes')/1000
 base=np.zeros(len(z))
 for k,clr in zip(routes,colors):v=z[k].values;ax.bar(z.index,v,bottom=base,color=clr,label=k);base+=v
 ax.axvline(2013.5,color='gray',ls=':');ax.set_title('HS '+hs);ax.set_xticks(z.index,[str(i)[2:] for i in z.index])
axs[0].set_ylabel('Aug–Dec export weight (thousand t)');fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',ncol=5,frameon=False);fig.tight_layout(rect=[0,.10,1,1]);fig.savefig(F/'late_reopening.png',dpi=210);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(9,3.3),sharey=True)
for ax,hs in zip(axs,['0808','0809']):
 z=r[(r.window=='Aug-Jun')&(r.hs4==hs)&(r.route.isin(['Russia','Belarus','EU28','World']))]
 for k,clr in zip(['Russia','Belarus','EU28','World'],[colors[0],colors[1],colors[3],'#444444']):
  v=z[z.route==k];ax.plot(v.year,v.usd_per_kg,marker='o',label=k,color=clr)
 ax.axvline(2013.5,color='gray',ls=':');ax.set_title('HS '+hs);ax.set_xticks(range(2010,2016),[f'{i%100}/{(i+1)%100:02}' for i in range(2010,2016)])
axs[0].set_ylabel('Nominal USD/kg');fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False);fig.tight_layout(rect=[0,.10,1,1]);fig.savefig(F/'unit_values.png',dpi=210);plt.close(fig)
print('focal records',len(x),'all checks pass')
print(r[(r.window=='Aug-Jun')&(r.year>=2013)].round(3).to_string(index=False))
print(c[(c.window=='Aug-Jun')&(c.year>=2013)&(c.basis=='tonnes')].round(3).to_string(index=False))
print('AugDec');print(r[(r.window=='Aug-Dec')&(r.year>=2013)&(r.route=='World')].round(3).to_string(index=False));print(c[(c.window=='Aug-Dec')&(c.year>=2013)&(c.basis=='tonnes')].round(3).to_string(index=False))
print('matched months');print(pd.read_csv(O/'matched_month_uv.csv').round(3).to_string(index=False))
print(s.round(3));print(h.round(4));print(bounds)

# Symmetric shift-share accounting on five mutually exclusive route groups.
# All five routes have positive tonnage in the three matched full seasons.
ss=[]; totals=[]
for hs in ['0808','0809']:
 a=r[(r.window=='Aug-Jun')&(r.hs4==hs)&(r.year==2013)&(r.route!='World')].set_index('route')
 for y in [2014,2015]:
  b=r[(r.window=='Aug-Jun')&(r.hs4==hs)&(r.year==y)&(r.route!='World')].set_index('route').reindex(a.index)
  s,t=a.quantity_share,b.quantity_share;u,v=a.usd_per_kg,b.usd_per_kg
  assert (a.tonnes>0).all() and (b.tonnes>0).all()
  assert np.isclose(s.sum(),1) and np.isclose(t.sum(),1)
  base=(s*u).sum();end=(t*v).sum();within=(s+t)/2*(v-u);mix=(u+v)/2*(t-s)
  # Two polar orderings allocate the interaction differently.
  within_base=s*(v-u);mix_post=v*(t-s);within_post=t*(v-u);mix_base=u*(t-s)
  # Center mix contributions by the average world UV. Does not change their sum.
  mix_centered=((u+v)/2-(base+end)/2)*(t-s)
  for w,m in [(within,mix),(within_base,mix_post),(within_post,mix_base),(within,mix_centered)]:assert np.isclose(w.sum()+m.sum(),end-base)
  for route in a.index:
   ss.append([hs,y,route,s[route],t[route],u[route],v[route],within[route],mix[route],mix_centered[route],within[route]/base*100,mix[route]/base*100,mix_centered[route]/base*100])
  for label,w,m in [('symmetric',within,mix),('within_first',within_base,mix_post),('composition_first',within_post,mix_base)]:
   totals.append([hs,y,label,base,end,(end-base)/base*100,w.sum()/base*100,m.sum()/base*100])
pd.DataFrame(ss,columns=['hs4','year','route','share_before','share_after','uv_before','uv_after','within_dollar_per_kg','mix_dollar_per_kg','centered_mix_dollar_per_kg','within_pp','mix_pp','centered_mix_pp']).to_csv(O/'shift_share_route.csv',index=False)
pd.DataFrame(totals,columns=['hs4','year','method','uv_before','uv_after','total_pct_change','within_pp','mix_pp']).to_csv(O/'shift_share_total.csv',index=False)
# Explicit outside-route panels for the small EU and other categories. Same scale across products within rows.
for win,years,unit,denom,filename in [('Aug-Jun',range(2010,2016),'Share of total weight (%)',100,'route_shares.png'),('Aug-Dec',range(2010,2017),'Export weight (thousand t)',.001,'late_reopening.png')]:
 fig,axs=plt.subplots(2,2,figsize=(9,4.65),sharex='col',sharey='row')
 for j,hs in enumerate(['0808','0809']):
  z=r[(r.window==win)&(r.hs4==hs)&(r.year.isin(years))&(r.route!='World')].pivot(index='year',columns='route',values='quantity_share' if win=='Aug-Jun' else 'tonnes')*denom
  pos=np.arange(len(z));bas=np.zeros(len(z))
  for k,clr in zip(routes,colors):
   vals=z[k].values;axs[0,j].bar(pos,vals,bottom=bas,label=k,color=clr,width=.76);bas+=vals
  axs[0,j].set_title('HS '+hs)
  for k,clr,marker in [('EU28',colors[3],'o'),('Other','#606a74','s')]:axs[1,j].plot(pos,z[k],label=k,color=clr,marker=marker,lw=1.8)
  for i in range(2):axs[i,j].axvline(3.5,color='gray',ls=':');axs[i,j].set_xticks(pos,[f'{y%100}/{(y+1)%100:02}' if win=='Aug-Jun' else str(y) for y in z.index])
 axs[0,0].set_ylabel(unit);axs[1,0].set_ylabel('EU and other only\n'+('(% of total)' if win=='Aug-Jun' else '(thousand t)'))
 if win=='Aug-Jun':axs[0,0].set_ylim(0,100)
 fig.legend(*axs[0,0].get_legend_handles_labels(),loc='lower center',ncol=5,frameon=False)
 fig.tight_layout(rect=[0,.085,1,1]);fig.savefig(F/filename,dpi=220);plt.close(fig)
