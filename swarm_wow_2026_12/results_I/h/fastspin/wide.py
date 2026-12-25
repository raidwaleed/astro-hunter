import glob,sys; from mpc import *
S=pd.read_csv('sample.csv').set_index('number_mp')
for a in sys.argv[1:]:
    num,f=a.split(':'); num=int(num); f=float(f); sid=S.source_id[num]; o=pd.concat([pd.read_parquet(x,filters=[('source_id','==',sid)]) for x in glob.glob('obs_s*.parquet')]); p=clip(prep(o)); w,A,y=ortho(p); d,w2,A2,y2,sg=fitclip(load(num))
    ff,M=scan(d,w2,A2,y2,1,50,2.2); L=-len(d)/2*np.log10(1-M.max(0)); j=L.argmax(); far=abs(ff-f)>.1; dd=abs(ff-f); far1=far&(abs(dd-1.0027)>.06)&(abs(dd-2.0055)>.06)&(abs(dd-3.008)>.06)
    print(num,S.H[num],'MPC n',len(d),'1-50 c/d best',round(ff[j],5),round(48/ff[j],5),L[j],'next',L[far].max(),ff[far][L[far].argmax()],'next excl day aliases',L[far1].max(),'at half f',L[abs(ff-f/2)<.001].max(),flush=True)
    s=-1 if M[1,j]>M[0,j] else 1
    for nm,D,W,Y,E in (('Gaia',p,w,y,p.err.values),('MPC',d,w2,y2,sg)):
        ph=((0.5*f*D.t.values-s*D.lam.values/(2*np.pi)))%1; nb=10 if nm=='Gaia' else 16; b=np.floor(ph*nb)
        print('  ',nm,'sense',s,'binned mag:',[ (round(float(np.average(Y[b==k],weights=W[b==k])),2) if (b==k).any() else None) for k in range(nb)])
