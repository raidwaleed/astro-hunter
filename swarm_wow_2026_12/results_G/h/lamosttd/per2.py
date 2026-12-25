import os
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
import per;from per import *
per.grid=lambda T:np.arange(1/(1.5*T),2.2,0.2/T)
if __name__=='__main__':
    q=pd.read_csv('mrs_gaia.csv');q['sG']=q.radial_velocity_error*np.sqrt(2*q.rv_nb_transits/np.pi);q['rat']=q.sG/q.sd
    un=q.sol.isna()&q.lia_p.isna();A=q[un&(q.rat>.4)&(q.dv2>38)&~q.phot_variable_best_class.isin(['ECL','RR','ELL','CEP'])]
    kn=q[(q.sol=='SB1')&(q.rat>.4)&(q.dv2>38)&(q.P>1)];B=kn.sample(min(len(kn),150),random_state=1)
    N=A.sample(min(len(A),150),random_state=2)
    print(len(A),len(kn),len(B),flush=True)
    jobs=[(u,-1) for u in A.uid]+[(u,-1) for u in B.uid]+[(u,7+i) for i,u in enumerate(N.uid)]
    kind=['cand']*len(A)+['ctrl']*len(B)+['null']*len(N)
    C='uid P1 pw p2 P2 K gam rms gap nn_ nexp_'.split();t0=time.time();R=[]
    with Pool(2) as p:
        for i,r in enumerate(p.imap(job,jobs,chunksize=8)):
            R.append(r)
            if i%100==0:print(i,round(time.time()-t0),flush=True)
    R=pd.DataFrame(R,columns=C);R['kind']=kind;R=R.merge(q,on='uid');R['fm']=1.0361e-7*R.K**3*R.P1;R.to_csv('per2.csv',index=False);print('done',time.time()-t0)
