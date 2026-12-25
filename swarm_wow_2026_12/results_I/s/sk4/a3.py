from w import *
import time
d=pd.read_parquet('cmp.parquet');sel=pd.read_parquet('sel.parquet'); R=[]
for num in ([int(x) for x in sys.argv[1:]] or sel.number_mp):
    try:
        T,K,al,sun,sep=build(num,d,sel)
        if len(T)<30: continue
        for fl in (0.3,):
            m=M(T,K,al,sun,fl); fs=np.arange(1/120,2.5,.25/(T.t.max()-T.t.min())); g=prepgrid(m,fs,100); c,a=scanc(m,fs,g,m.y[:,None]); c=c[:,0]; i=c.argmin(); q=c.copy(); q[abs(fs-fs[i])<.004]=9e9
            X=m.circX(1/fs[i],g[0][a[i,0]]); k,*_=np.linalg.lstsq(X,m.y,rcond=None)
            print(num,'n',len(T),'win',T.win.nunique(),'G %.1f sep %.2f chi0 %.0f best %.0f ratio %.2f 2nd %.0f P %.3f d amp %.1f km'%(T.g.median(),sep,m.c0,c[i],c[i]/m.c0,q.min(),1/fs[i],np.hypot(*k)),flush=True)
    except Exception as e: print(num,'ERR',repr(e)[:100])
