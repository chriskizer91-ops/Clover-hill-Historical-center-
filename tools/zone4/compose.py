from PIL import Image,ImageDraw,ImageFont
import os
S='final4/shots/';F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def L(n):return Image.open(n).convert('RGB')
def row(ims,h):
    ims=[i.resize((int(i.width*h/i.height),h),Image.LANCZOS) for i in ims];o=Image.new('RGB',(sum(i.width for i in ims)+8*(len(ims)-1),h),(24,24,30));x=0
    for i in ims:o.paste(i,(x,0));x+=i.width+8
    return o
def cap(im,t,f=22):
    o=Image.new('RGB',(im.width,im.height+40),(24,24,30));o.paste(im,(0,40));ImageDraw.Draw(o).text((10,20),t,font=F(f),fill=(255,255,255),anchor='lm');return o
def stack(rows):
    w=max(r.width for r in rows);o=Image.new('RGB',(w,sum(r.height for r in rows)+8*(len(rows)-1)),(24,24,30));y=0
    for r in rows:o.paste(r,(0,y));y+=r.height+8
    return o
b=sorted(os.listdir('work4/before'));a=['a1_gate','a2_path','a3_lake','a4_star','a5_reflect','a6_shadow','a7_lookback']
stack([cap(row([L('work4/before/'+n) for n in b],520),'BEFORE: zone 4 as published (80 x 76, about 350,000 triangles a frame)'),cap(row([L(S+n+'.png') for n in a],520),'AFTER: gate, path, lake, summit + star, lake mirror, forest edge, looking back (about 1.5 million triangles a frame)')]).save('final4/zone4_before_after.jpg',quality=88)
row([L(S+n+'.png') for n in['p1_summit_vista','p2_lake_mirror','p3_forest_light','p4_waterfall','p5_bridge','p6_crag']],800).save('final4/zone4_postcards.jpg',quality=88)
for k,t in(('rays','Sun shafts (god rays): off / on'),('ao','Ambient occlusion (soft dark in the creases): off / on'),('dof','Far-distance blur (depth of field): off / on')):
    cap(row([L(S+f'k_{k}_off.png'),L(S+f'k_{k}_on.png')],900),t).save(f'final4/trick_{k}_off_on.jpg',quality=88)

sh=Image.open(S+'k_impostor_sheet.png').convert('RGBA');bg=Image.new('RGBA',sh.size,(40,44,52,255));bg.alpha_composite(sh);cap(bg.convert('RGB'),'Impostors: each kind of tree photographed from 8 sides at load (oak, elder, pine, birch). Far trees are these photos.',20).save('final4/trick_impostor_sheet.jpg',quality=88)
O='work4/sculpt/out/'
cap(row([L(O+'sculpt_mill_full_clay.png'),L(O+'sculpt_mill_door_clay.png'),L(S+'k_mill_wire.png'),L(S+'k_mill_game.png')],900),'Windmill: sculpt, 9.1 million triangles (2 views) / game model wire mesh, 11,416 triangles / game model wearing the baked maps',22).save('final4/sculpt_vs_game_windmill.jpg',quality=88)
cap(row([L(O+f'sculpt_rock{k}_clay.png') for k in 'ABC']+[L(O+'z4_rock_n.jpg'),L(S+'p6_crag.png')],700),'Rocks: three sculpts of 2.1 million triangles each / the baked bump picture (normal map) / in the game on models of about 2,000',22).save('final4/sculpt_vs_game_rocks.jpg',quality=88)
for n,t in(('a5_reflect','Real reflection: the valley drawn a second time, upside down, for the lake'),('p1_summit_vista','Height fog: mist pools in the low ground')):L(S+n+'.png').save(f'final4/trick_{"reflection" if n[0]=="a" else "height_fog"}.jpg',quality=88)
print('composed')
