import json
from PIL import Image, ImageDraw, ImageFont
S=1600
im=Image.open('/home/claude/clover/work2/map_raw.png').convert('RGB')
d=json.load(open('/home/claude/clover/work2/map_raw.json'))
px=lambda x:(x+56)/112*S
py=lambda z:(z+167)/112*S
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
# cliffs: darken and hatch so walls read clearly from above
ov=Image.new('RGBA',im.size,(0,0,0,0));od=ImageDraw.Draw(ov)
TT,VX,VZ=d['TT'],d['VX'],d['VZ']
for j in range(40):
    for i in range(40):
        t=TT[j][i]
        if t in(0,10):
            P=[(px(VX[j][i]),py(VZ[j][i])),(px(VX[j][i+1]),py(VZ[j][i+1])),(px(VX[j+1][i+1]),py(VZ[j+1][i+1])),(px(VX[j+1][i]),py(VZ[j+1][i]))]
            od.polygon(P,fill=(70,52,40,150) if t==0 else (52,40,34,185))
        if t in(8,9):
            P=[(px(VX[j][i]),py(VZ[j][i])),(px(VX[j][i+1]),py(VZ[j][i+1])),(px(VX[j+1][i+1]),py(VZ[j+1][i+1])),(px(VX[j+1][i]),py(VZ[j+1][i]))]
            od.polygon(P,fill=(30,24,70,205))
im=Image.alpha_composite(im.convert('RGBA'),ov)
g=ImageDraw.Draw(im)
def txt(x,y,s,f=22,fill=(255,255,255),anchor='mm'):
    g.text((x,y),s,font=F(f),fill=fill,anchor=anchor,stroke_width=3,stroke_fill=(20,20,24))
# main route
ZO=-50
route=[(0,-55.5),(0,-68.5),(0,-81),(1.4,-90),(.6,-99),(0,-105.6),(0,-121.4),(-1,-130),(0,-138),(0,-143.5),(0,-166)]
pts=[(px(x),py(z)) for x,z in route]
for a,b in zip(pts,pts[1:]):
    n=max(1,int(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5/18))
    for k in range(n):
        if k%2==0:
            t0,t1=k/n,(k+1)/n
            g.line([(a[0]+(b[0]-a[0])*t0,a[1]+(b[1]-a[1])*t0),(a[0]+(b[0]-a[0])*t1,a[1]+(b[1]-a[1])*t1)],fill=(255,244,120),width=7)
# enemies
for a,b in d['en']:
    if -161<a['z']<-61:
        g.line([(px(a['x']),py(a['z'])),(px(b['x']),py(b['z']))],fill=(230,60,50),width=5)
        for q in (a,b):g.ellipse([px(q['x'])-7,py(q['z'])-7,px(q['x'])+7,py(q['z'])+7],fill=(230,60,50),outline=(30,10,10),width=2)
# coins
for x,y,z in d['coins']:
    if -161<z<-61:g.ellipse([px(x)-8,py(z)-8,px(x)+8,py(z)+8],fill=(255,214,40),outline=(60,40,0),width=3)
# hide spots
for k,h in enumerate(d['hide']):
    x,y=px(h['x']),py(h['z']);r=15
    g.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=(214,60,220),outline=(255,255,255))
    g.text((x,y),str(k+1),font=F(16),fill=(255,255,255),anchor='mm')
# area labels
labs=[(0,-57.5,'Zone 1 gate (start)',22),(0,-164.3,'Zone 3 gate (exit)',22),(0,-63.6,'A  Porch lookout',20),(-12,-66.2,'ledge',16),(12.5,-65.9,'ledge',16),(27.5,-75.8,'B  Ruined hut',20),(30,-94.2,'C  Lake + island',20),(47,-101.6,'gorge',16),
      (42,-122.5,'D  Overlook',20),(27,-137.5,'upper meadow',16),(1,-113.6,'E  Bridge',20),(-17,-124.2,'F  Log',20),(-33.5,-140.2,'G  Shrine',20),(-41,-90.6,'H  Grotto (cave)',20),(-29.5,-157.2,'I  Waterfall + cave behind',20),(8.5,-152.3,'J  Misty pass',20),(-23,-74.4,'rock mesa',16),(-17,-92.5,'big oak',16),(33.5,-145.6,'north-east dell',16)]
for x,z,s,f in labs:txt(px(x),py(z),s,f)
# east arrow: painted backdrop
txt(S-14,py(-113),'painted\nbackdrop  ►',18,anchor='rm')
txt(16,py(-111),'◄ evening\n    sun',18,anchor='lm',fill=(255,230,150))
# legend
L=Image.new('RGBA',(S,190),(24,24,30,255));lg=ImageDraw.Draw(L)
def lt(x,y,s,f=22,fill=(255,255,255)):lg.text((x,y),s,font=F(f),fill=fill,anchor='lm')
lg.text((20,28),'Clover Hill · Zone 2 "PS1 Creek" · top-down map, north is up · 100 × 100 units (old zone 2: 44 × 50)',font=F(24),fill=(255,255,255),anchor='lm')
x=20;y=74
lg.line([(x,y),(x+50,y)],fill=(255,244,120),width=7);lt(x+60,y,'main route');x+=230
lg.ellipse([x,y-9,x+18,y+9],fill=(255,214,40),outline=(60,40,0),width=3);lt(x+28,y,'coin (28 here)');x+=250
lg.polygon([(x+12,y-13),(x+25,y),(x+12,y+13),(x-1,y)],fill=(214,60,220),outline=(255,255,255));lt(x+36,y,'HIDE_SPOTS 1-12 (empty for now)');x+=490
lg.line([(x,y),(x+40,y)],fill=(230,60,50),width=5);lt(x+50,y,'Thornbug patrol (5)');x+=300
x=20;y=116
lg.rectangle([x,y-10,x+30,y+10],fill=(98,76,56));lt(x+40,y,'cliff / rock (natural walls)');x+=400
lg.rectangle([x,y-10,x+30,y+10],fill=(40,32,90));lt(x+40,y,'cave (roofed)');x+=250
lg.rectangle([x,y-10,x+30,y+10],fill=(40,170,200));lt(x+40,y,'water (deep: sends Pip back to the last dry spot)')
lt(20,160,'The west third lies in the cliff\'s evening shadow: the shrine and grotto glow there. The old zone 2 was only the bridge crossing (E).',18,(200,200,210))
out=Image.new('RGB',(S,S+190),(24,24,30));out.paste(im.convert('RGB'),(0,0));out.paste(L.convert('RGB'),(0,S))
out.save('/home/claude/clover/final2/zone2_map.png');out.resize((1000,int((S+190)*1000/S)),Image.LANCZOS).save('/home/claude/clover/work2/map_small.png')
print(out.size)
