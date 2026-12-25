# every local list of known or claimed signals, by star number and by position with a matching period
import pandas as pd,numpy as np,glob,sys
sys.path.insert(0,'/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12')
import vet
p=pd.read_pickle('w7/pass.pkl');H=(.25,1/3,.5,1,2,3,4)
hm=lambda a,b:next((round(k,2) for k in H if a>0 and abs(a/b/k-1)<.004),None)
sep=lambda d,ra,de:3600*np.hypot((ra-d.ra)*np.cos(np.radians(d.dec)),de-d.dec)
k=vet.known_objects('w7/cat');r=pd.read_csv('raven/nsfp09_table.csv',low_memory=False)
E=[]
for n in('ttc','prsa'):
    for l in open(f'cat/{n}.tsv'):
        q=[a.strip() for a in l.split('\t')];i=(1,2,4) if n=='ttc' else (2,3,9)
        try:E.append((float(q[i[0]]),float(q[i[1]]),float(q[i[2]]),'EB-'+n))
        except(ValueError,IndexError):pass
E=pd.DataFrame(E,columns=['ra','dec','p','src']);print('lists',len(k),len(r),len(E))
G={f.split('/')[-1][:-9]:set(map(int,open(f).read().split())) for f in glob.glob('gh3/*__*_tics.txt')};T=set(open('tce_tics.txt').read().split());eu=set(map(int,open('cat/eumemic_tics.txt').read().split()))
out={}
for d in p.itertuples():
    h=[]
    for q,name in((k,None),(r,'RAVEN'),(E,None)):
        s=sep(d,q.ra,q.dec)
        for o in q[s<90].itertuples():
            per=getattr(o,'p',None) or getattr(o,'bls_per',0);m=hm(per,d.p)
            if m: h.append(f"{name or o.src}:{getattr(o,'name','')}@{s[o.Index]:.0f}\" x{m}")
    h+=[f'GH:{n}' for n,v in G.items() if d.tic in v]+(['TCE'] if str(d.tic) in T else [])+(['eumemic'] if d.tic in eu else [])
    out[d.tic]=h
p['lists']=p.tic.map(out);p.to_pickle('w7/pass_lists.pkl')
for d in p.sort_values('snr_red',ascending=False).itertuples():
    if d.lists: print(d.tic,round(d.p,4),d.lists)
print('no match in any list',(p.lists.map(len)==0).sum(),'of',len(p))
