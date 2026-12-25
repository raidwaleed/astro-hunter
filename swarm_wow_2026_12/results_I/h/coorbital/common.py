import numpy as np,json,rebound
W='/tmp/claude-0/s/703135925861/scratchpad/wow'; D=W+'/h/coorbital/'
k2=0.01720209895**2; GMS=2.9591220828411951e-04
GM=dict(sun=GMS,mer=4.9125001948893182e-11,ven=7.2434523326441187e-10,ear=8.8876924467071033e-10,moo=1.0931894624024351e-11,mar=9.5495488297258119e-11,jup=2.8253458252257917e-07,sat=8.4597059933762903e-08,ura=1.2920265649682399e-08,nep=1.5243573478851939e-08)
GM['emb']=GM['ear']+GM['moo']
def kep(M,e):
    M=np.mod(M,2*np.pi);E=M+e*np.sin(M)
    for _ in range(60): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def el2xv(a,e,i,om,w,M):  # radians, au, d (heliocentric)
    E=kep(M,e);n=np.sqrt(GMS/a**3);b=np.sqrt(1-e*e)
    X=a*(np.cos(E)-e);Y=a*b*np.sin(E);r=1-e*np.cos(E);VX=-a*n*np.sin(E)/r;VY=a*n*b*np.cos(E)/r
    cO,sO,cw,sw,ci,si=np.cos(om),np.sin(om),np.cos(w),np.sin(w),np.cos(i),np.sin(i)
    P=np.array([cO*cw-sO*sw*ci,sO*cw+cO*sw*ci,sw*si]);Q=np.array([-cO*sw-sO*cw*ci,-sO*sw+cO*cw*ci,cw*si])
    return np.vstack([P*X+Q*Y,P*VX+Q*VY]).T
def lam_a(x):  # heliocentric states (...,6) -> mean longitude (deg), a, e
    r=x[...,:3];v=x[...,3:];R=np.linalg.norm(r,axis=-1);v2=(v**2).sum(-1);a=1/(2/R-v2/GMS)
    h=np.cross(r,v);ev=np.cross(v,h)/GMS-r/R[...,None];e=np.linalg.norm(ev,axis=-1)
    H=np.linalg.norm(h,axis=-1);p=-h[...,1]/(H+h[...,2]);q=h[...,0]/(H+h[...,2]) # p=tan(i/2)cosO, q=tan(i/2) sinO
    # equinoctial frame
    s=1+p*p+q*q
    f=np.stack([1-q*q+p*p,2*p*q,-2*q],-1)/s[...,None];g=np.stack([2*p*q,1+q*q-p*p,2*p],-1)/s[...,None]
    k_=(ev*f).sum(-1);h_=(ev*g).sum(-1);X=(r*f).sum(-1);Y=(r*g).sum(-1)
    b=np.sqrt(np.clip(1-h_**2-k_**2,1e-12,None));B=1/(1+b)
    cF=k_+((1-k_**2*B)*X-h_*k_*B*Y)/(a*b);sF=h_+((1-h_**2*B)*Y-h_*k_*B*X)/(a*b)
    F=np.arctan2(sF,cF);return np.degrees(F+h_*cF-k_*sF)%360,a,e
def classify(d,yr,minrev=2):
    """d: wrapped dlambda (nt,) ; yr times incl. 0. returns type, t0,t1 (residence), lo,hi, nrev"""
    dt=yr[1]-yr[0];n=max(1,int(round(3.0/dt)));u=np.degrees(np.unwrap(np.radians(d)))
    if not np.isfinite(u).all(): 
        u=u.copy(); 
    c=np.convolve(np.pad(u,(n//2,n-1-n//2),mode='edge'),np.ones(n)/n,'valid')
    i0=np.argmin(abs(yr));c=c-360*np.floor(c[i0]/360)
    a=b=i0;lo=hi=c[i0]
    # residence: extend while range<350
    j=i0;l=h=c[i0]
    while j+1<len(c):
        l2,h2=min(l,c[j+1]),max(h,c[j+1])
        if h2-l2>=350 or not np.isfinite(c[j+1]): break
        l,h=l2,h2;j+=1
    b=j;j=i0
    while j>0:
        l2,h2=min(l,c[j-1]),max(h,c[j-1])
        if h2-l2>=350 or not np.isfinite(c[j-1]): break
        l,h=l2,h2;j-=1
    a=j;s=c[a:b+1]
    # turning points with hysteresis 4 deg
    tp=[];ext=s[0];d_=0
    mx=mn=s[0];imx=imn=0
    for k,x in enumerate(s):
        if d_>=0 and x>mx: mx,imx=x,k
        if d_<=0 and x<mn: mn,imn=x,k
        if d_>=0 and x<mx-4: 
            if d_==1: tp.append(a+imx)
            d_=-1;mn,imn=x,k
        elif d_<=0 and x>mn+4:
            if d_==-1: tp.append(a+imn)
            d_=1;mx,imx=x,k
    tp=np.array(tp,int);pre=tp[tp<=i0];post=tp[tp>i0]
    # local cycle around now
    if len(pre) and len(post): L=c[pre[-1]:post[0]+1]
    elif len(tp)>=2: L=c[tp[0]:tp[1]+1]
    else: L=s
    lo,hi=L.min(),L.max()
    has0=any(lo<=z<=hi for z in(-360,0,360,720));has180=any(lo<=z<=hi for z in(-180,180,540))
    ty='circ' if len(tp)<minrev else('HS-QS' if has0 and has180 else 'QS' if has0 else 'HS' if has180 else('L4' if (lo+hi)/2%360<180 else 'L5'))
    return ty,float(yr[a]),float(yr[b]),float(lo),float(hi),len(tp),bool(len(pre) and len(post))
