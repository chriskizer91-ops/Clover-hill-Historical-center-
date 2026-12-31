"""The 1 MB of video memory: two picture buffers on the left, 22 texture pages on the right, palettes in the leftover lines."""
import numpy as np, os
from PIL import Image
from psx import VRAM
def c15(rgb,semi=False):
    r,g,b=[int(min(31,max(0,round(float(v)/255*31)))) for v in rgb[:3]]; k=r|(g<<5)|(b<<10); return (k if k else 1)|(0x8000 if semi else 0)    # 0 would be see-through
def kmeans(px,k,seed=0,it=14):
    """k colours for a picture; px: n x 3, 0..255"""
    px=px.astype(float); u,cnt=np.unique((px/8).round().astype(int),axis=0,return_counts=True); u=u*8.
    if len(u)<=k: return np.clip(u,0,255)
    w=np.array([.9,1.2,.7]); U=u*w; r=np.random.RandomState(seed); C=[U[cnt.argmax()]]
    for _ in range(k-1): d=((U[:,None]-np.array(C)[None])**2).sum(-1).min(1)*np.sqrt(cnt); C.append(U[d.argmax()])
    C=np.array(C)
    for _ in range(it):
        a=((U[:,None]-C[None])**2).sum(-1).argmin(1)
        for i in range(k):
            m=a==i
            if m.any(): C[i]=(U[m]*cnt[m][:,None]).sum(0)/cnt[m].sum()
    return np.clip(C/w,0,255)
class Tex:
    """what a polygon has to know about a picture: page word, palette word, place inside the page, size, average colour"""
    def __init__(s,**k): s.__dict__.update(k)
    def uv(s,a,b): return int(np.clip(round(s.u+a),0,255)),int(np.clip(round(s.v+b),0,255))
    def tw(s):                                                                 # texture window: repeat this 2^n sized tile
        return 0xE2000000|(((~(s.w-1)&255)>>3))|((((~(s.h-1))&255)>>3)<<5)|((s.u>>3)<<10)|((s.v>>3)<<15)
class Memory:
    def __init__(s): s.T={}; s.rects=[]; s.cl=[]; VRAM[:]=0; s.free=[(x,y) for y0 in(240,496) for y in range(y0,y0+16) for x in range(0,320,16)]; s.used=set()
    def clut(s,rows,n):                                                        # rows of colours, one below the other
        w=max(1,n//16)
        for (x,y) in s.free:
            if x+w*16>320: continue
            if all((x+16*i,y+j) not in s.used for i in range(w) for j in range(len(rows))) and all((x+16*i,y+j) in s.free for i in range(w) for j in range(len(rows))):
                for i in range(w):
                    for j in range(len(rows)): s.used.add((x+16*i,y+j))
                for j,r in enumerate(rows): VRAM[y+j,x:x+len(r)]=r
                return (x//16)|(y<<6)
        raise MemoryError('no room for a palette')
    def put(s,name,im,bits,page,u,v,fades=1,fadeto=None,semi=False,abr=0,colors=None,two=None):
        """im: h x w x 4. page: (column 0..10, row 0..1). u,v: dots inside the page. fades: palettes that melt towards the average colour (or fadeto)"""
        im=np.asarray(im.convert('RGBA') if isinstance(im,Image.Image) else im); h,w=im.shape[:2]; k=colors or (15 if bits==4 else 255); op=im[...,3]>127; px=im[op][:,:3]
        assert u+w<=256 and v+h<=256,name
        C=kmeans(px,k) if len(px) else np.zeros((1,3)); wt=np.array([.9,1.2,.7]); idx=np.zeros((h,w),int); idx[op]=((px[:,None].astype(float)*wt-C[None]*wt)**2).sum(-1).argmin(1)+1; mean=px.mean(0) if len(px) else np.zeros(3)
        rows=[]
        for f in range(fades):
            t=f/fades; to=mean if fadeto is None else np.array(fadeto,float)
            if two is not None: gn=(C[:,1]>C[:,0]*1.02)[:,None]; to=np.where(gn,two[0],two[1])
            D=C*(1-t)+to*t; row=[0]+[c15(c,semi) for c in D]; rows.append(row+[0]*((16 if bits==4 else 256)-len(row)))
        n=16 if bits==4 else 256; clut=s.clut(rows,n); x0=320+page[0]*64; y0=page[1]*256
        per=4 if bits==4 else 2; assert u%per==0 and w%per==0,name
        block=np.zeros((h,w//per),np.uint16)
        for q in range(per): block|=(idx[:,q::per]<<(q*(16//per))).astype(np.uint16)
        xh=x0+u//per; r=(xh,y0+v,w//per,h)
        for o in s.rects: assert r[0]+r[2]<=o[0] or o[0]+o[2]<=r[0] or r[1]+r[3]<=o[1] or o[1]+o[3]<=r[1],f'{name} lies on {o[4]}'
        s.rects.append(r+(name,bits)); VRAM[y0+v:y0+v+h,xh:xh+w//per]=block
        # a picture that starts beyond dot 255 of its page belongs to the next page
        tp=(5+page[0])|(page[1]<<4)|(abr<<5)|((0 if bits==4 else 1)<<7)|0x200
        s.T[name]=Tex(name=name,tp=tp,clut=clut,u=u,v=v,w=w,h=h,mean=mean,bits=bits,fades=fades,two=two,colors=len(np.unique(idx[op])) if op.any() else 0,img=np.dstack([(np.vstack([[0,0,0],C])[idx]).astype(np.uint8),(idx>0).astype(np.uint8)*255])); return s.T[name]
    def keep_eyes(s,row):                                                      # the strip with his open eyes has a second place, for after a blink
        p=s.T['pip']; s.rects.append((608,128,32,20,'eyes',8)); s.T['eyes']=Tex(**{**p.__dict__,'name':'eyes','u':64,'v':128,'w':64,'h':20,'img':p.img[row:row+20,:64]})
    def far_eyes(s,row):                                                       # a third strip: two plain dark eyes with one light each, for when he is small and every dot counts
        p=s.T['pip']; raw=VRAM[0:128,576:640].astype(int); I=np.empty((128,128),int); I[:,0::2]=raw&255; I[:,1::2]=raw>>8; first={}
        for k,c in zip(I.ravel(),p.img[...,:3].reshape(-1,3)): first.setdefault(int(k),c)
        first.pop(0,None); K=np.array(list(first)); C=np.array([first[k] for k in K]).astype(float); near=lambda c: int(K[((C-np.array(c,float))**2).sum(1).argmin()])
        q=I[54:74,:64].copy(); skin=I[54:74,:64]; y,x=np.mgrid[0:20,0:64]
        for sg in(-1,1):
            cx=31.5+sg*13.6; e=((x-cx)/7.6)**2+((y-9.6)/9.4)**2<1; q[e]=np.where(y[e]<14,near((243,126,34)),near((252,230,202)))
            q[((x-cx)/5.4)**2+((y-9.4)/7.6)**2<1]=near((36,20,18)); q[((x-cx+1.6)/2.3)**2+((y-6.2)/2.4)**2<1]=near((255,255,255))
        s.rects.append((608,148,32,20,'far eyes',8)); s.T['far eyes']=Tex(**{**p.__dict__,'name':'far eyes','u':64,'v':148,'w':64,'h':20,'img':np.dstack([np.vectorize(lambda k:first[k][0])(q),np.vectorize(lambda k:first[k][1])(q),np.vectorize(lambda k:first[k][2])(q),q*0+255]).astype(np.uint8)}); VRAM[148:168,608:640]=(q[:,0::2]|(q[:,1::2]<<8)).astype(np.uint16)
