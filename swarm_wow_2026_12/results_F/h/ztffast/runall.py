import sys,os,time,pickle,pandas as pd
from multiprocessing import Pool
from search import work
if __name__=='__main__':
    tab,null,out,np_=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4])
    d=pd.read_csv(tab); todo=list(zip(d.source_id,d.ra,d.dec)); done=set(); R=[];FL=[]; idle=0
    with Pool(np_) as p:
        while len(done)<len(todo) and idle<40:
            b=[x for x in todo if x[0] not in done and os.path.exists(f'lc/{x[0]}.json.gz')][:60]
            if not b: idle+=1; time.sleep(5); continue
            idle=0
            for x,r in zip(b,p.map(work,[(*x,null) for x in b],chunksize=4)):
                done.add(x[0])
                if r: R.append(r[0]);FL+=r[1]
            pd.DataFrame(R).to_csv(out+'_per.csv',index=False)
            pd.DataFrame(FL,columns='sid oid filt field mjd med dm sig nnear near'.split()).to_csv(out+'_fl.csv',index=False)
            print(len(done),len(todo),flush=True)
    print('DONE')
