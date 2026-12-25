from t import *
r=requests.get('https://api.github.com/repos/HajimeKawahara/GaiaTessSLB',timeout=20); print(r.status_code,r.text[:150])
d=get('https://zenodo.org/api/records/25619780'); j=__import__('json').loads(d); print(re.sub('<[^>]+>',' ',j['metadata']['description'])[:1500]); [print(f['key'],f['size'],f['links']['self']) for f in j['files']]
