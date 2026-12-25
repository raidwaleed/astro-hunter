import sys,requests,io
from PIL import Image,ImageDraw
ob=[a.split(',') for a in sys.argv[2:]]
W=Image.new('RGB',(330*len(ob),350))
for i,(n,ra,de) in enumerate(ob):
    try:
        im=None
        for ly in ('ls-dr10','sdss'):
            r=requests.get('https://www.legacysurvey.org/viewer/cutout.jpg',params=dict(ra=ra,dec=de,layer=ly,size=110,pixscale=.262),timeout=40)
            im=Image.open(io.BytesIO(r.content)).convert('RGB')
            if max(im.convert('L').getextrema())>30: break
        im=im.resize((330,330));d=ImageDraw.Draw(im);d.ellipse((157,157,173,173),outline=(255,255,0));W.paste(im,(330*i,20))
    except Exception as e: print(n,e)
    ImageDraw.Draw(W).text((330*i+4,4),n,fill=(255,255,255))
W.save(sys.argv[1])
