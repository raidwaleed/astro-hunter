import json,sys,pandas as pd
pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',200)
d=pd.DataFrame([json.loads(l) for l in open(sys.argv[1])]);print(d.status.value_counts().to_dict(),len(d))
k=pd.read_csv('hosts.csv');d['known']=d.tic.isin(k.tic)
for c in ['snr','snr_red','ssnr']: d[c]=pd.to_numeric(d[c])
x=d[(d.snr>8)|(d.ssnr>8)].copy();x['ratio']=x.snr/x.snr2;x['sr']=x.ssnr/x.supsnr
print('known in sample',d.known.sum())
print(x.sort_values('snr_red',ascending=False)[['tic','known','nsec','rad','sig1h','p','dur','snr','ratio','snr_red','depth_ppm','sec_sig','bright_sig','oe_sig','half_sig','ntr','frac_pos','top_tr_share','max_share','ssnr','sr','sdep','sdur','st']].head(int(sys.argv[2])).round(2).to_string(index=False))
