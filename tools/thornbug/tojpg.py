from PIL import Image;import shutil
O='/home/claude/clover/bugwork/out/';D='/home/claude/clover/assets/sw/'
for k,q,ss in(('color',86,1),('normal',90,0),('orm',86,1)):Image.open(O+f'bug4_{k}.png').convert('RGB').save(D+f'bug4_{k}.jpg',quality=q,subsampling=ss,optimize=True)
shutil.copy(O+'bug_mesh.png',D+'bug_mesh.png')
