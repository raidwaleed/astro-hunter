# every SPOC sector of given stars: all events
import sys,pandas as pd,numpy as np,fetch,search
from concurrent.futures import ThreadPoolExecutor
q=pd.read_csv('allspoc.csv')
for tic in map(int,sys.argv[1:]):
    fs=q[q.tic==tic].sort_values('sector').file.tolist()
    with ThreadPoolExecutor(5) as ex: r=list(ex.map(fetch.one,fs))
    print('==',tic,q[q.tic==tic].sector.sort_values().tolist(),r)
    for f in fs:
        try:e,b,a=search.one('lc/'+f.replace('_lc.fits','.npz'))
        except Exception as x: print(x);continue
        print(b.get('sector'),'cam',b.get('cam'),'crowd',round(b.get('crowd',0),3),'rms6',round(b.get('rms6',0),1),'|',' '.join(f"{'dip' if x['sign']>0 else 'UP'} s{x['score']:.1f} t{x['t0']:.2f} D{x['dur']} {x['dep']:.0f}/{x['sap']:.0f};" for x in e))
