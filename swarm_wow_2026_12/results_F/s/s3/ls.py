import requests,re,numpy as np
for n,ra,de in (('L1',60.95370,-49.91767),('L2',60.27255,-48.16890)):
    t=requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.json',params=dict(ralo=ra-.004,rahi=ra+.004,declo=de-.0025,dechi=de+.0025),timeout=60).text
    R={}
    for tr in re.findall(r'<tr>(.*?)</tr>',t,re.S):
        k=re.search(r'<th>(.*?)</th>',tr,re.S)
        if k: R[k.group(1).strip()]=[re.sub('<.*?>','',x).strip() for x in re.findall(r'<td>(.*?)</td>',tr,re.S)]
    print(n,len(R['ra']),list(R)[:200] if n=='L1' else '')
    for i in range(len(R['ra'])):
        a,d=float(R['ra'][i]),float(R['dec'][i]); s=np.hypot((a-ra)*np.cos(np.radians(de)),d-de)*3600
        def m(b):
            try: f=float(R['flux_'+b][i]); e=float(R['flux_ivar_'+b][i])**-.5; return f'{22.5-2.5*np.log10(f):.2f}(s/n {f/e:.0f})' if f>0 else f'f={f:.3f}+-{e:.3f}'
            except Exception as x: return 'na'
        print(' ',R['objid'][i],R['type'][i],f'sep={s:.2f}" dE={(a-ra)*np.cos(np.radians(de))*3600:.2f} dN={(d-de)*3600:.2f}',*[b+'='+m(b) for b in 'griz'],'W1='+m('w1'))
