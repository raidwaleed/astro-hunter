import sys; sys.path.insert(0,'/tmp/claude-0/s/703135925861/scratchpad/wow/h/meteors')
import mdc,pandas as pd,numpy as np
def fl(x):
    try:return float(x)
    except:return np.nan
M=[]
for r in mdc.load():
    ra,de,sol,vg=[fl(r[k]) for k in(12,13,11,16)]
    e=np.radians(23.4392911);a,d=np.radians(ra),np.radians(de)
    x,y,z=np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)
    lam=np.degrees(np.arctan2(y*np.cos(e)+z*np.sin(e),x)); b=np.degrees(np.arcsin(-y*np.sin(e)+z*np.cos(e)))
    M.append((r[0],r[2],r[4],r[5],r[7],sol,(lam-sol)%360,b,vg,fl(r[9]),fl(r[10])))
M=pd.DataFrame(M,columns='src no code s name sol scl bet vg s0 s1'.split()).dropna(subset=['sol','scl','bet','vg']).reset_index(drop=True)
def sep(l1,b1,l2,b2):
    l1,b1,l2,b2=map(np.radians,(l1,b1,l2,b2))
    return np.degrees(np.arccos(np.clip(np.sin(b1)*np.sin(b2)+np.cos(b1)*np.cos(b2)*np.cos(l1-l2),-1,1)))
def match(sol,scl,bet,vg,k=3,rad=7,dv=.15,ds=15):
    s=sep(scl,bet,M.scl.values,M.bet.values); t=np.abs((M.sol.values-sol+180)%360-180); v=np.abs(M.vg.values/vg-1)
    a=(M.s0.values-ds<=sol)&(M.s1.values+ds>=sol)
    ok=(s<rad)&(v<dv)&((t<ds)|a)
    m=(s/5)**2+(v/.07)**2+(t/10)**2
    i=np.where(ok)[0]; i=i[np.argsort(m[i])][:k]
    return ' | '.join(f"{M.no[q]}{M.code[q]}({M.s[q]},{M.src[q][0]}) {M.name[q][:16]} r{s[q]:.1f} dV{v[q]*100:.0f}% ds{(M.sol[q]-sol+180)%360-180:.0f}" for q in i)
def merge(D):
    D=D.sort_values('S',ascending=False).reset_index(drop=True); u=np.zeros(len(D),bool); G=[]
    for i in range(len(D)):
        if u[i]:continue
        r=D.loc[i]; c=(sep(r.scl,r.bet,D.scl.values,D.bet.values)<4)&(np.abs(D.vg/r.vg-1)<.12)&(np.abs((D.sol-r.sol+180)%360-180)<12)&~u
        u|=c.values; G.append(r)
    return pd.DataFrame(G).reset_index(drop=True)
YN=[f'n{y}' for y in range(18,27)];YE=[f'e{y}' for y in range(18,27)]
def nyr(D): # years with Poisson excess p<0.05
    from scipy.stats import poisson
    p=poisson.sf(D[YN].values-1,D[YE].values); return (p<.05).sum(1),(p.min(1))
if __name__=='__main__':
    print(len(M))
