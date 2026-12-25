import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
b=get('https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query',{'catalog':'neowiser_p1bs_psd','spatial':'cone','objstr':'29.097554 59.160277','radius':'3','outfmt':'1','selcols':'mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,qual_frame,cc_flags'},timeout=150,tries=1)
open('neo_lead.tbl','wb').write(b); print(b.decode()[-3500:])
