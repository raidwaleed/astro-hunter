import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
x=pd.read_csv('pre.csv').set_index('source_id').loc[506347305284704896]
for c in ('J/MNRAS/505/1135/haexfull','J/A+A/648/A44/tabled1','VII/293','I/355/gaiadr3','I/345/gaia2','II/349/ps1'):
    try:
        L=[l for l in vizier_rows(c,x.ra,x.dec,2.5).splitlines() if l and l[0]!='#']
        print(c,'none' if len(L)<4 else {a:b for a,b in zip([a.strip() for a in L[0].split('\t')],[a.strip() for a in L[3].split('\t')]) if b and a[:2]!='e_'},flush=True)
    except ArchiveError as e: print(c,'FAIL',str(e)[-60:],flush=True)
for k,i in (('q','1975651906399571072,1108999317909116672,4529004260152330368,1946472134802631296,756091128029358336,1940942454608877824,1989754719269319424,1854864227592351488,1993791748008329600,1803004490358176256,2030133463486427776,4251920797307724288'),):
    try: print(gaia(f"select source_id,classprob_dsc_combmod_quasar as pq from gaiadr4.qso_candidates where source_id in ({i})",budget_s=30).to_string())
    except Exception as e: print('FAIL',str(e)[:100])
