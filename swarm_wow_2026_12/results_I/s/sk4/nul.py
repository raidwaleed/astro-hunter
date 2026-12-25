from per import *
n=int(sys.argv[1]);rng=np.random.default_rng(5)
try: o=pd.read_pickle(f'o{n}.pkl')
except: o=prep(load(n)); o.to_pickle(f'o{n}.pkl')
T=o.t.max()-o.t.min(); fs=np.arange(18,30,.3/T); P=scan(o,fs); print(n,len(o),'18-30 c/d peaks',[(float(a),float(b)) for a,b in peaks(fs,P,len(o),5)])
r=[]
o['nt']=o.t.round(0)
for k in range(int(sys.argv[2])):
    # scramble whole nights: shift each night's residual block onto another night's times keeps within-night correlation -> here random time offset per night (0-1 h)
    q=o.copy(); off=dict(zip(o.nt.unique(),rng.uniform(0,2/24,o.nt.nunique()))); q['t']=q.t+q.nt.map(off); r.append(lp(scan(q,fs),len(q)).min())
print('  night-shift null best lp',np.round(r,1))
