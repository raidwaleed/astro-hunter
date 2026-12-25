import requests,re,numpy as np
ra,de=33.83208,-22.61510
t=requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.json',params=dict(ralo=ra-.0025,rahi=ra+.0025,declo=de-.002,dechi=de+.002),timeout=50).text
R={}
for tr in re.findall(r'<tr>(.*?)</tr>',t,re.S):
    k=re.search(r'<th>(.*?)</th>',tr,re.S)
    if k: R[k.group(1).strip()]=[re.sub('<.*?>','',x).strip() for x in re.findall(r'<td>(.*?)</td>',tr,re.S)]
for i in range(len(R['ra'])): 
    a,d=float(R['ra'][i]),float(R['dec'][i]); print(R['type'][i],a,d,'sep',round(np.hypot((a-ra)*np.cos(np.radians(de)),d-de)*3600,2),[round(22.5-2.5*np.log10(max(float(R['flux_'+b][i]),1e-4)),2) for b in 'griz'])
