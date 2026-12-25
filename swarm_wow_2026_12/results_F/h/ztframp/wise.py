import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
for s,ra,dec in [(506347305284704896,29.097554681,59.160277220),(465584286070056192,40.12550568942871,60.879268041726434),(430940392672798976,7.323290309,62.796112020)]:
    c=f"contains(point('ICRS',ra,dec),circle('ICRS',{ra},{dec},0.0007))=1"
    try:
        d=tap('irsa',f"select mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,qual_frame,cc_flags from neowiser_p1bs_psd where {c}",budget_s=170); d.to_csv(f'neo_{s}.csv',index=False)
        d=d[d.qual_frame>0]; d['ep']=((d.mjd-56600)/182.6).round(); print(s,len(d)); print(d.groupby('ep')[['mjd','w1mpro','w2mpro']].median().round(2).T.to_string())
    except ArchiveError as e: print(s,'neo FAIL',str(e)[:200])
    try: print(tap('irsa',f"select w1mpro,w2mpro,w3mpro,w4mpro,w3snr,w4snr,j_m_2mass,h_m_2mass,k_m_2mass,cc_flags from allwise_p3as_psd where {c.replace('0.0007','0.001')}",budget_s=100).to_string())
    except ArchiveError as e: print(s,'aw FAIL',str(e)[:200])
