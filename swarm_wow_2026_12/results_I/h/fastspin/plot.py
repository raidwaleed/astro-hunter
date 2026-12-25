import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, glob; from mpc import *
fig,ax=plt.subplots(3,3,figsize=(15,10)); S=pd.read_csv('sample.csv').set_index('number_mp')
for i,(num,f,s) in enumerate([(69235,25.88735,-1),(161553,21.94321,-1),(189252,20.94829,-1)]):
    sid=S.source_id[num]; o=pd.concat([pd.read_parquet(x,filters=[('source_id','==',sid)]) for x in glob.glob('obs_s*.parquet')]); p=clip(prep(o)); w,A,y=ortho(p); d,w2,A2,y2,sg=fitclip(load(num))
    ph=lambda D:((0.5*f*D.t.values-s*D.lam.values/(2*np.pi)))%1
    ff,M=scan(d,w2,A2,y2,1,50,2.2); L=-len(d)/2*np.log10(1-M.max(0)); j=L.argmax(); far=abs(ff-f)>.1; far1=far&(abs(abs(ff-f)-1.0027)>.06)&(abs(abs(ff-f)-2.0055)>.06)
    c,s_=[((w2*y2*g(2*np.pi*2*ph(d))).sum()*2) for g in (np.cos,np.sin)]
    print(num,'MPC global 1-50 c/d best',ff[j],48/ff[j],L[j],'next',L[far].max(),ff[far][L[far].argmax()],'next excl day aliases',L[far1].max(),'at half f',L[abs(ff-f/2)<.001].max(),flush=True)
    ax[i,0].plot(ff[::1],L,lw=.4); ax[i,0].set_title(f'{num} MPC periodogram')
    ax[i,1].errorbar(ph(p),y,p.err,fmt='.'); ax[i,1].set_title(f'Gaia P={48/f:.5f} h'); ax[i,1].invert_yaxis()
    b=np.floor(ph(d)*20); m=[np.average(y2[b==k],weights=w2[b==k]) for k in range(20)]; e=[1/np.sqrt((1/sg[b==k]**2).sum()) for k in range(20)]
    ax[i,2].errorbar((np.arange(20)+.5)/20,m,e,fmt='o'); ax[i,2].invert_yaxis(); ax[i,2].set_title('MPC binned')
plt.tight_layout(); plt.savefig('leads.png',dpi=60)
