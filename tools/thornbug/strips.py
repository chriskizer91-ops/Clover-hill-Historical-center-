import sys;sys.path.insert(0,'/home/claude/clover/bugwork')
from compose import font
from PIL import Image,ImageDraw
rows=[('z2',[0,2,4,7,11,16,24,36],'Zone 2, PS1 Creek: the voxel Thornbug falls apart into its own cubes, which tumble and bounce'),
      ('z3',[0,2,4,7,12,18,26,30],'Zone 3, cel-shaded: squashed flat, X eyes, then dizzy eyes and spinning stars, then a cartoon puff'),
      ('z4',[0,2,4,7,12,20,34,60],'Zone 4, real 3D: a quick squash, then the shell cracks into glossy shards that bounce and settle, in soft dust')]
w,h=230,270;img=Image.new('RGB',(8*w+9*4,len(rows)*(h+40)+50),(250,246,236));d=ImageDraw.Draw(img)
d.text((10,10),'Stomping a Thornbug in each zone (frames left to right, 1/30 s steps: 0, 2, 4, 7 ... frames after the stomp)',fill=(43,33,24),font=font(20))
for r,(z,fr,lab) in enumerate(rows):
    y=46+r*(h+40);d.text((8,y),lab,fill=(60,50,40),font=font(16,False))
    for i,n in enumerate(fr):
        t=Image.open(f'/tmp/st/{z}_{n}.png').convert('RGB').crop((60,400,660,1100)).resize((w,h),Image.LANCZOS);img.paste(t,(4+i*(w+4),y+26))
img.save('/home/claude/clover/final_bug/stomp_effects_strip.jpg',quality=88);print(img.size)
