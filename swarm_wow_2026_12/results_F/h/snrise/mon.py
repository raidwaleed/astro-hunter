import sys
from PIL import Image
im=[Image.open(f'tf_{k}.png') for k in sys.argv[1:]]
w=sum(i.width for i in im);o=Image.new('RGB',(w,im[0].height));x=0
for i in im:o.paste(i,(x,0));x+=i.width
o.resize((w*7//10,im[0].height*7//10)).save('m.png')
