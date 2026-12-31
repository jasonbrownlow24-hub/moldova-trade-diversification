from pathlib import Path
import pandas as pd
P=Path(__file__).resolve().parent
I=P/'inputs'; O=P/'outputs'
pairs=[('FAS apple/grape','russian_fruit_trade_matrices.csv','usda_retranscription.csv','inputs'),('FAS apple/pear corridor','prior_russian_imports.csv','usda_corridor_retranscription.csv','inputs'),('World Bank table 3','external_apple_plum.csv','wb_retranscription.csv','outputs'),('AGROinform figures 18 and 20','external_selected_routes.csv','farm_retranscription.csv','outputs')]
res=[]
for label,old,new,location in pairs:
 a=pd.read_csv((I if location=='inputs' else O)/old);b=pd.read_csv(I/new)
 a=a[b.columns]
 pd.testing.assert_frame_equal(a,b,check_dtype=False)
 cols=b.select_dtypes('number').columns.drop(['MY','year'],errors='ignore')
 n=b[cols].notna().sum().sum();bl=b[cols].isna().sum().sum()
 res.append({'source':label,'rows':len(b),'numeric_cells_compared':n,'unlisted_cells_confirmed':bl,'discrepancies':0})
pd.DataFrame(res).to_csv(O/'source_transcription_audit.csv',index=False)
print(pd.DataFrame(res).to_string(index=False))
