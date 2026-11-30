from PIL import Image, ImageDraw, ImageFont
import os
R='/home/claude/clover/';SH=R+'final3/shots/'
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
Fr=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
BG=(22,22,28)
def load(p):return Image.open(p).convert('RGB')
def fit(im,h):return im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
def wrap(d,text,font,maxw):
    out=[];line=''
    for w in text.split(' '):
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=maxw:line=t
        else:out.append(line);line=w
    if line:out.append(line)
    return out
def sheet(title,tiles,path,th=760,cols=None,cap_h=74,pad=10):
    cols=cols or len(tiles);ims=[fit(t[0],th) for t in tiles];tw=max(i.width for i in ims);rows=(len(tiles)+cols-1)//cols
    W=cols*(tw+pad)+pad;H=70+rows*(th+cap_h+pad)+pad;g=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(g);d.text((pad+4,20),title,font=F(30),fill=(255,255,255))
    for k,(t,im) in enumerate(zip(tiles,ims)):
        x=pad+(k%cols)*(tw+pad);y=70+(k//cols)*(th+cap_h+pad);g.paste(im,(x+(tw-im.width)//2,y))
        for li,l in enumerate(wrap(d,t[1],Fr(17),tw-8)[:3]):d.text((x+4,y+th+6+li*21),l,font=Fr(17),fill=(226,226,232))
    g.save(path);print(path,g.size)
# ---- before / after ----
names=['1_start','2_pillars','3_terrace','4_pines','5_mushroom','6_gate4','7_lookback']
caps=['Just through the gate','The pillar spiral','Top of the spiral, by the torch','Inside the ring of 60 pines','A bounce mushroom','The gate to zone 4','Looking back from the terrace']
th=640;bf=[fit(load(R+'final3/before/before_%s.png'%n),th) for n in names];af=[fit(load(SH+'after_%s.png'%n),th) for n in names]
tw=bf[0].width;pad=8;W=len(names)*(tw+pad)+pad+44;H=64+2*(th+pad)+44
g=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(g);d.text((12,16),'Clover Hill · Zone 3 · before (top) and after (bottom), same spots, phone portrait',font=F(26),fill=(255,255,255))
for k in range(len(names)):
    x=44+pad+k*(tw+pad);g.paste(bf[k],(x,64));g.paste(af[k],(x,64+th+pad));d.text((x+4,64+2*(th+pad)+6),caps[k],font=Fr(17),fill=(226,226,232))
for y,t in[(64,'BEFORE'),(64+th+pad,'AFTER')]:
    lab=Image.new('RGB',(th,40),BG);ld=ImageDraw.Draw(lab);ld.text((th//2,20),t,font=F(24),fill=(255,244,120),anchor='mm');g.paste(lab.rotate(90,expand=True),(2,y))
g.save(R+'final3/zone3_before_after.png');print('before_after',g.size)
# ---- postcards ----
P=[('postcard_1_sun_over_the_bay','Sun over the bay: the drawn sun, sea stacks and a palm on the east beach'),('postcard_2_the_crossing','The crossing: jetty, stepping stones, the pillar spiral, the terrace and (far off) zone 4\'s windmill'),
   ('postcard_3_lagoon_and_hut','The lagoon: islet, lily pads, the hut and its chimney smoke, seen from the tall grass'),('postcard_4_from_the_overlook','From the terrace overlook: the lighthouse rock and the east beach'),
   ('postcard_5_lighthouse_gallery','On the lighthouse gallery, reached by bouncing off the mushroom'),('postcard_6_lighthouse_and_sun','The lighthouse against the sun, from the beach')]
sheet('Clover Hill · Zone 3 · postcards',[(load(SH+n+'.png'),c) for n,c in P],R+'final3/zone3_postcards.png',th=800)
# ---- tricks ----
T=[('trick_01a_blur_glow_grade_OFF','1a · The picture with the finishing steps switched OFF (for comparison)'),('trick_01b_blur_glow_grade_ON','1b · ON: far things go soft, the sky and sun glow, colours are graded (Wind Waker)'),
   ('trick_02_toon_sea_foam_rings','2 · Cartoon sea: sliding wave lines, white foam rings round every stone and shore'),('trick_03_foam_ring_wading','3 · Pip wades: he gets a foam ring of his own, and ripples'),
   ('trick_04_wind_trails','4 · Curly white wind trails'),('trick_05_puffy_smoke','5 · Puffy smoke from the hut chimney'),('trick_06_puff_cloud_dust','6 · A puff cloud where a Thornbug was; the same puffs are Pip\'s dust'),
   ('trick_07_sun_rays_painted_clouds','7 · Cartoon sun with turning rays; clouds are his pictures flattened to 3 tones'),('trick_08_flowers_in_footsteps','8 · Okami: flowers and grass spring up in Pip\'s footsteps'),
   ('trick_09_sea_of_grass_bending','9 · The sea of grass parts around Pip as he runs')]
tiles=[(load(SH+n+'.png'),c) for n,c in T]
sheet('Clover Hill · Zone 3 · one picture per trick',tiles,R+'final3/zone3_tricks.png',th=700,cols=5)
# brush line + face on one wide strip
ink=load(R+'work3/fin/ink_crop.png');ims=[load(R+'work3/fin/face_%d.png'%k) for k in [0,1,2,4,5,6]];w,h=ims[0].size;cx,cy=int(w*.5),int(h*.497);r=int(w*.1)
faces=[im.crop((cx-r,cy-r,cx+r,cy+r)).resize((300,300),Image.LANCZOS) for im in ims];flab=['open','glance left','glance right','blink','happy (coin!)','startled (ouch)']
ink=fit(ink,400);W=ink.width+30+6*310+20;g=Image.new('RGB',(W,520),BG);d=ImageDraw.Draw(g)
d.text((12,14),'10 · Brush-stroke ink line (Okami)',font=F(22),fill=(255,255,255));g.paste(ink,(12,56));d.text((12,468),'The outline swells and thins like a brush stroke.',font=Fr(18),fill=(200,200,210))
x0=ink.width+42;d.text((x0,14),'11 · Pip\'s face is drawn: six of the eight eye drawings the game swaps (Wind Waker)',font=F(22),fill=(255,255,255))
for k,f in enumerate(faces):g.paste(f,(x0+k*310,56));d.text((x0+k*310+150,376),flab[k],font=Fr(20),fill=(226,226,232),anchor='mm')
d.text((x0,420),'He blinks every few seconds, glances at the nearest coin or Thornbug, smiles when he grabs a coin, and looks startled when hit.',font=Fr(18),fill=(200,200,210))
g.save(R+'final3/zone3_tricks_ink_and_face.png');print('ink+face',g.size)
g.crop((0,0,ink.width+24,480)).save(SH+'trick_10_brush_ink_outline.png');g.crop((x0-10,0,W,460)).save(SH+'trick_11_expressive_face.png')
# ---- transformation strip ----
fr=[fit(load(R+'work3/mo/b%d.png'%i),700) for i in [0,1,2,3,4,9]];g=Image.new('RGB',(sum(f.width for f in fr)+10*7,790),BG);d=ImageDraw.Draw(g);x=10
d.text((12,14),'Zone 2 → 3: Pip changes from the PS1 fox to the cel-shaded fox as the ring rises (ink first, then colour)',font=F(24),fill=(255,255,255))
for f in fr:g.paste(f,(x,60));x+=f.width+10
g.save(R+'final3/transform_2to3_strip.png');print('strip',g.size)
# ---- zone 4 proof ----
z4=load(R+'work3/z4_compare.jpg');c=[fit(load(R+'work3/mo/c%d.png'%i),560) for i in [0,2,4,9]];end=fit(load(R+'work3/play/end.png'),560)
W=max(z4.width,sum(f.width for f in c)+end.width+70);g=Image.new('RGB',(W,z4.height+60+640),BG);d=ImageDraw.Draw(g)
d.text((12,12),'Zone 4 still works, 46.5 units further along: the same seven views before (top row) and after (bottom row)',font=F(24),fill=(255,255,255));g.paste(z4,(0,50))
y=z4.height+60;d.text((12,y),'Zone 3 → 4: the cel fox becomes the real-3D fox (with a real shadow)',font=F(22),fill=(255,255,255));x=10
for f in c:g.paste(f,(x,y+40));x+=f.width+10
d.text((x+20,y),'End card after a full playthrough',font=F(22),fill=(255,255,255));g.paste(end,(x+20,y+40))
g.save(R+'final3/zone4_still_works.png');print('zone4',g.size)
