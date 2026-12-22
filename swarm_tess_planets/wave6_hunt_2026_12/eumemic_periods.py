import csv,gzip,glob,os,sys,re
csv.field_size_limit(10**9)
Q={}
for l in open(sys.argv[1]):
    a,b=l.split();Q[int(a)]=float(b)
hit={}
for f in glob.glob('/home/user/eumemic/exoplanets/**/*.csv*',recursive=True):
    o=gzip.open(f,'rt',errors='ignore') if f.endswith('.gz') else open(f,errors='ignore')
    r=csv.reader(o);h=[c.strip().lower() for c in next(r,[])]
    ti=[i for i,c in enumerate(h) if c in('tic','tic_id','ticid')];pi=[i for i,c in enumerate(h) if c in('p','p_d','period','period_d','per')]
    if not ti:continue
    for w in r:
        try:t=int(float(w[ti[0]]))
        except Exception:continue
        if t in Q:
            for k in pi or [None]:
                try:v=float(w[k])
                except Exception:v=None
                m=next((x for x in(1/3,.5,1,2,3) if v and abs(v/(Q[t]*x)-1)<1e-3),None)
                hit.setdefault(t,{}).setdefault((round(v,4) if v else None,'x%.2f'%m if m else '-'),set()).add(os.path.basename(f)[:26])
for t in Q:print(t,round(Q[t],4),{k:sorted(v)[:4] for k,v in sorted(hit.get(t,{}).items(),key=str)[:6]})
