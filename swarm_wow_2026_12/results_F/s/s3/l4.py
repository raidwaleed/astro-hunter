import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import requests
ra,de=33.83208,-22.61510
def t(n,f):
    try: r=f(); print('##',n,'\n',(r.to_string() if hasattr(r,'to_string') else str(r))[:2500],flush=True)
    except Exception as e: print('##',n,'FAIL',str(e)[:200],flush=True)
t('ned cone',lambda:tap('ned',f"select * from NEDTAP.objdir where contains(point('ICRS',ra,dec),circle('ICRS',{ra},{de},0.004))=1",budget_s=20))

t('desi',lambda:tap('noirlab',f"select targetid,mean_fiber_ra,mean_fiber_dec,z,zerr,zwarn,spectype,survey,program from desi_dr1.zpix where 't'=q3c_radial_query(mean_fiber_ra,mean_fiber_dec,{ra},{de},0.0028)",budget_s=20))
t('vizier z',lambda:vizier_cone(ra,de,8))
t('alerce',lambda:requests.get('https://api.alerce.online/ztf/v1/objects/ZTF24abdiwiy',timeout=30).text)
t('alerce prob',lambda:[ (x['classifier_name'],x['class_name'],round(x['probability'],2)) for x in requests.get('https://api.alerce.online/ztf/v1/objects/ZTF24abdiwiy/probabilities',timeout=30).json() if x['ranking']==1])
t('fink',lambda:[{k:v for k,v in a.items() if 'tns' in k or 'class' in k or 'roid' in k or 'jd' in k} for a in requests.post('https://api.ztf.fink-portal.org/api/v1/objects',json={'objectId':'ZTF24abdiwiy','output-format':'json'},timeout=40).json()[-2:]])
t('fink resolver',lambda:requests.post('https://api.ztf.fink-portal.org/api/v1/resolver',json={'resolver':'tns','name':'ZTF24abdiwiy','reverse':True},timeout=40).text)
t('lasair',lambda:__import__('re').sub(r'<.*?>|\s+',' ',requests.get('https://lasair-ztf.lsst.ac.uk/objects/ZTF24abdiwiy/',timeout=40).text)[:200])
