import json
from PIL import Image, ImageDraw, ImageFont
S=1500;R='/home/claude/clover/work4/tmp/map_raw'
im=Image.open(R+'.png').convert('RGBA');d=json.load(open(R+'.json'));H=d['H'];cv=d['cv']
px=lambda x:(x+H)/(2*H)*S
py=lambda v:(cv+H-v)/(2*H)*S
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
g=ImageDraw.Draw(im)
def txt(x,v,s,f=21,fill=(255,255,255),anchor='mm'):g.text((px(x),py(v)),s,font=F(f),fill=fill,anchor=anchor,stroke_width=3,stroke_fill=(20,20,24))
def dashed(pts,fill,width,dash=16):
    acc=0
    for a,b in zip(pts,pts[1:]):
        L=((a[0]-b[0])**2+(a[1]-b[1])**2)**.5
        if int(acc/dash)%2==0:g.line([a,b],fill=fill,width=width)
        acc+=L
dashed([(px(x),py(v)) for x,v in d['path']],(255,244,120),7)
for s in d['side']:dashed([(px(x),py(v)) for x,v in s],(255,255,255),4,11)
for a,b in d['en']:
    g.line([(px(a[0]),py(a[1])),(px(b[0]),py(b[1]))],fill=(230,60,50),width=5)
    for q in (a,b):g.ellipse([px(q[0])-7,py(q[1])-7,px(q[0])+7,py(q[1])+7],fill=(230,60,50),outline=(30,10,10),width=2)
for x,v in d['coins']:g.ellipse([px(x)-6,py(v)-6,px(x)+6,py(v)+6],fill=(255,214,40),outline=(60,40,0),width=2)
for x,v,r in d['call']:
    if r<1.5:continue
    g.ellipse([px(x)-9,py(v)-9,px(x)+9,py(v)+9],fill=(60,170,255),outline=(255,255,255),width=2);g.text((px(x),py(v)),'?',font=F(13),fill=(255,255,255),anchor='mm')
for k,x,v,note in d['hide']:
    X,Y=px(x),py(v);r=14;g.polygon([(X,Y-r),(X+r,Y),(X,Y+r),(X-r,Y)],fill=(214,60,220),outline=(255,255,255));g.text((X,Y),str(k),font=F(13),fill=(255,255,255),anchor='mm')
sx,sv=d['star'];X,Y=px(sx),py(sv)
import math
g.polygon([(X+math.sin(i*math.pi/5)*(17 if i%2==0 else 7),Y-math.cos(i*math.pi/5)*(17 if i%2==0 else 7)) for i in range(10)],fill=(255,225,60),outline=(60,40,0))
for x,v,s,f in[(0,-3.5,'Zone 3 gate (start)',19),(-12,21,'A  Meadow',21),(-50,6,'B  Rock-stair outcrop',19),(44,13,'C  Lake + island',20),(51,73.5,'D  Ruins',20),(-51,49,'E  Old forest',21),(-17,74,'ravine + log',15),(-60,96,'F  Waterfall\n+ rock stair',18),(-52,143,'G  Tarn',19),(-8,91,'H  Windmill hill',20),(22,107,'summit: windmill + star',16),(60,131,'I  Lookout crag',18),(0,147.5,'J  North slope birches',18),(-9,54.5,'stone bridge',15),(40,95,'east slope',15),(72,78,'cliffs\n(natural wall)',14),(-72,30,'cliffs',14)]:txt(x,v,s,f)
LH=150;L=Image.new('RGBA',(S,LH),(24,24,30,255));lg=ImageDraw.Draw(L)
def lt(x,y,s,f=20,fill=(255,255,255)):lg.text((x,y),s,font=F(f),fill=fill,anchor='lm')
lg.text((20,26),'Clover Hill · Zone 4 "Real 3D Hilltop" · top-down, north is up · about 150 x 150 units (old zone 4: 80 x 76)',font=F(22),fill=(255,255,255),anchor='lm')
x=20;y=70
for k in range(3):lg.line([(x+k*20,y),(x+k*20+12,y)],fill=(255,244,120),width=7)
lt(x+66,y,'main route to the star');x+=330
for k in range(4):lg.line([(x+k*14,y),(x+k*14+8,y)],fill=(255,255,255),width=4)
lt(x+62,y,'side paths');x+=210
lg.ellipse([x,y-8,x+16,y+8],fill=(255,214,40),outline=(60,40,0),width=2);lt(x+26,y,'coin (%d here)'%len(d['coins']));x+=220
lg.polygon([(x+12,y-13),(x+25,y),(x+12,y+13),(x-1,y)],fill=(214,60,220),outline=(255,255,255));lt(x+36,y,'HIDE_SPOTS %d-%d (empty)'%(d['hide'][0][0],d['hide'][-1][0]));x+=350
lg.line([(x,y),(x+40,y)],fill=(230,60,50),width=5);lt(x+50,y,'Thornbug (%d)'%len(d['en']))
x=20;y=112
lg.ellipse([x,y-9,x+18,y+9],fill=(60,170,255),outline=(255,255,255),width=2);lt(x+28,y,'tip bubble (%d)'%sum(1 for c in d['call'] if c[2]>=1.5));x+=250
lt(x,y,'Side areas: outcrop, lake + island, ruins, old forest + ravine, waterfall stair, tarn, lookout crag, north slope. 3 bounce mushrooms.',17,(200,200,210))
out=Image.new('RGB',(S,S+LH),(24,24,30));out.paste(im.convert('RGB'),(0,0));out.paste(L.convert('RGB'),(0,S));out.save('/home/claude/clover/final4/zone4_map.png');out.resize((900,int((S+LH)*900/S)),Image.LANCZOS).save('/home/claude/clover/work4/tmp/map_small.jpg',quality=85);print('ok')
