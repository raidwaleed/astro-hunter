import requests
U={'User-Agent':'python-research-client'}
for q in ('SDSS J172005.27+535702.8','J1720+5357','PGC 31715','J103942.91-004228.4','J1039-0042','J1306+5339','ZTF18aalpymv','J172005.27','2MASX J17200531+5357030','CGCG 009-020'):
    try:
        r=requests.get('https://export.arxiv.org/api/query',params={'search_query':f'all:"{q}"','max_results':5},timeout=25,headers=U).text
        import re; print(q,'arXiv',re.findall(r'<title>(.*?)</title>',r,re.S)[1:4],end=' | ')
        z=requests.get('https://zenodo.org/api/records',params={'q':f'"{q}"','size':5},timeout=25,headers=U).json(); print('Zenodo',z['hits']['total'],[h['metadata']['title'][:60] for h in z['hits']['hits']],flush=True)
    except Exception as e: print(q,'FAIL',str(e)[:80],flush=True)
