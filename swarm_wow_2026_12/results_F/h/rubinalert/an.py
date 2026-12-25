import pandas as pd,numpy as np,sys
def load(names): 
  s=pd.concat([pd.read_pickle(f'src_{n}.pkl') for n in names]).drop_duplicates('diaSourceId');return s
def feats(s,minrel=.8,sgn=1):
  s=s.reindex(columns=s.columns.union(['xm_vsx_Type','xm_milliquas_type','xm_legacydr8_zphot','xm_gaiadr3_DR3Name','xm_simbad_otype','xm_tns_type']));s=s[(s.reliability>minrel)].copy();s['f']=s.psfFlux*sgn
  R=[]
  for i,d in s.groupby('diaObjectId'):
    d=d.sort_values('midpointMjdTai');t=d.midpointMjdTai.values
    if len(d)<3 or t[-1]-t[0]<1: continue
    r=dict(oid=i,n=len(d),ra=d.ra.median(),dec=d.dec.median(),t0=t[0],t1=t[-1],dur=t[-1]-t[0],scat=np.hypot((d.ra-d.ra.median())*np.cos(np.radians(d.dec.median())),d.dec-d.dec.median()).median()*3600,
      neg=(d.f<0).mean(),snrmax=d.snr.max(),gaia=d.xm_gaiadr3_DR3Name.iloc[-1],sim=d.xm_simbad_otype.iloc[-1],vsx=d.xm_vsx_Type.dropna().iloc[-1] if d.xm_vsx_Type.notna().any() else None,
      tns=next((x for x in d.xm_tns_fullname.dropna()[::-1] if x!='nan'),None),ty=next((x for x in d.xm_tns_type.dropna()[::-1] if x!='nan'),None),mq=d.xm_milliquas_type.dropna().iloc[-1] if d.xm_milliquas_type.notna().any() else None,z=d.xm_legacydr8_zphot.median(),tmplmag=(lambda x:31.4-2.5*np.log10(x) if x>0 else 99)(d.templateFlux.median()),tsnr=(d.templateFlux/d.templateFluxErr).max(),pk=31.4-2.5*np.log10(max(d.f.max(),1)),bands=''.join(b for b in 'ugrizy' if (d.band==b).any()))
    # quasi-simultaneous colours (<1.5 d)
    best={}
    for a,b in [('u','g'),('u','r'),('g','r'),('g','i'),('r','i'),('i','z'),('r','z'),('z','y'),('g','z'),('i','y')]:
      A=d[(d.band==a)&(d.f>0)];Bq=d[(d.band==b)&(d.f>0)];c=[];
      for _,x in A.iterrows():
        q=Bq[(Bq.midpointMjdTai-x.midpointMjdTai).abs()<1.5]
        if len(q): 
          fb=np.average(q.f);eb=q.psfFluxErr.mean()/len(q)**.5
          c.append((-2.5*np.log10(x.f/fb),1.086*np.hypot(x.psfFluxErr/x.f,eb/fb)))
      if c:
        c=np.array(c);r[a+b]=np.median(c[:,0]);r['e'+a+b]=np.median(c[:,1]);r['n'+a+b]=len(c)
    # max rate in same band, >4 sigma, dt .5-10 d
    mx=0;mn=0
    for b,q in d[d.f>0].groupby('band'):
      m=-2.5*np.log10(q.f.values);e=1.086*(q.psfFluxErr/q.f).values;tt=q.midpointMjdTai.values
      for j in range(len(q)):
        k=(tt>tt[j]+.5)&(tt<tt[j]+10)
        if k.any():
          dm=m[k]-m[j];sg=np.hypot(e[k],e[j]);v=dm/(tt[k]-tt[j]);v=v[np.abs(dm)>4*sg]
          if len(v): mx=max(mx,v.max());mn=min(mn,v.min())
    r['fade']=mx;r['rise']=mn;R.append(r)
  return pd.DataFrame(R)
if __name__=='__main__':
  f=feats(load(['S0','S1']));f.to_pickle('feat.pkl');print('good',len(f))
  n=feats(load(['bogus']),.0);n.to_pickle('feat_b.pkl');print('bogus',len(n))
