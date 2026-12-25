import json,re,os,requests,sys
ids=[25620520,25595970,25558495,25560322,25480857,24818758,23303713,25457362,25511482]
S=requests.Session()
for i in ids:
    try:
        h=S.get(f'https://zenodo.org/api/records/{i}',timeout=20).json(); print('\n##',i,h['metadata']['title'][:90]); print(re.sub('<[^>]+>','',h['metadata']['description'])[:500])
        for f in h['files']:
            p=f'zen/{i}_'+re.sub(r'[^\w.-]','_',f['key']); print('  ',f['key'],f['size'],end='')
            if f['size']<12e6 and not os.path.exists(p): open(p,'wb').write(S.get(f['links']['self'],timeout=40).content)
        print()
    except Exception as e: print(i,'FAIL',str(e)[:100])
