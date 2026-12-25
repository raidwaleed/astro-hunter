exec(open('ana.py').read().split("for k,(s,sl,b,v)")[0])
# neighbours: for A,B,C,J find densest cell tracks within 12 deg and +-12d, same speed
for k,(s,sl,b,v) in L.items():
    e=q[(abs((q.sol-s+180)%360-180)<13)&(abs(q.vg/v-1)<.06)]; e=e[e.south==(k=='D')]; e=e[sep(e.scl,e.bet,sl,b)<14]
    G=[(x,y) for x in np.arange(sl-22,sl+23,1.5) for y in np.arange(b-10,b+11,1.) if sep(x,y,sl,b)<11]
    print(k)
    for t in np.arange(-12,13,3):
        f=e[abs((e.sol-s-t+180)%360-180)<1.5]; N=np.array([(sep(f.scl,f.bet,a,c)<2).sum() for a,c in G]); o=N.argsort()[::-1]
        print('  ds',t,'n',len(f),'top',tuple(np.round(G[o[0]],1)),'dist %.1f'%sep(*G[o[0]],sl,b),N[o[0]],'med',np.median(N),'at lead',(sep(f.scl,f.bet,sl,b)<2).sum())
