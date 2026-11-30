import sys
from PIL import Image
# usage: grid.py out.png scale cols img...
out=sys.argv[1];sc=float(sys.argv[2]);cols=int(sys.argv[3]);files=sys.argv[4:]
ims=[Image.open(f).convert('RGB') for f in files]
ims=[im.resize((int(im.width*sc),int(im.height*sc)),Image.NEAREST) for im in ims]
w,h=ims[0].size;rows=(len(ims)+cols-1)//cols
g=Image.new('RGB',(cols*w+(cols-1)*4,rows*h+(rows-1)*4),(20,20,20))
for k,im in enumerate(ims):g.paste(im,((k%cols)*(w+4),(k//cols)*(h+4)))
g.save(out);print(g.size)
