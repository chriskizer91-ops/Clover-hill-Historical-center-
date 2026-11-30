from PIL import Image;import shutil
for n,q in[('color',90),('normal',88),('orm',90)]:Image.open(f'pip4_{n}.png').convert('RGB').save(f'/home/claude/clover/assets/sw/pip4_{n}.jpg',quality=q,subsampling=0 if n!='color' else 2)
shutil.copy('pip4_mesh.png','/home/claude/clover/assets/sw/pip4_mesh.png')
