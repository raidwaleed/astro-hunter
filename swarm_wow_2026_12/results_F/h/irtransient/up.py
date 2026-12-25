import sys,time,io,requests,pandas as pd
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
from astropy.table import Table
from astropy.io.votable import from_table
COLS="m.ra,m.dec,m.mjd,m.w1mpro,m.w1sigmpro,m.w2mpro,m.w2sigmpro,m.w1rchi2,m.w2rchi2,m.nb,m.qual_frame,m.saa_sep,m.moon_masked,m.cc_flags,m.qi_fact,m.w1flux,m.w1sigflux,m.w2flux,m.w2sigflux"
def neowise(ids,ra,dec,r=3.0,timeout=280,cols=COLS,tabn='neowiser_p1bs_psd'):
    b=io.BytesIO(); vt=from_table(Table({'id':list(ids),'ura':list(map(float,ra)),'udec':list(map(float,dec))})); vt.to_xml(b)
    q=f"SELECT u.id,{cols} FROM {tabn} AS m, TAP_UPLOAD.my AS u WHERE CONTAINS(POINT('ICRS',m.ra,m.dec),CIRCLE('ICRS',u.ura,u.udec,{r/3600:.6f}))=1"
    for k in range(12):
      try:
        r_=requests.post(TAP['irsa']+'/sync',data={'QUERY':q,'FORMAT':'csv','UPLOAD':'my,param:t'},files={'t':('t.xml',b.getvalue())},headers=UA,timeout=timeout)
        break
      except requests.ConnectionError as e: err=e; time.sleep(.5)
    else: raise err
    if r_.text[:1]=='<' or r_.status_code!=200: raise ArchiveError(r_.text[-600:])
    return pd.read_csv(io.StringIO(r_.text))
if __name__=='__main__':
    # controls: WTP14adbjsh NGC7392, Arp299B, + MIRONG
    h=pd.read_csv('hecate.tsv',sep='\t',comment='#',skip_blank_lines=True,low_memory=False).iloc[2:]
    for n in (3,30):
        t=time.time(); s=h.sample(n,random_state=1)
        try: d=neowise(s.PGC.astype(int),s.RAJ2000.astype(float),s.DEJ2000.astype(float)); print(n,len(d),d.id.nunique(),time.time()-t,flush=True)
        except Exception as e: print(n,'ERR',str(e)[-300:],time.time()-t,flush=True)
