import json,math
from PIL import Image, ImageDraw, ImageFont
S=1600
im=Image.open('/home/claude/clover/work3/map_raw.png').convert('RGBA')
d=json.load(open('/home/claude/clover/work3/map_raw.json'))
Z3=d['Z3'];H=d['H'];cz=d['cz'];G4=d['gates'][2]
zv=lambda v:Z3-v
px=lambda x:(x+H)/(2*H)*S
py=lambda z:(z-(cz-H))/(2*H)*S
pv=lambda v:py(zv(v))
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
g=ImageDraw.Draw(im)
def txt(x,y,s,f=22,fill=(255,255,255),anchor='mm'):
    g.text((x,y),s,font=F(f),fill=fill,anchor=anchor,stroke_width=3,stroke_fill=(20,20,24))
def dashed(pts,fill,width,dash=18):
    for a,b in zip(pts,pts[1:]):
        L=((a[0]-b[0])**2+(a[1]-b[1])**2)**.5;n=max(1,int(L/dash))
        for k in range(n):
            if k%2==0:
                t0,t1=k/n,(k+1)/n
                g.line([(a[0]+(b[0]-a[0])*t0,a[1]+(b[1]-a[1])*t0),(a[0]+(b[0]-a[0])*t1,a[1]+(b[1]-a[1])*t1)],fill=fill,width=width)
# main route (x, steps north)
main=[(0,-3),(0,6),(.9,13),(1.5,20),(.6,28),(-.2,35),(0,42.5),(0,46.4),(.9,48.6),(-.7,51.5),(-.5,54.6),(-.4,57),(0,61.5),(3.5,65),(3.5,70),(-.5,72.3),(-4,74.7),(-4,78.2),(0,84),(0,104),(0,113)]
dashed([(px(x),pv(v)) for x,v in main],(255,244,120),7)
# side routes
sides=[[(-13,36.5),(-16.4,40.3),(-18.9,43.1),(-22.4,46)],
       [(12,31),(24,28),(28.9,29.2),(31.2,30.6),(34.4,31),(37.6,31.6),(38.3,33.5),(40.3,32.4)],
       [(-8,58.5),(-26,60.5),(-28.5,61.9),(-30.9,61.9),(-33,65.5),(-40.6,66.4),(-40.4,71.6),(-37.2,76.6),(-28,82)],
       [(12,58),(26,63.6),(33.2,62.6),(37.4,63.4),(41.5,65.1),(43.2,70.6),(36,82)]]
for s in sides: dashed([(px(x),pv(v)) for x,v in s],(255,255,255),4,12)
# thornbugs
for a,b in d['en']:
    if G4<a['z']<Z3:
        g.line([(px(a['x']),py(a['z'])),(px(b['x']),py(b['z']))],fill=(230,60,50),width=5)
        for q in (a,b):g.ellipse([px(q['x'])-7,py(q['z'])-7,px(q['x'])+7,py(q['z'])+7],fill=(230,60,50),outline=(30,10,10),width=2)
# coins
nc=0
for x,y,z in d['coins']:
    if G4<z<Z3:
        nc+=1;g.ellipse([px(x)-7,py(z)-7,px(x)+7,py(z)+7],fill=(255,214,40),outline=(60,40,0),width=3)
# hide spots (zone 3 = numbers 13 on)
for k,h in enumerate(d['hide']):
    if k<12: continue
    x,y=px(h['x']),py(h['z']);r=15
    g.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=(214,60,220),outline=(255,255,255))
    g.text((x,y),str(k+1),font=F(15),fill=(255,255,255),anchor='mm')
labs=[(0,-4.2,'Zone 2 gate (start): the misty pass',20),(0,114.2,'Zone 4 gate (exit)',20),(-9,4.4,'A  Arrival lawn',20),(-24,12,'B  Sea of grass',20),(-25,27.2,'stone ring',15),
      (24,12.5,'C  East beach',20),(42,21.6,'D  Lighthouse rock',20),(-9,46.6,'E  Jetty +\nstepping stones',18),(-30,45,'F  Lagoon\n+ islet',18),(-31,59.6,'G  Hut',20),(-48.5,69.5,'cliff\nledges',15),
      (9.5,67.5,'H  Pillar\nspiral',18),(22.4,71.6,'I  North\nbeach',18),(42,57,'J  Sea stacks',20),(0,93.5,'K  Ring of\n60 pines',18),(40,81,'L  Overlook',20),(-37,84.6,'M  West grove',18),
      (52,106,'north-east point',15),(-52,35,'west\nbank',15),(-30,-3.4,'south wall (mountains)',15),(30,-3.4,'south wall (mountains)',15),(22,86,'TERRACE',16),(-20,99,'wall of pines',15),(24,113.4,'wall of pines',15)]
for x,v,s,f in labs:txt(px(x),pv(v),s,f)
txt(S-12,pv(45),'open sea\nsun: low in the\neast-north-east  ►',17,anchor='rm',fill=(255,240,170))
# legend
LH=206
L=Image.new('RGBA',(S,LH),(24,24,30,255));lg=ImageDraw.Draw(L)
def lt(x,y,s,f=21,fill=(255,255,255)):lg.text((x,y),s,font=F(f),fill=fill,anchor='lm')
lg.text((20,28),'Clover Hill · Zone 3 "Cel-Shaded Pillars" · top-down map, north is up · 100 × 110 units (old zone 3: 44 × 63.5)',font=F(23),fill=(255,255,255),anchor='lm')
x=20;y=74
for k in range(3):lg.line([(x+k*20,y),(x+k*20+12,y)],fill=(255,244,120),width=7)
lt(x+66,y,'main route');x+=236
for k in range(4):lg.line([(x+k*14,y),(x+k*14+8,y)],fill=(255,255,255),width=4)
lt(x+62,y,'side routes');x+=236
lg.ellipse([x,y-9,x+18,y+9],fill=(255,214,40),outline=(60,40,0),width=3);lt(x+28,y,'coin (%d here)'%nc);x+=250
lg.polygon([(x+12,y-13),(x+25,y),(x+12,y+13),(x-1,y)],fill=(214,60,220),outline=(255,255,255));lt(x+36,y,'HIDE_SPOTS 13-24 (empty for now)');x+=480
lg.line([(x,y),(x+40,y)],fill=(230,60,50),width=5);lt(x+50,y,'Thornbug patrol (4)')
x=20;y=116
lg.ellipse([x,y-10,x+20,y+10],fill=(226,52,44),outline=(255,255,255),width=2);lt(x+30,y,'bounce mushroom (4)');x+=320
lg.rectangle([x,y-10,x+30,y+10],fill=(142,96,70));lt(x+40,y,'cliff (natural wall)');x+=300
lg.rectangle([x,y-10,x+30,y+10],fill=(40,140,230));lt(x+40,y,'sea: the pale edge can be waded; deep water sends Pip back to dry land')
lt(20,156,'Kept from the old zone 3: the spiral of 5 stone pillars (H), the torch, the ring of 60 pines and its 2 mushrooms (K), the gate. They now sit at the far end.',17,(200,200,210))
lt(20,184,'Three ways up to the terrace: the pillars (main), the cliff ledges behind the hut roof (G), and the sea stacks with a mushroom (J).',17,(200,200,210))
out=Image.new('RGB',(S,S+LH),(24,24,30));out.paste(im.convert('RGB'),(0,0));out.paste(L.convert('RGB'),(0,S))
out.save('/home/claude/clover/final3/zone3_map.png');out.resize((1000,int((S+LH)*1000/S)),Image.LANCZOS).save('/home/claude/clover/work3/map_small.png')
print('coins',nc)
