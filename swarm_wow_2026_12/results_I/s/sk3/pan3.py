import sys;sys.path.insert(0,'pylib');import h5py,numpy as np
r=np.radians
def sep(a,b,c,e): return np.degrees(np.arccos(np.clip(np.sin(r(b))*np.sin(r(e))+np.cos(r(b))*np.cos(r(e))*np.cos(r(a-c)),-1,1)))
X=[]
for m in('07','08','09'):
    e=h5py.File(f'pansy/pansy_catalogue_v1/level3/pansy_level3_2025-{m}.h5','r')['events']
    X.append(np.c_[e['sun_ecliptic_longitude_deg'][:],e['sun_centered_ecliptic_longitude_deg'][:],e['radiant_ecliptic_latitude_deg'][:],e['geocentric_speed_km_s'][:],e['radiant_angular_std_deg'][:]])
X=np.vstack(X); X=X[np.isfinite(X).all(1)]; X[:,1]%=360; print(len(X),'median err',np.median(X[:,4]))
print('scl hist',np.histogram(X[:,1],np.arange(0,361,30))[0])
print("sol pct",np.percentile(X[:,0],[0,10,50,90,100]))
bins=np.arange(114,152,2); T=np.histogram(X[:,0],bins)[0]; print('bins',bins[:-1]);print('T',T)
for n,sl,b,v,R in(('D',245.9,-38.5,56.2,2.5),('D',245.9,-38.5,56.2,3.5),('P128',251.5,-38.5,57,2.5),('ESC',237.2,-34.5,56,2.5),('ERI',260.3,-27.3,64.4,2.5)):
    c=(sep(X[:,1],X[:,2],sl,b)<R)&(abs(X[:,3]/v-1)<.07); h=np.histogram(X[c,0],bins)[0]; print(n,R,h,'per10k',np.round(h/np.maximum(T,1)*1e4).astype(int))
    if n=='D':
        on=c&(abs(X[:,0]-132.8)<2.5); off=c&(abs(X[:,0]-132.8)>4)&(abs(X[:,0]-132.8)<18); t=(abs(X[:,0]-132.8)<2.5).sum()/((abs(X[:,0]-132.8)>4)&(abs(X[:,0]-132.8)<18)).sum(); print('  on',on.sum(),'exp',round(off.sum()*t,1))
