from remotezip import RemoteZip
import json
j=json.load(open('z/sc.json'))
for f in sorted(j['files'],key=lambda f:f['key']):
    if f['key'].endswith('fields.zip'):
        try:
            with RemoteZip(f['links']['self']) as z:
                for i in z.infolist():
                    if any(s in i.filename for s in('729','507','533','1728','1501','1579','1580')): print(f['key'],i.filename,i.compress_size,i.file_size,flush=True)
        except Exception as e: print(f['key'],repr(e)[:120],flush=True)
