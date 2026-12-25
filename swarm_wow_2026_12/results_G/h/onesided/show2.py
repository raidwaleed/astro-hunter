"""comb statistic + pairs not at harmonics/half harmonics"""
import json,glob,numpy as np,pandas as pd,sys
from corefast import vscore
def filt(x):
    pk=np.array(x['pk']).reshape(-1,3);fo=1/x['P'];T=x['T'];
    if len(pk)<2: return pk
    f=pk[:,0]/fo;fr=np.abs(f*2-np.round(f*2))/2*fo
    return pk[fr>1.2/T]
def p2(pk,fo,T,n=600,seed=3):
    if len(pk)<2: return 0,1
    S=vscore(pk,[fo],T)[0]
    if S==0: return 0,1
    g=np.random.default_rng(seed);x=fo*g.uniform(.6,1.6,2*n)
    for q in (1,.5,2,1.5,2/3.,4/3.,.75): x=x[np.abs(x-q*fo)>1/T]
    z=vscore(pk,x[:n],T);return S,(1+np.sum(z>=S))/(1+len(z[:n]))
if __name__=='__main__':
    D={}
    for f in glob.glob('ebs_*.jsonl'):
        for l in open(f): d=json.loads(l);D[d['tic']]=d
    P=pd.read_csv('poolA.csv').set_index('tic');R=[];N=[]
    nt=[0,0];np_=0
    for d in D.values():
        q=[]
        for x in d['res']:
            pk=filt(x);
            S,p=p2(pk,1/x['P'],x['T']);q.append((S,p,len(pk)))
            if len(pk)>=2: 
                nt[0]+=1;g=np.random.default_rng(d['tic']);S2,pp=p2(pk,1/x['P']*g.choice([.83,.89,1.13,1.19]),x['T'],200);nt[1]+=pp<.01;N.append(pp);np_+=p<.01
        if q and min(a[1] for a in q)<.01: R.append((sum(a[1]<.01 for a in q),sum(a[0] for a in q),d,q))
    print('stars',len(D),'LCs with>=2 usable peaks',nt[0],'pass p<.01 true P',np_,'wrong P',nt[1])
    R.sort(key=lambda r:(-r[0],-r[1]))
    for n,S,d,q in R[:int(sys.argv[1]) if len(sys.argv)>1 else 40]:
        x=d['res'][int(np.argmax([a[0] for a in q]))];fo=1/x['P'];pk=filt(x);h=d['h']
        print(n,d['tic'],P.name.get(d['tic']),'P%.4f'%x['P'],'T',h['teff'] and int(h['teff']),h['tmag'] and round(h['tmag'],1),'cr',h['crowd'] and round(h['crowd'],2),'lc%.3f'%x['lc'],[(round(a[0],1),round(a[1],3),a[2]) for a in q],'|',' '.join('%.2f:%.2f:%.2f'%(u[0],u[1]*1e3,(u[0]/fo)%1) for u in pk[:9]))
