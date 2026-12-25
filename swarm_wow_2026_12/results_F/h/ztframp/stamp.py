import requests,io
from PIL import Image,ImageDraw
rows=[]
for n,ra,dec in [('a',29.09755,59.16028),('b',7.32329,62.79611),('c',40.12551,60.87927)]:
    for f in 'i':
        t=requests.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py',params=dict(ra=ra,dec=dec,filters=f),timeout=20).text.splitlines()
        fn=t[1].split()[7]
        b=requests.get('https://ps1images.stsci.edu/cgi-bin/fitscut.cgi',params=dict(ra=ra,dec=dec,size=160,format='jpg',red=fn,output_size=320),timeout=25).content
        rows.append(Image.open(io.BytesIO(b)).convert('L').resize((320,320)))
W=Image.new('L',(960,320))
for i,m in enumerate(rows): W.paste(m,(i*320,0))
W.save('stamps.png')
for i,n in enumerate('abc'):
    pass
