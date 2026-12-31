#!/usr/bin/env python3
"""Loads our meadow into the real thing and compares. Chocolate Doom is DOOM's own released program made to run on today's computers without changing how it draws.
   proof_doom.py DIR     DIR holds an unpacked chocolate-doom and freedoom (Ubuntu packages, dpkg -x): DIR/usr/games/chocolate-doom, DIR/usr/share/games/doom/freedoom1.wad
Not needed for the film."""
import sys,os,struct,subprocess,time,math,numpy as np
from PIL import Image
from doom import Engine,HERE
import level
D=os.path.abspath(sys.argv[1]); IWAD=D+'/usr/share/games/doom/freedoom1.wad'; TMP=D+'/proof'; os.makedirs(TMP,exist_ok=True)
def wad(fn):
    w=open(fn,'rb').read(); n,o=struct.unpack('<ii',w[4:12]); return [(w[o+16*i+8:o+16*i+16].rstrip(b'\0').decode(),w[slice(*(lambda p,l:(p,p+l))(*struct.unpack('<ii',w[o+16*i:o+16*i+8])))]) for i in range(n)]
O=wad(HERE+'/data/meadow.wad'); F=wad(IWAD); G={}; [G.setdefault(n,b) for n,b in O]; I={}; [I.setdefault(n,b) for n,b in F]
# every scenery sprite borrows the name of one of DOOM's own standing things
LEND=dict(zip('OAKT BRCH PINE BUSH BUSS GRAS GRSS FLBL FLBS FLYL FLYS ROCK RCKS SIGN REED MILL'.split(),[('TRE2',54),('TRE1',43),('SMIT',47),('COL1',30),('COL2',31),('COL3',32),('COL4',33),('ELEC',48),('POL5',24),('SHOT',2001),('MGUN',2002),('LAUN',2003),('POL1',25),('POL4',27),('COL6',37),('POL2',28)]))
def names(blob): return [blob[4+8*i:12+8*i].rstrip(b'\0').decode().upper() for i in range(struct.unpack('<i',blob[:4])[0])]
def textures(blob,pn):
    out=[]
    for i in range(struct.unpack('<i',blob[:4])[0]):
        p=struct.unpack('<i',blob[4+4*i:8+4*i])[0]; n=blob[p:p+8].rstrip(b'\0').decode(); m,w,h,z,k=struct.unpack('<ihhih',blob[p+8:p+22]); out.append((n,m,w,h,[(x,y,pn[q],a,b) for x,y,q,a,b in (struct.unpack('<hhhhh',blob[p+22+10*j:p+32+10*j]) for j in range(k))]))
    return out
