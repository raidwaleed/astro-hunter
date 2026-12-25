import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
l=pd.read_csv(sys.argv[1]); ids=l.source_id.tolist(); g=[]
for k in range(0,len(ids),150):
    g.append(gaia("select source_id,ra,dec,l,b,parallax,parallax_over_error as poe,ruwe,phot_g_mean_mag,bp_rp,radial_velocity from gaiadr4.gaia_source where source_id in ("+','.join(map(str,ids[k:k+150]))+")"))
g=pd.concat(g); r=l.merge(g,on='source_id'); r['MG']=r.G+5*np.log10(r.parallax.clip(lower=.01)/100)
r.to_csv(sys.argv[2]+".g",index=False)
sys.exit()
for x in r.itertuples():
    try:
        t=[q for q in vizier_rows('B/vsx/vsx',x.ra,x.dec,5).splitlines() if q and q[0]!='#']
        V.append(' '.join(t[-1].split('\t')) if len(t)>3 else '-')
    except Exception as e: V.append('FAIL')
    print(x.source_id,V[-1][:140],flush=True)
r['vsx']=V; r.to_csv(sys.argv[2],index=False)
