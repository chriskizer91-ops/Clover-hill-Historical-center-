"""python3 strip.py shot u,u,u.. width out.jpg [cols]"""
from shots import *;import json
sec={q['id']:q['secs'] for q in json.load(open(HERE+'/../plan.json'))['shots']};f=Film(verbose=False);W=int(sys.argv[3]);I=[];cols=int(sys.argv[5]) if len(sys.argv)>5 else 3
for id in sys.argv[1].split(','):
    for u in [float(x) for x in sys.argv[2].split(',')]:im=np.ascontiguousarray(f.picture(id,u,sec[id],W,W*9//16,spp=2,more=1));cv2.putText(im,f'{id} {u:g}',(6,W*9//16-8),0,.5,(255,255,0),1,cv2.LINE_AA);I.append(im)
while len(I)%cols:I.append(I[0]*0)
save(sys.argv[4],np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),92)