def build(pos,ang):
    e=Engine(); e.level('E1M1'); e.say('tree '+TMP+'/tree.txt'); T=[t for t in e.map['things']]; e.scene(0,(*pos,level.EYE,ang),[(n,'A',x,y,0,270,0) for n,x,y,z in T]); ours,_=e.draw(); e.close()
    L=[]; add=lambda n,b=b'': L.append((n,b))
    add('PLAYPAL',G['PLAYPAL']*14); add('COLORMAP',G['COLORMAP']+G['COLORMAP'][:512])
    mine=textures(G['TEXTURE1'],names(G['PNAMES'])); have={t[0] for t in mine}; tx=[t for t in textures(I['TEXTURE1'],names(I['PNAMES'])) if t[0] not in have]+mine
    if 'TEXTURE2' in I: tx+=[t for t in textures(I['TEXTURE2'],names(I['PNAMES'])) if t[0] not in have]; add('TEXTURE2',struct.pack('<i',0))
    pn=sorted({p[2] for t in tx for p in t[4]}); ix={n:i for i,n in enumerate(pn)}; add('PNAMES',struct.pack('<i',len(pn))+b''.join(n.encode().ljust(8,b'\0') for n in pn)); body=b'';off=[]
    for n,m,w,h,ps in tx: off.append(4+4*len(tx)+len(body)); body+=n.encode().ljust(8,b'\0')+struct.pack('<ihhih',m,w,h,0,len(ps))+b''.join(struct.pack('<hhhhh',x,y,ix[q],a,b) for x,y,q,a,b in ps)
    add('TEXTURE1',struct.pack('<i',len(tx))+struct.pack('<%di'%len(tx),*off)+body)
    for n in names(G['PNAMES']): add(n,G[n])
    add('SS_START')
    for a,(b,_) in LEND.items(): add(b+'A0',G[a+'A0'] if a!='MILL' else G['MILLA1'])
    blank=struct.pack('<hhhhi',1,1,0,0,12)+b'\xff'
    for n,b in F:
        if n.startswith('PISG') or n.startswith('PISF'): add(n,blank)
    add('SS_END'); add('FF_START'); a=[n for n,_ in O]
    for n in a[a.index('F_START')+1:a.index('F_END')]:
        if n!='F_SKY1': add(n,G[n])
    add('FF_END')
    # the map, with the cut our engine made of it
    m=a.index('E1M1'); M=dict(O[m+1:m+6]); t=open(TMP+'/tree.txt').read().split('\n'); ns,nu,nn=map(int,t[0].split()); S=[list(map(int,l.split())) for l in t[1:1+ns]]; U=[list(map(int,l.split())) for l in t[1+ns:1+ns+nu]]; N=[list(map(int,l.split())) for l in t[1+ns+nu:1+ns+nu+nn]]
    V=[struct.unpack('<hh',M['VERTEXES'][4*i:4*i+4]) for i in range(len(M['VERTEXES'])//4)]; vi={}; [vi.setdefault(v,i) for i,v in enumerate(V)]
    def v(x,y):
        if (x,y) not in vi: vi[(x,y)]=len(V); V.append((x,y))
        return vi[(x,y)]
    seg=b''.join(struct.pack('<HHHHHh',v(q[0],q[1]),v(q[2],q[3]),q[4],q[5],q[6],q[7]) for q in S); ch=lambda c:(0x8000|(-1-c)) if c<0 else nn-1-c
    nod=b''.join(struct.pack('<hhhhhhhhhhhhHH',*q[:12],ch(q[12]),ch(q[13])) for q in N[::-1]); lines=[struct.unpack('<hhhhhhh',M['LINEDEFS'][14*i:14*i+14]) for i in range(len(M['LINEDEFS'])//14)]
    x0=min(p[0] for p in V)-8;y0=min(p[1] for p in V)-8;cw=(max(p[0] for p in V)-x0)//128+1;rh=(max(p[1] for p in V)-y0)//128+1; blk=[];bo=[];q=4+cw*rh
    for r in range(rh):
        for c in range(cw):
            X,Y=x0+128*c,y0+128*r; l=[0]+[i for i,g in enumerate(lines) if min(V[g[0]][0],V[g[1]][0])<=X+128 and max(V[g[0]][0],V[g[1]][0])>=X and min(V[g[0]][1],V[g[1]][1])<=Y+128 and max(V[g[0]][1],V[g[1]][1])>=Y]+[-1]; bo.append(q); blk+=l; q+=len(l)
    th=struct.pack('<hhhhh',*pos,ang,1,7)+b''.join(struct.pack('<hhhhh',int(x),int(y),270,LEND[n][1],7) for n,x,y,z in T); k=len(M['SECTORS'])//26
    for n,b in (('E1M1',b''),('THINGS',th),('LINEDEFS',M['LINEDEFS']),('SIDEDEFS',M['SIDEDEFS']),('VERTEXES',b''.join(struct.pack('<hh',*p) for p in V)),('SEGS',seg),('SSECTORS',b''.join(struct.pack('<hh',*u) for u in U)),('NODES',nod),('SECTORS',M['SECTORS']),('REJECT',bytes((k*k+7)//8)),('BLOCKMAP',struct.pack('<hhhh',x0,y0,cw,rh)+struct.pack('<%dH'%len(bo),*bo)+struct.pack('<%dh'%len(blk),*blk))): add(n,b)
    out=b'';d=b''
    for n,b in L: d+=struct.pack('<ii',12+len(out),len(b))+n.encode().ljust(8,b'\0'); out+=b
    open(TMP+'/meadow_in_doom.wad','wb').write(b'PWAD'+struct.pack('<ii',len(L),12+len(out))+out+d); return ours
def real():
    open(TMP+'/doom.cfg','w').write('screenblocks 11\ndetaillevel 0\nshow_messages 0\nusegamma 0\nsfx_volume 0\nmusic_volume 0\n'); open(TMP+'/choc.cfg','w').write('fullscreen 0\nwindow_width 320\nwindow_height 200\naspect_ratio_correct 0\nstartup_delay 0\nshow_endoom 0\nvga_porch_flash 0\nsmooth_pixel_scaling 0\nforce_software_renderer 1\nsnd_musicdevice 0\nsnd_sfxdevice 0\nshow_diskicon 0\n')
    env=dict(os.environ,DISPLAY=':93',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',LD_LIBRARY_PATH=D+'/usr/lib/x86_64-linux-gnu',HOME=TMP); X=subprocess.Popen(['Xvfb',':93','-screen','0','320x200x24'],stderr=subprocess.DEVNULL); time.sleep(1.5)
    P=subprocess.Popen([D+'/usr/games/chocolate-doom','-iwad',IWAD,'-merge',TMP+'/meadow_in_doom.wad','-warp','1','1','-skill','3','-nomonsters','-nosound','-window','-config',TMP+'/doom.cfg','-extraconfig',TMP+'/choc.cfg'],env=env,stdout=open(TMP+'/log.txt','w'),stderr=subprocess.STDOUT)
    try:
        time.sleep(7); r=subprocess.run(['ffmpeg','-loglevel','error','-y','-f','x11grab','-draw_mouse','0','-video_size','320x200','-i',':93','-frames:v','1',TMP+'/real.png']); return np.asarray(Image.open(TMP+'/real.png').convert('RGB')).astype(int) if r.returncode==0 and P.poll() is None else None
    finally: P.terminate(); P.wait(); X.terminate(); X.wait()
if __name__=='__main__':
    pal=np.frombuffer(G['PLAYPAL'],np.uint8).reshape(256,3).astype(int)
    for pos,ang in (((14,300),90),((-150,820),45),((380,560),180),((14,-150),90),((330,900),90)):
        a=pal[build(pos,ang)]; b=real()
        if b is None: print(open(TMP+'/log.txt').read()[-600:]); sys.exit('DOOM did not start')
        diff=np.abs(a-b).max(2); S=np.concatenate([a,b,np.where((diff>6)[...,None],255,0)*np.ones(3,int)],1).astype(np.uint8); Image.fromarray(S).save(TMP+'/both-%d_%d.png'%pos); print(pos,ang,'dots that differ by more than 6 of 255: %d of 64000 (%.2f%%)'%((diff>6).sum(),100*(diff>6).mean()))
