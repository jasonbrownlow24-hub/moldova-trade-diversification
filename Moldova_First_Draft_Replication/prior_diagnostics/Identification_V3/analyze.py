from pathlib import Path
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parent; I=P/'inputs'; O=P/'outputs'; O.mkdir(exist_ok=True)
x=pd.read_csv(I/'russian_fruit_trade_matrices.csv')
assert len(x)==16 and not x.duplicated(['MY','product']).any()
assert x.groupby('product').MY.agg(list).apply(lambda a:a==list(range(2008,2016))).all()
assert x[['Moldova','China','Chile','world']].gt(0).all().all()
assert x[['Moldova','China','Chile','Belarus','Serbia','Azerbaijan']].sum(axis=1).le(x.world).all()
# verify overlapping values from the older replication tables (not independent authentication).
prior=pd.read_csv(I/'prior_russian_imports.csv')
for _,r in prior[prior['product'].eq('apple')].iterrows():
    cur=x[x['product'].eq('apple')&x.MY.eq(r.MY)].iloc[0]
    for old,new in [('World','world'),('Moldova','Moldova'),('China','China'),('Belarus','Belarus'),('Serbia','Serbia'),('Azerbaijan','Azerbaijan')]:
        if pd.notna(r[old]): assert r[old]==cur[new]
# reported Russia import market shares and unlisted residual bounds; no imputation.
ap=x[x['product'].eq('apple')].copy()
ap['Belarus_lower']=ap.Belarus.fillna(0)
ap['Belarus_upper']=ap.Belarus.fillna(ap.unlisted)
ap['Belarus_lower_share']=ap.Belarus_lower/ap.world
ap['Belarus_upper_share']=ap.Belarus_upper/ap.world
ap['Moldova_share']=ap.Moldova/ap.world
assert ap.loc[ap.MY.eq(2013),'Belarus_lower_share'].iloc[0] > ap.loc[ap.MY.lt(2013),'Belarus_upper_share'].max()
ap.to_csv(O/'apple_market_share_bounds.csv',index=False)
# balanced complete exporters for 2 products and 8 marketing years
a=x.melt(id_vars=['product','MY','world'],value_vars=['Moldova','China','Chile'],var_name='exporter',value_name='tonnes')
assert len(a)==48 and a.tonnes.gt(0).all()
a['share']=a.tonnes/a.world
a.to_csv(O/'balanced_panel.csv',index=False)
p=a.pivot(index='MY',columns=['exporter','product'],values='tonnes')
ratio={c:np.log(p[c,'apple']/p[c,'grape']) for c in ['Moldova','China','Chile']}
rat=pd.DataFrame(ratio)
# difference-in-difference-in-differences in logs, both comparator-specific and equal-weighted geometric mean.
records=[]; diagnostics=[]
for c in ['China','Chile','equal_weight']:
    k=rat.Moldova-(rat[c] if c!='equal_weight' else rat[['China','Chile']].mean(axis=1))
    for y in range(2008,2016):
        records.append([c,y,k.loc[y],k.loc[y]-k.loc[2013],np.exp(k.loc[y]-k.loc[2013])-1])
    # One-year changes in pre and onset; two-year changes compared with earlier two-year changes
    for h in [1,2]:
        past=k.loc[:2013].diff(h).dropna()
        obs=k.loc[2013+h]-k.loc[2013]
        diagnostics.append([c,h,obs,np.exp(obs)-1,past.abs().max(),abs(obs)>past.abs().max(),past.min(),past.max()])
pd.DataFrame(records,columns=['comparator','MY','log_relative_apple_grape','event_log_relative_to_2013','event_ratio_change']).to_csv(O/'log_DDD_events.csv',index=False)
pd.DataFrame(diagnostics,columns=['comparator','horizon_years','onset_log_change','onset_ratio_change','max_abs_pre_change','exceeds_pre_abs','min_pre_change','max_pre_change']).to_csv(O/'log_DDD_diagnostic.csv',index=False)
# Out-of-sample validation using 2008–11 pre-only fit for 2012–13; extrapolation as robustness (constant vs linear).
hold=[]
for c in ['China','Chile','equal_weight']:
    k=rat.Moldova-(rat[c] if c!='equal_weight' else rat[['China','Chile']].mean(axis=1))
    for cutoff in [2011,2013]:
        train=k.loc[:cutoff]
        for model in ['constant','linear']:
            pred=(lambda y:float(train.mean())) if model=='constant' else (lambda y:float(np.polyval(np.polyfit(train.index-2008,train.values,1),y-2008)))
            for y in [cutoff+1,cutoff+2]:
                hold.append([c,cutoff,model,y,float(k.loc[y]),pred(y),float(k.loc[y])-pred(y)])
