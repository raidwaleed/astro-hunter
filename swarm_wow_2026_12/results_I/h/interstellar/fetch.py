import pandas as pd, json, time, subprocess, os, fcntl, urllib.parse
d=pd.read_parquet('sel.parquet')
d['inva']=(1-d.e)/d.q
k=d[(d.inva<1.5e-3)]
print(len(k),k.two_body.value_counts(dropna=False).to_dict(), k.sigma_e.isna().sum())
k=k[k.sigma_e.notna()].copy()
prio=['1I','2I','3I','1980 E1','2024 L5']
k['p']=[0 if any(p in str(n) for p in ['1980 E1','2017 U1','Borisov','2025 N1','2024 L5']) else 1 for n in k.full_name]
k['yr']=k.last_obs.astype(str).str[:4]
k=k.sort_values(['p','yr'],ascending=[True,False]); k.to_parquet('targets.parquet'); print(len(k),k['class'].value_counts().to_dict())
L=open('../../shared/horizons.lock','a')
for s in k.spkid.astype(str):
    f=f'dl/{s}.json'
    if os.path.exists(f): continue
    for t in range(5):
        fcntl.flock(L,2)
        r=subprocess.run(['curl','-s','-m','40','-A','Mozilla/5.0 research-script',f'https://ssd-api.jpl.nasa.gov/sbdb.api?spk={s}&cov=mat&full-prec=true'],capture_output=True,text=True).stdout
        fcntl.flock(L,8)
        try:
            j=json.loads(r)
            if 'orbit' in j: open(f,'w').write(r); break
            print(s,r[:200],flush=True)
        except Exception: pass
        time.sleep(3*(t+1))
    else: print('FAIL',s,flush=True)
    time.sleep(.15)
print('done',flush=True)
