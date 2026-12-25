import pandas as pd, json, time, subprocess, os, fcntl
k=pd.read_parquet('targets.parquet')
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
