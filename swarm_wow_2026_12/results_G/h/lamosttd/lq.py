# LAMOST web catalogue cone search
import requests,re,io,pandas as pd,sys
def cone(ra,dec,r=2,med=False):
    s=requests.Session();b="https://www.lamost.org/dr11/v2.0/"+("medcas/" if med else "")
    t=s.get(b+"search",timeout=60).text;act=re.findall(r'action="([^"]*combined[^"]*)"',t)[0].strip();tok=re.findall(r'csrf_token"[^>]*value="([^"]+)"',t)[0]
    f={'csrf_token':tok,'pos_group':'ra,dec','pos.type':'cone','pos.racenter':ra,'pos.deccenter':dec,'pos.radius':r,'output.fmt':'csv','showcolcheckall':'on'}
    cols=re.findall(r'name="showcol"[^>]*value="([^"]+)"',t); f['showcol']=cols
    q=s.post("https://www.lamost.org"+act,data=f,timeout=90,headers={'Referer':b+"search"});return q.text,t
if __name__=='__main__':
    a,t=cone(171.269,0.326,3);print(len(a),a[:1500]);print(re.findall(r'name="output[^>]*>',t))
