from classify import *; from cls_pro import state
known=open('dl/pan.txt').read().replace(' ','')+open('dl/NeptuneTrojans.html').read().replace(' ','')
XF,d=load('proF');XB,_=load('proB'); X=np.concatenate([XB[::-1],XF[1:]]); n=2000
c,M=bary(X); a,e,i,O,w,Ma=elems(X,c[:,None],M); L=O+w+Ma
for t,W in (('S',(1000,2000)),('U',(3000,6000)),('N',(6000,12000))):
    for j in range(5,X.shape[1]):
        ph=L[:,j]-L[:,PL[t]]; r=d.iloc[j-5]; st=[]
        if abs(np.median(a[n-20:n+21,j])-np.median(a[:,PL[t]]))>1: continue
        for h in W:
            k=h//50; p=ph[n-k:n+k+1]; st.append((state(p),round(360-gap(p)[0]))) if np.isfinite(p).all() else st.append(('unb',0))
        if st[0][0]!='circ' : 
            import re; des=re.search(r'(\d{4} [A-Z]{2}\d*)',r.full_name); des=des[1].replace(' ','') if des else r.full_name
            print(t,r.full_name.strip(),round(r.e,2),round(r.i,1),'cc',r.condition_code,f'{r.sigma_a/r.a:.0e}',st,'' if des in known else '<<NEW?')
