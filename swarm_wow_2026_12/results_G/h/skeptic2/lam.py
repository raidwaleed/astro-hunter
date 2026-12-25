import requests,re,io,pandas as pd,sys
def cone(ra,dec,r=2,med=True):
    s=requests.Session();b="https://www.lamost.org/dr11/v2.0/"+("medcas/" if med else "")
    t=s.get(b+"search",timeout=60).text;act=re.findall(r'action="([^"]*combined[^"]*)"',t)[0].strip();tok=re.findall(r'csrf_token"[^>]*value="([^"]+)"',t)[0]
    f={'csrf_token':tok,'pos_group':'ra,dec','pos.type':'cone','pos.racenter':ra,'pos.deccenter':dec,'pos.radius':r,'output.fmt':'csv','showcolcheckall':'on','showcol':re.findall(r'name="showcol"[^>]*value="([^"]+)"',t)}
    return s.post("https://www.lamost.org"+act,data=f,timeout=90,headers={'Referer':b+"search"}).text
if __name__=="__main__":
  for n,(ra,de) in dict(A=(52.01533,29.47381),B=(323.96681,37.23934),C=(93.88867,83.01952),E=(101.20046,23.08789)).items():
      for med in (True,False):
          try:
              x=cone(ra,de,3,med); d=pd.read_csv(io.StringIO(x.lstrip('\ufeff'))); d.to_csv(f'lam_{n}_{int(med)}.csv',index=False); print(n,med,len(d))
          except Exception as e: print(n,med,'FAIL',repr(e)[:150], x[:150] if 'x' in dir() else '')
  