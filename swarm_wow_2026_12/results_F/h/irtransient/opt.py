import sys,requests,json,re
ra,dec=map(float,sys.argv[1:3])
U={'User-Agent':'python-research-client'}
def g(n,u,**k):
    for a in range(3):
        try:
            r=requests.get(u,params=k,timeout=30,headers=U); print(n,r.status_code,r.text[:int(900)].replace('\n',' ')); return r
        except Exception as e: err=str(e)[:100]
    print(n,'FAILED',err)
r=g('ALeRCE','https://api.alerce.online/ztf/v1/objects/',ra=ra,dec=dec,radius=5,page_size=5)
g('Lasair','https://lasair-ztf.lsst.ac.uk/api/cone/',ra=ra,dec=dec,radius=5,requestType='all')
g('Fink','https://api.ztf.fink-portal.org/api/v1/conesearch',ra=ra,dec=dec,radius=5,columns='i:objectId,i:jd,i:magpsf,d:classification')
g('ANTARES','https://api.antares.noirlab.edu/v1/loci',**{'filter[ra]':ra})  if 0 else None
