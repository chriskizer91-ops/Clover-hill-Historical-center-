import json,shutil
from common import pack_png
O='out/';D='/home/claude/clover/assets/sw/'
r=json.load(open(O+'rocks.json'));m=json.load(open(O+'mill.json'))
man=dict(meshes=r['manifest']['meshes'],sculpt=dict(rocks=r['stats'],mill=m['stats']),RP=m['RP'])
n=pack_png(D+'z4_mesh.png',man,[open(O+'rocks.bin','rb').read()]);print('mesh bytes',n)
for a in('mill','rock'):
    for k in 'cno':shutil.copy(f'{O}z4_{a}_{k}.jpg',f'{D}z4_{a}_{k}.jpg')
