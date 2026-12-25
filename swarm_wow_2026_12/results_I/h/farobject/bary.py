import numpy as np,pandas as pd
from astropy.time import Time
from astropy.coordinates import get_body_barycentric_posvel,solar_system_ephemeris
import astropy.units as u
k=0.01720209894895; GMs=k*k; GMall=GMs*1.0013418  # sun+planets
eps=np.radians(84381.448/3600)
def sunbary(jd):
    p,v=get_body_barycentric_posvel('sun',Time(jd,format='jd',scale='tdb'),ephemeris='builtin')
    R=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]])
    return R@p.xyz.to_value(u.au),R@v.xyz.to_value(u.au/u.day)
def el2rv(q,e,i,om,w,dt,GM=GMs):
    a=q/(1-e);n=np.sqrt(GM/a**3);M=(n*dt+np.pi)%(2*np.pi)-np.pi
    E=np.where(e>.8,np.pi*np.sign(M),M)
    for _ in range(100):E=E-np.clip((E-e*np.sin(E)-M)/(1-e*np.cos(E)),-.5,.5)
    x=a*(np.cos(E)-e);y=a*np.sqrt(1-e*e)*np.sin(E);r=a*(1-e*np.cos(E))
    vx=-np.sqrt(GM*a)/r*np.sin(E);vy=np.sqrt(GM*a*(1-e*e))/r*np.cos(E)
    ci,si,co,so,cw,sw=np.cos(i),np.sin(i),np.cos(om),np.sin(om),np.cos(w),np.sin(w)
    P=np.array([co*cw-so*sw*ci,so*cw+co*sw*ci,sw*si]);Q=np.array([-co*sw-so*cw*ci,-so*sw+co*cw*ci,cw*si])
    return P*x+Q*y,P*vx+Q*vy
def rv2el(r,v,GM=GMall):
    R=np.linalg.norm(r,axis=0);h=np.cross(r.T,v.T).T;H=np.linalg.norm(h,axis=0)
    ev=np.cross(v.T,h.T).T/GM-r/R;e=np.linalg.norm(ev,axis=0);a=1/(2/R-(v*v).sum(0)/GM)
    i=np.arccos(h[2]/H);om=np.arctan2(h[0],-h[1]);nx,ny=np.cos(om),np.sin(om)
    cw=(ev[0]*nx+ev[1]*ny);sw=np.cross(np.array([nx,ny,0*nx]).T,ev.T).T;s=(sw*h).sum(0)/H
    w=np.arctan2(s,cw)
    return a,e,a*(1-e),np.degrees(i),np.degrees(om)%360,np.degrees(w)%360,R
