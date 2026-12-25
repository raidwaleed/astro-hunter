import pandas as pd,requests,re,time,threading
c=pd.read_pickle('ast_clean.pkl');s=pd.read_pickle('src_AST.pkl')
ids=[170587117094174806,170587117029687466,170587112763031618,170591538847416409,170591544721014858,170604729628360730]
def cuts():
  for i in ids[1:]:
    d=s[s.diaObjectId==i].sort_values('snr');r=c.loc[i]
    for k in ('Science','Template','Difference'):
      try: open(f'cut_{i}_{k}.png','wb').write(requests.get('https://api.lsst.fink-portal.org/api/v1/cutouts',params=dict(diaSourceId=str(d.diaSourceId.iloc[-1]),kind=k),timeout=20).content)
      except Exception as e: print('cut FAIL',i,k)
    try: open(f'cut_{i}_LS.jpg','wb').write(requests.get('https://www.legacysurvey.org/viewer/jpeg-cutout',params=dict(ra=r.ra,dec=r.dec,layer='ls-dr10',pixscale=.1,size=300),timeout=20).content)
    except Exception: print('LS FAIL',i)
t=threading.Thread(target=cuts);t.start()
def tns(ra,dec):
  h=requests.get('https://api-lsst.alerce.online/object_api/htmx/tns/',params=dict(ra=ra,dec=dec),timeout=20).text
  return (re.search(r'id="name"[^>]*>([^<]*)<',h) or [0,'FAIL'])[1].strip()
for i in ids: 
  a=tns(c.loc[i].ra,c.loc[i].dec);time.sleep(5);print(i,a,'| control',tns(336.7674,-14.73139),flush=True);time.sleep(5)
t.join()
from PIL import Image
W=Image.new('RGB',(880,220*len(ids)))
for j,i in enumerate(ids):
  for k,n in enumerate(['Science.png','Template.png','Difference.png','LS.jpg']):
    try: W.paste(Image.open(f'cut_{i}_{n}').convert('RGB').resize((215,215)),(k*220,j*220))
    except Exception as e: print(i,n,'bad')
W.save('mosaic.png')
