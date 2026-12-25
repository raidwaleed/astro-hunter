import requests,time,re
b='https://data.sdss.org/sas/dr20/spectro/boss/redux/v6_2_1/'
for u in ['spectra/daily/lite/109XXX/109074/60621/','spectra/daily/lite/109XXX/109074/60622/','fields/109XXX/109074/','fields/109074/']:
    for k in range(6):
        try:
            r=requests.get(b+u,timeout=30)
            if r.status_code in(200,404):break
        except Exception as e: r=None;time.sleep(1)
    if r is None: print(u,'FAIL');continue
    L=re.findall(r'href="([^"?/][^"]*)"',r.text);print(u,r.status_code,len(L),L[:60] if 'fields' in u else L[:3])
    if 'lite' in u: open(u.split('/')[-2]+'.lst','w').write('\n'.join(x for x in L if x.endswith('.fits')))
