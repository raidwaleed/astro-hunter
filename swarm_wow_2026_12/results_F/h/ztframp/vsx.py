import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
from ana import cut
r=pd.read_csv('ztfstat.csv'); s=r[(r.zg_ch.abs()>.7)&(r.zr_ch.abs()>.6)&(r.zg_rho.abs()>.75)&(r.zr_rho.abs()>.75)|((r.zg_ch.isna()|r.zr_ch.isna())&((r.zr_ch.abs()>.8)&(r.zr_rho.abs()>.8)|(r.zg_ch.abs()>.8)&(r.zg_rho.abs()>.8)))]
print(len(s))
for x in s.sort_values('zr_ch').itertuples():
    out=[]
    try:
        c=vizier_cone(x.ra,x.dec,3); out.append(' '.join(k for k in c if k.split('/')[0] in('J','B','VII','V','IX','III')))
    except ArchiveError as e: out.append('FAIL '+str(e)[:80])
    try:
        t=vizier_rows('B/vsx/vsx',x.ra,x.dec,3); out.append([l for l in t.splitlines() if l and l[0]!='#'][3:4])
    except ArchiveError as e: out.append('FAIL')
    print(x.source_id,round(x.ra,4),round(x.dec,4),'b%.0f G%.1f c%.2f plx%.2f+-%.2f pm%.1f'%(x.b,x.gmed,x.bp_rp,x.parallax,x.parallax_error,x.pm),'g%.2f/%.2f r%.2f/%.2f R2 %.2f'%(x.zg_ch,x.zg_rho,x.zr_ch,x.zr_rho,x.zr_r2),x.cls,*out,flush=True)
