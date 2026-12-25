import numpy as np,pandas as pd
def kepler(M,e):
    M=np.mod(M+np.pi,2*np.pi)-np.pi; E=M+e*np.sign(np.sin(M))*.85
    for _ in range(60):
        dE=(E-e*np.sin(E)-M)/(1-e*np.cos(E)); E=E-dE
        if np.max(np.abs(dE))<1e-9: break
    return 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2)),1-e*np.cos(E)
def kumar(t,P,e,w,inc,T0):
    v,r=kepler(2*np.pi*(t-T0)/P,e)
    return (1-3*np.sin(inc)**2*np.cos(v+w)**2)/r**3   # w from Kumar: angle of periastron (gaia omega +/-90)
def m2(P,e,K,M1,inc=np.pi/2):
    f=1.0361e-7*P*K**3*(1-e**2)**1.5/np.sin(inc)**3
    x=np.full(np.shape(f),.5)
    for _ in range(200): x=(f*(M1+x)**2)**(1/3)
    return x,f
