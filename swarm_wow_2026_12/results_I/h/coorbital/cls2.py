import numpy as np
def tps(c,h):
    tp=[];d=0;mx=mn=c[0];ix=im=0
    for k in range(len(c)):
        x=c[k]
        if d>=0 and x>mx: mx=x;ix=k
        if d<=0 and x<mn: mn=x;im=k
        if d>=0 and x<mx-h:
            if d==1: tp.append(ix)
            d=-1;mn=x;im=k
        elif d<=0 and x>mn+h:
            if d==-1: tp.append(im)
            d=1;mx=x;ix=k
    return tp
def classify2(d,yr,h=4,sm=4.0):
    dt=yr[1]-yr[0];n=max(1,int(round(sm/dt)));u=np.degrees(np.unwrap(np.radians(d.astype(float))))
    c=np.convolve(np.pad(u,(n//2,n-1-n//2),mode='edge'),np.ones(n)/n,'valid') if n>1 else u
    i0=int(np.argmin(abs(yr)));c=c-360*np.floor(c[i0]/360)
    T=tps(c,h);nodes=[0]+T+[len(c)-1]
    big=lambda a,b:abs(c[b]-c[a])>=362
    j=int(np.searchsorted(nodes,i0,side='right'))-1;j=min(j,len(nodes)-2)
    if big(nodes[j],nodes[j+1]): return dict(type='circ',t0=0.,t1=0.,lo=np.nan,hi=np.nan,ncyc=0,brack=False,edge=False)
    a=j
    while a>0 and not big(nodes[a-1],nodes[a]): a-=1
    b=j+1
    while b<len(nodes)-1 and not big(nodes[b],nodes[b+1]): b+=1
    ntp=sum(1 for q in T if nodes[a]<=q<=nodes[b])
    A,B=nodes[j],nodes[j+1]
    brack=j>0 and j+1<len(nodes)-1
    # use a full cycle: previous, this and next arc
    A2=nodes[max(j-1,a)];B2=nodes[min(j+2,b)]
    s=c[A:B+1];lo,hi=s.min(),s.max();s2=c[A2:B2+1]
    m=(lo+hi)/2;near0=abs((m+180)%360-180)
    has0=np.floor(hi/360)!=np.floor(lo/360);has180=np.floor((hi-180)/360)!=np.floor((lo-180)/360)
    gap0=min(lo%360,(-hi)%360)
    if ntp<2: ty='circ'
    elif has0 and has180: ty='HS-QS'
    elif has180: ty='HS'
    elif has0 or gap0<15 : ty='QS' if (hi-lo<180 and near0<35) else 'QS-T'
    else: ty='L4' if m%360<180 else 'L5'
    return dict(type=ty,t0=float(yr[nodes[a]]),t1=float(yr[nodes[b]]),lo=float(lo),hi=float(hi),ncyc=ntp,brack=bool(brack),edge=False)
