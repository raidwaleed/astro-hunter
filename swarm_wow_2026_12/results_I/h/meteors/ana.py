import sys; sys.path.insert(0,'.')
from match import *
import os
sc=sys.argv[1]
for m in('real','perm','shift','all'):
    f=f'out_{m}_{sc}_x.csv'
    if not os.path.exists(f):continue
    D=merge(pd.read_csv(f)); a,b=nyr(D); D['ny']=a
    D['mt']=[match(r.sol,r.scl,r.bet,r.vg) for r in D.itertuples()]
    print(m,'merged',len(D),*(f'S>{s}: {(D.S>s).sum()} / >=3yr {((D.S>s)&(D.ny>=3)).sum()} / unmatched {((D.S>s)&(D.mt=="")).sum()} / both {((D.S>s)&(D.ny>=3)&(D.mt=="")).sum()} ;' for s in(4,5,6,7,8)))
    D.to_csv(f'mer_{m}_{sc}.csv',index=False)
