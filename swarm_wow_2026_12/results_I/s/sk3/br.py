exec(open('ana.py').read().split("for k,(s,sl,b,v)")[0])
def prof(s,p0,p1,v0,v1,dw,lab,south):
    e=q[(abs((q.sol-s+180)%360-180)<dw)]; e=e[e.south==south]
    x=lambda sl,b:np.array([np.cos(r(b))*np.cos(r(sl)),np.cos(r(b))*np.sin(r(sl)),np.sin(r(b))])
    A=x(*p0);B=x(*p1);n=np.cross(A,B);n/=np.linalg.norm(n);u=np.cross(n,A)
    X=x(e.scl.to_numpy(),e.bet.to_numpy()); al=np.degrees(np.arctan2(u@X,A@X)); ac=np.degrees(np.arcsin(n@X))
    m=abs(ac)<2
    print(lab,'sol',s,'+-',dw,'len',round(np.degrees(np.arccos(A@B)),1))
    for vv in ((v0,.05),(v1,.05)): print('  v',vv[0],np.histogram(al[m&(abs(e.vg/vv[0]-1)<vv[1]).to_numpy()],np.arange(-5.5,14,1))[0])
print('along-line bins centred -5..13 deg from first point')
o=q[q.code=='OCU']; print('OCU',o[['sol','scl','bet','vg','ra','de','q','i','peri']].median().round(2).to_dict(),len(o), o.sol.quantile([.05,.25,.75,.95]).round(1).tolist())
oc=(o.scl.median(),o.bet.median()); ov=o.vg.median()
for s in(196,198,200,202): prof(s,(287,51.8),oc,51.5,ov,1.0,'B->OCU',False)
for s in(114.7,119,123,127,132.8,137): prof(s,(245.9,-38.5),(237.2,-34.5),56.2,56,2,'D->ESC',True)
for s in(119,127,132.8): prof(s,(245.9,-38.5),(260,-28),56.2,63,2,'D->ERI',True)
# compactness: sol fine histogram, drift
for k,(s,sl,b,v) in L.items():
    c=q[(sep(q.scl,q.bet,sl,b)<2)&(abs(q.vg/v-1)<.05)]; ds=(c.sol-s+180)%360-180
    print(k,'0.5d bins -6..6',np.histogram(ds,np.arange(-6,6.1,.5))[0])
    c=c[abs(ds)<2.5]; h=c.groupby('yr').sol.agg(['size','median']).round(2); print('   ',h.T.to_string())
    lon=c.st.str[:2].map({'NZ':'Pac','AU':'Pac','KR':'Asia','JP':'Asia','US':'Am','CA':'Am','BR':'Am','MX':'Am','CL':'Am'}).fillna('Eur/Afr'); print('   ',lon.value_counts().to_dict())
