import sys; sys.argv=['x']+sys.argv[1:]
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/sky/test.py').read().split("if __name__=='__main__':")[0]; exec(src)
def ph(k,sh=0.):
    global X
    if k.sum()<12: return 'few'
    X0=X; X=X+sh/86400; P=tone(f,fd,1); X=X0; i=[q for q in range(len(B)) if np.ptp(B[q][k])>0 or (B[q][k]!=0).any()]; M=(np.vstack([B[i],P])[:,k]/ss[k]).T; v,*_=np.linalg.lstsq(M,Y[k]/ss[k],rcond=None); V=np.linalg.pinv(M.T@M); A_=np.hypot(v[-1],v[-2]); return 'N=%d phase %.3f +- %.3f half-range %.2f'%(k.sum(),(np.arctan2(-v[-1],-v[-2])/2/np.pi)%1,np.sqrt((V[-1,-1]+V[-2,-2])/2)/A_/2/np.pi,A_)
print('all',ph(keep))
for nm,m in (('g r (75 s)',n.flt.isin(['g','r'])),('i z (60 s)',n.flt.isin(['i','z'])&(n.exp<=60)),('u v (120 s)',n.flt.isin(['u','v'])),('100 s, any',n.exp==100),('g',n.flt=='g'),('r',n.flt=='r'),('i',n.flt=='i'),('z',n.flt=='z'),('before MJD 57200',n.t<57200),('after',n.t>=57200)): print(nm,ph(keep&m.values))
