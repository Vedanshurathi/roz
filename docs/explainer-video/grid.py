import sys
from PIL import Image
fs=sys.argv[2:]
ims=[Image.open(f'chk/t{f}.jpg').resize((640,360)) for f in fs]
g=Image.new('RGB',(1920,360*((len(ims)+2)//3)))
for i,im in enumerate(ims): g.paste(im,((i%3)*640,(i//3)*360))
g.save(sys.argv[1],quality=80)
