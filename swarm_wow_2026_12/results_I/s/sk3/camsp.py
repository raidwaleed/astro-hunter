import zipfile,re,csv
z=zipfile.ZipFile('cams/v3.xlsx'); print([(i.filename,i.file_size) for i in z.infolist() if i.file_size>1e5])
ss=[]
if 'xl/sharedStrings.xml' in z.namelist():
    t=z.open('xl/sharedStrings.xml').read().decode('utf8','replace'); ss=[re.sub('<[^>]+>','',x) for x in re.findall(r'<si>(.*?)</si>',t,re.S)]
sh=[n for n in z.namelist() if n.startswith('xl/worksheets/sheet')][0]
def col(c):
    n=0
    for ch in c:n=n*26+ord(ch)-64
    return n-1
f=z.open(sh); buf='';w=csv.writer(open('cams/v3.csv','w')); k=0
pr=re.compile(r'<c r="([A-Z]+)\d+"([^>]*)>(?:<f[^>]*>.*?</f>|<f[^>]*/>)?<v>(.*?)</v>')
while True:
    b=f.read(1<<24)
    if not b:break
    buf+=b.decode('utf8','replace'); parts=buf.split('</row>'); buf=parts.pop()
    for p in parts:
        o=[]
        for c,a,v in pr.findall(p):
            i=col(c); o+=['']*(i+1-len(o)); o[i]=ss[int(v)] if 't="s"' in a else v
        w.writerow(o);k+=1
print(k)
