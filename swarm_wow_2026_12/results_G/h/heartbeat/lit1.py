import requests,json
for t in (158406087,139103312,131133986,27529113,66521826,175146262,405590521):
    q=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps({"service":"Mast.Catalogs.Filtered.Tic","format":"json","params":{"columns":"*","filters":[{"paramName":"ID","values":[str(t)]}]}})},timeout=40).json()['data'][0]
    print(t,q['HIP'],q['TYC'],q['Teff'],q['rad'],q['mass'],q['ebv'],q['ra'],q['dec'],flush=True)
