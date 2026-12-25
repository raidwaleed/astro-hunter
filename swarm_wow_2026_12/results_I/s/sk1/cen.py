import json,re,sys,numpy as np
names=[]
src=open('integ.py').read()
head=src.split('rng=np.random')[0]; f1=src[src.index('def el2xv'):src.index('S=[]')]
sys.argv=['x','census','1',sys.argv[1],'ias15','4','0'];exec(head)
D=json.load(open('ret.json'));ep0=2461200.5 if False else 2459965.5
P=json.load(open('planets.json'))[str(ep0)];ep=ep0;exec(f1);S=[];keep=[]
for x in D['data']:
    try:
        if int(x[9])<30 or int(x[11])<60: continue
        e,q,tp,Om,w,i=map(float,x[2:8]);pd=2*np.pi*(q/(1-e))**1.5/K;tp+=round((ep-tp)/pd)*pd
        S.append(el2xv(e,q,tp,Om,w,i));keep.append(x[0].strip())
    except TypeError: pass
S=np.array(S);N=len(S);sun=np.array(P['10']);null=0;X=S;print(N,flush=True);json.dump(keep,open('census_names.json','w'))
exec(src[src.index('res={}'):])