pd.DataFrame(hold,columns=['comparator','training_end','rule','MY','actual_log_gap','prediction','error']).to_csv(O/'pre_holdout_forecasts.csv',index=False)
# Saturated pairwise fixed effects + Moldova × apple × event year, base 2013.
# Pairwise FE eliminate common exporter-year and product-year factors, but not exporter-product-year shocks.
# Analytical log DDD equals log model (equal-weight donor).
# PPML optimizes conditional mean of positive tonnes; scale by 1000 for numerical stability (same maximizer).
n=len(a); base=2013
blocks=[np.ones(n)];names=['intercept']
exp=['China','Chile']; prod=['grape']; yrs=[y for y in range(2008,2016) if y!=base]
for c in exp:blocks.append(a.exporter.eq(c));names.append('exporter_'+c)
for p0 in prod:blocks.append(a['product'].eq(p0));names.append('product_'+p0)
for y in yrs:blocks.append(a.MY.eq(y));names.append('year_'+str(y))
for c in exp:
 for p0 in prod:blocks.append(a.exporter.eq(c)&a['product'].eq(p0));names.append('exp_prod_'+c+'_'+p0)
for c in exp:
 for y in yrs:blocks.append(a.exporter.eq(c)&a.MY.eq(y));names.append('exp_year_'+c+'_'+str(y))
for p0 in prod:
 for y in yrs:blocks.append(a['product'].eq(p0)&a.MY.eq(y));names.append('prod_year_'+p0+'_'+str(y))
for y in yrs:blocks.append(a.exporter.eq('Moldova')&a['product'].eq('apple')&a.MY.eq(y));names.append('event_'+str(y))
X=np.column_stack(blocks).astype(float); assert np.linalg.matrix_rank(X)==X.shape[1]
Y=a.tonnes.values/1000
beta=np.linalg.lstsq(X,np.log(Y),rcond=None)[0]
def fun(b):
 eta=X@b; mu=np.exp(eta)
 return np.sum(mu-Y*eta),X.T@(mu-Y)
# BFGS precision loss can occur near optimum; verify actual gradient and use Newton refinements.
b=beta.copy()
for _ in range(100):
 eta=X@b; mu=np.exp(eta);g=X.T@(mu-Y);H=X.T@(mu[:,None]*X)
 if np.max(np.abs(g))<1e-8:break
 step=np.linalg.solve(H,g); loglik=fun(b)[0]; t=1
 while t>1e-8 and fun(b-t*step)[0]>loglik+1e-9:t*=.5
 b-=t*step
assert np.max(np.abs(fun(b)[1]))<1e-6
fe=[]
for y in range(2008,2016):
 l=beta[names.index('event_'+str(y))] if y!=base else 0
 q=b[names.index('event_'+str(y))] if y!=base else 0
 fe.append([y,l,np.exp(l)-1,q,np.exp(q)-1])
pd.DataFrame(fe,columns=['MY','log_FE','log_FE_ratio_change','PPML_FE','PPML_ratio_change']).to_csv(O/'high_dimensional_FE_diagnostic.csv',index=False)
assert np.allclose([r[1] for r in fe], [r[3] for r in records if r[0]=='equal_weight'])
print('48 observations; fixed effect design rank',np.linalg.matrix_rank(X),'of',X.shape[1],'; PPML score max',np.max(np.abs(fun(b)[1])))
print(pd.DataFrame(fe,columns=['MY','log_FE','log_FE_ratio_change','PPML_FE','PPML_ratio_change']).round(3).to_string(index=False))
print(pd.DataFrame(diagnostics,columns=['comparator','horizon','onset','ratio_change','max_pre_abs','exceeds_pre','min_pre','max_pre']).round(3).to_string(index=False))
print(ap[['MY','Moldova_share','Belarus_lower_share','Belarus_upper_share']].round(4).to_string(index=False))
