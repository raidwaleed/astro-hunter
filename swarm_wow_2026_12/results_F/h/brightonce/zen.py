import requests
for q in ['"4803275133590057472"','"5495323759453731328"','"180976356"','"Gaia DR4" brightening','"Gaia DR4" outburst F star','"Gaia DR4" transient bright stars']:
    try:
        j=requests.get('https://zenodo.org/api/records',params={'q':q,'size':8,'sort':'mostrecent'},timeout=25).json(); print(q,j['hits']['total'],[(h['id'],h['metadata']['title'][:80]) for h in j['hits']['hits']])
    except Exception as e: print(q,'FAIL',repr(e)[:80])
