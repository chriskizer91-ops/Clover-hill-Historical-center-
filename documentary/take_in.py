"""Takes the recordings out of the file that came back, checks them and puts them where the film looks for them.
  python3 take_in.py clover-hill-voices.html        (or a folder, or a few mp3 / wav files named ch-01.mp3 and so on)
Writes voice/ch-01.wav ... and voice/voice.json with their real lengths. Nothing in the file that came back is ever run."""
import sys, os, re, json, base64, subprocess, tempfile, html
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import timing
S=json.load(open(os.path.join(HERE,'script.json'))); IDS=[l['id'] for l in S['lines']]; HOLD={l['id']:l.get('hold',0) for l in S['lines']}; TEXT={l['id']:l['text'] for l in S['lines']}; SR=48000
idre=re.compile(r'ch[-_ ]?0*(\d{1,2})(?!\d)',re.I)
def line_of(t):
    m=idre.search(t or ''); k=f'ch-{int(m[1]):02d}' if m else None; return k if k in IDS else None
def from_html(path):
    src=open(path,encoding='utf-8',errors='replace').read(); found=[]; bad=[]
    for m in re.finditer(r'data:(?:audio|video|application)/[\w.+-]+(?:;[\w=.+-]+)*;base64,([A-Za-z0-9+/=\s%_-]+)',src):
        # the label: a data-line in the same tag, then the nearest line number just before the sound, then just after it
        prev=src[max(0,m.start()-700):m.start()]; prev=prev[prev.rfind(';base64,')+1:] if ';base64,' in prev else prev
        z=src.find('>',m.end()); rest=src[m.end():z] if 0<=z-m.end()<400 else ''
        cut=prev.rfind('<audio'); tag=(prev[cut:] if cut>=0 else '')+' '+rest
        k=line_of(' '.join(re.findall(r'data-line\s*=\s*["\']?([^"\'\s>]+)',tag)))
        if not k: hits=[h[0] for h in idre.finditer(prev) if line_of(h[0])]; k=line_of(hits[-1]) if hits else None
        if not k: k=line_of(rest) or line_of(src[m.end():m.end()+300])
        raw=re.sub(r'[^A-Za-z0-9+/]','',m[1].replace('%2B','+').replace('%2F','/').replace('-','+').replace('_','/')); found.append((k,base64.b64decode(raw+'='*(-len(raw)%4))))
    for m in re.finditer(r'<(?:audio|source)\b[^>]*\bsrc\s*=\s*["\'](?!data:)([^"\']+)',src,re.I): bad.append(html.unescape(m[1])[:90])
    return found,bad
def decode(b):
    with tempfile.NamedTemporaryFile(suffix='.bin') as f:
        f.write(b); f.flush()
        r=subprocess.run(['ffmpeg','-v','error','-protocol_whitelist','file','-i',f.name,'-map','0:a:0','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True)
    return np.frombuffer(r.stdout[:len(r.stdout)//4*4],np.float32).copy()
def main(paths):
    found=[]; bad=[]
    for p in paths:
        if os.path.isdir(p): found+=[(line_of(f),open(os.path.join(p,f),'rb').read()) for f in sorted(os.listdir(p)) if f.lower().endswith(('.mp3','.wav','.m4a','.ogg','.flac'))]
        elif p.lower().endswith(('.html','.htm','.txt','.json')): a,b=from_html(p); found+=a; bad+=b
        else: found.append((line_of(os.path.basename(p)),open(p,'rb').read()))
    out=os.path.join(HERE,'voice'); os.makedirs(out,exist_ok=True); f=os.path.join(out,'voice.json'); V=json.load(open(f)) if os.path.exists(f) else {}
    wrong=[]; seen={}
    if bad: wrong.append(f'{len(bad)} recordings are only links, the sound itself is not in the file: '+', '.join(bad[:3]))
    for k,b in found:
        if not k: wrong.append(f'a recording of {len(b)//1024} KB has no line number'); continue
        if k in seen:
            if seen[k]!=b: wrong.append(f'{k} is there twice with different sound; the first one was kept')
            continue
        seen[k]=b; x=decode(b)
        if len(x)<SR*.4: wrong.append(f'{k} cannot be played or is empty'); continue
        n=int(.02*SR); e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]); top=np.percentile(e,95)
        if top<.003: wrong.append(f'{k} is silent'); continue
        on=np.where(e>max(top*.03,.0008))[0]; i0=max(0,on[0]*n-int(.06*SR)); i1=min(len(x),(on[-1]+1)*n+int(.18*SR)); x=x[i0:i1]
        r=np.sqrt(np.mean([v*v for v in e if v>top*.2])); x=x*min(.1/r,.89/np.abs(x).max())     # every line equally loud, never clipped
        if HOLD[k]:   # a longer breath at the first pause of the line, where the script asks for one
            q=[np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]; quiet=[v<max(q)*.05 for v in q]; j=next((i for i in range(10,len(q)-8) if all(quiet[i:i+6])),None)
            if j: c=(j+3)*n; f2=int(.01*SR); x=np.concatenate([x[:c-f2],x[c-f2:c]*np.linspace(1,0,f2),np.zeros(int(HOLD[k]*SR)),x[c:c+f2]*np.linspace(0,1,f2),x[c+f2:]])
        m=int(.01*SR); x[:m]*=np.linspace(0,1,m); x[-m:]*=np.linspace(1,0,m)
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(SR),'-i','-',os.path.join(out,k+'.wav')],input=x.astype(np.float32).tobytes(),check=True)
        d=len(x)/SR; g=timing.guess(TEXT[k]); V[k]={'seconds':round(d,3),'text':TEXT[k]}
        if not .62<d/g<1.6: wrong.append(f'{k} lasts {d:.1f} s, about {g:.1f} s was expected: listen whether the words are right')
    json.dump(V,open(f,'w'),indent=1)
    V={k:v for k,v in V.items() if v['text']==TEXT.get(k)}   # a line whose words were changed since has to be recorded again
    json.dump(V,open(f,'w'),indent=1); left=[k for k in IDS if k not in V]; print(f'{len(V)} of {len(IDS)} lines are in'); 
    if left: print('missing:',', '.join(left))
    for w in wrong: print('CHECK:',w)
    print('film length now',timing.plan()['seconds'],'s'); return 1 if left or wrong else 0
if __name__=='__main__':
    if len(sys.argv)<2: print(__doc__); sys.exit(1)
    sys.exit(main(sys.argv[1:]))
