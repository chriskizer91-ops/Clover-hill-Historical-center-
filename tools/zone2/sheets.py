from PIL import Image, ImageDraw, ImageFont
R='/home/claude/clover/'
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
FR=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
def load(f,W):
    im=Image.open(R+f).convert('RGB');return im.resize((W,int(im.height*W/im.width)),Image.LANCZOS)
def sheet(out,title,rows,W=300,sub=None,pad=8):
    # rows: list of (rowLabel, colour, [(file, caption)])
    ims=[[(load(f,W),c) for f,c in r[2]] for r in rows];n=max(len(r) for r in ims);h=ims[0][0][0].height
    capH=40 if any(c for r in ims for _,c in r) else 0
    Wt=n*(W+pad)+pad;Ht=70+(30 if sub else 0)+len(rows)*(h+capH+44)+pad
    g=Image.new('RGB',(Wt,Ht),(22,22,28));d=ImageDraw.Draw(g);d.text((pad+2,14),title,font=F(30),fill=(255,255,255))
    if sub:d.text((pad+2,56),sub,font=FR(18),fill=(190,190,205))
    y=70+(30 if sub else 0)
    for (lab,col,_),row in zip(rows,ims):
        d.text((pad+2,y+6),lab,font=F(22),fill=col);y+=38
        for i,(im,c) in enumerate(row):
            x=pad+i*(W+pad);g.paste(im,(x,y))
            if c:
                for k,line in enumerate(c.split('\n')[:2]):d.text((x+2,y+h+3+k*18),line,font=FR(15),fill=(215,215,225))
        y+=h+capH+6
    g.save(R+out);print(out,g.size)
A='final2/after/';B='final2/before/'
caps=['Just through the zone 1 gate','Start of the bridge','On the bridge, looking along the creek','Meadow beside the path','Far bank, heading for the exit','Off the path on the far bank','Looking back from the exit']
sheet('final2/zone2_before_after.png','Zone 2 · PS1 Creek · before and after (phone portrait, same 7 spots along the route)',
 [('BEFORE  ·  44 × 50, one creek crossing, close fog wall',(200,200,205),[(B+f's{i}.png',caps[i]) for i in range(7)]),
  ('AFTER  ·  100 × 100 valley, no fog wall, painted light',(255,232,150),[(A+f's{i}.png',caps[i]) for i in range(7)])],W=290)
P='work2/fin/'
sheet('final2/zone2_postcards.png','Zone 2 · PS1 Creek · postcards',
 [('',(255,255,255),[(P+'vista.png','The porch lookout: first sight of the valley'),(P+'lake.png','The lake island and its stepping stones'),(P+'falls.png','The waterfall beside the misty pass'),(P+'overlook.png','The overlook and the painted backdrop')])],W=400)
sheet('final2/zone2_ps1_tricks.png','Zone 2 · the PS1 tricks, one per picture',
 [('',(255,255,255),[(P+'vista.png','SPYRO: no fog wall. Far ground and cliffs\nare flat colours and fewer triangles.'),(P+'overlook.png','FINAL FANTASY IX: the land to the east is\none flat painting made of his pictures.'),(P+'grotto_in.png','PAINTED LIGHT: crystal and torch glow are\ncolours on triangle corners, as is the shade.'),
  (P+'falls.png','WATERFALL: strips with his water picture\nsliding down, spray sprites at the foot.'),(P+'shrine.png','LIGHT SHAFTS: see-through glowing strips;\nfireflies and leaves are tiny sprites.'),(P+'mist.png','THE OLD TRICK, kept in one place:\nfog in the pass hides the next zone.')])],W=330)
for n in ['vista','lake','falls','overlook','shrine','bridge','grotto_out','grotto_in','west']:
    Image.open(R+P+n+'.png').save(R+f'final2/postcard_{n}.png')

Image.open(R+P+'gorge.png').save(R+'final2/extra_gorge_backdrop_camera_over_water.png')
M='work2/mo/'
sheet('final2/transform_1to2_strip.png','Zone 1 → 2 gate: Pip turns from a flat picture into blocks, then a PS1 model (on the new porch)',
 [('',(255,255,255),[(M+f'a{i}.png','') for i in [0,1,2,3,4,5,9]])],W=270)
Image.open(R+M+'a3.png').save(R+'final2/transform_1to2.png')
Zb='work2/z34b/';Za='work2/z34a/';names=['z3_start','z3_terrace','z3_pines','z4_start','z4_path','z4_pond','z4_star']
caps=['Zone 3 start: cel-shaded Pip, pillars','Zone 3 terrace: bounce pads, gate','Zone 3 pine ring and wind swirl','Zone 4 start: real-3D Pip, shadows','Zone 4 path, grass, windmill','Zone 4 pond reflection','Zone 4 windmill and the star']
sheet('final2/zones3_4_unchanged.png','Zones 3 and 4 after moving 50 further along: same views, old build (top) and new build (bottom)',
 [('BEFORE (old positions)',(200,200,205),[(Zb+n+'.png',c) for n,c in zip(names,caps)]),('AFTER (everything moved by one offset, ZO = -50)',(255,232,150),[(Za+n+'.png',c) for n,c in zip(names,caps)])],W=290,
 sub='Solids, coins, enemies and tips match exactly after the shift; triangle and draw-call counts are identical; pictures differ only by wind-blown grass and the coin total in the HUD.')
