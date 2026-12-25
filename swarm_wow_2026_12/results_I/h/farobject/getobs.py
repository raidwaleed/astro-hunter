import requests,sys,json,time
for d in sys.argv[1:]:
    r=requests.get('https://data.minorplanetcenter.net/api/get-obs',json={'desigs':[d],'output_format':['OBS80','ADES_DF']},timeout=40)
    print(d,r.status_code,len(r.text))
    if r.ok:
        j=r.json()[0];open('obs/'+d.replace(' ','')+'.txt','w').write(j.get('OBS80') or '')
        json.dump(j.get('ADES_DF'),open('obs/'+d.replace(' ','')+'.json','w'))
        print((j.get('OBS80') or '')[:2600])
    time.sleep(1)
