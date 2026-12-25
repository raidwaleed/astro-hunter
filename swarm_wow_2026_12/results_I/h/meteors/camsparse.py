import zipfile,re,sys,time
z=zipfile.ZipFile('dl/cams/v3.xlsx'); print([ (i.filename,i.file_size) for i in z.infolist()],flush=True)
ss=[]
if 'xl/sharedStrings.xml' in z.namelist():
    import xml.etree.ElementTree as ET
    for ev,el in ET.iterparse(z.open('xl/sharedStrings.xml')):
        if el.tag.endswith('}si'): ss.append(''.join(t.text or '' for t in el.iter() if t.tag.endswith('}t'))); el.clear()
print(len(ss),ss[:200],flush=True)
sh=[n for n in z.namelist() if n.startswith('xl/worksheets/sheet')][0]
f=z.open(sh); b=f.read(60000).decode('utf8','replace')
rows=re.findall(r'<row .*?</row>',b,re.S)
for r in rows[:int(sys.argv[1])]:
    print([(c,(ss[int(v)] if 't="s"' in a else v)) for c,a,v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)>(?:<f>.*?</f>)?<v>(.*?)</v>',r)])
