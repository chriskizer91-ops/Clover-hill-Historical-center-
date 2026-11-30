# puts the proof pictures together with plain labels
import sys,json
from PIL import Image,ImageDraw,ImageFont
def font(s,b=True):
    for p in(['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if b else [])+['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        try:return ImageFont.truetype(p,s)
        except Exception:pass
    return ImageFont.load_default()
def grid(cells,cols,cw,ch,out,heads=None,title=None,bg=(250,246,236)):
    """cells: list of (path, crop box or None); heads: one (title, subtitle) per column"""
    top=(64 if heads else 0)+(46 if title else 0);rows=(len(cells)+cols-1)//cols
    W=Image.new('RGB',(cols*cw+(cols+1)*6,top+rows*ch+(rows+1)*6),bg);d=ImageDraw.Draw(W)
    y0=6
    if title:d.text((10,8),title,fill=(43,33,24),font=font(28));y0+=46
    if heads:
        for i,(h,sub) in enumerate(heads):x=6+i*(cw+6);d.text((x+4,y0),h,fill=(43,33,24),font=font(22));d.text((x+4,y0+30),sub,fill=(90,80,70),font=font(16,False))
        y0+=64
    for k,(p,box) in enumerate(cells):
        im=Image.open(p).convert('RGB')
        if box:im=im.crop(box)
        im=im.resize((cw,ch),Image.LANCZOS);r,c=divmod(k,cols);W.paste(im,(6+c*(cw+6),y0+r*(ch+6)))
    W.save(out,quality=90);print(out,W.size)
if __name__=='__main__':
    a=json.loads(sys.argv[1]);grid([tuple(x) if isinstance(x,list) else (x,None) for x in a['cells']],a['cols'],a['cw'],a['ch'],a['out'],a.get('heads'),a.get('title'))
