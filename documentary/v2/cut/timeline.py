#!/usr/bin/env python3
"""When every line is spoken and how long every shot is. Reads script.json and voice/voice.json (seconds of every line), writes plan.json (what the engines read) and out/film/timeline.json (what the cutting room reads).
python3 cut/timeline.py"""
import json,os
V2=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); FPS=30
AGE=dict(who93='1993',strips='1993',cutouts='1993',eight='1993',dim='1993',who95='1995',puppet='1995',painter='1995',swim='1995',torch='1995',who02='2002',drawn='2002',ink='2002',sea='2002',trail='2002')
def main():
    s=json.load(open(V2+'/script.json')); v=json.load(open(V2+'/voice/voice.json')); t=0; shots=[]; lines=[]
    for l in s['lines']:
        a=l.get('before',.55); b=l.get('after',.55); d=v[l['id']]['seconds']; n0=t; n1=t+round((a+d+b)*FPS); sh=l.get('shares') or [1/len(l['shots'])]*len(l['shots']); u=0
        lines.append(dict(id=l['id'],text=l['text'],at=round(n0/FPS+a,3),seconds=round(d,3),shots=l['shots']))
        for i,(q,w) in enumerate(zip(l['shots'],sh)):
            m0=n0+round((n1-n0)*u); u+=w; m1=n1 if i==len(l['shots'])-1 else n0+round((n1-n0)*u); shots.append(dict(id=q,age=AGE.get(q,'now'),secs=round((m1-m0)/FPS,4),at=m0,n=m1-m0,line=l['id']))
        t=n1
    marks=s.get('marks',{}); P=dict(fps=FPS,shots=[dict(id=q['id'],age=q['age'],secs=q['secs'],**({'marks':marks[q['id']]} if q['id'] in marks else {})) for q in shots])
    f=V2+'/plan.json'; new='{"fps":%d,"shots":[\n%s\n]}\n'%(FPS,',\n'.join(json.dumps(q) for q in P['shots']))
    if open(f).read()!=new: open(f,'w').write(new)
    os.makedirs(V2+'/out/film',exist_ok=True); json.dump(dict(fps=FPS,frames=t,seconds=t/FPS,shots=shots,lines=lines),open(V2+'/out/film/timeline.json','w'),indent=1)
    for l in lines: print(l['id'],f"{int(l['at']//60)}:{l['at']%60:04.1f}",f"{l['seconds']:5.1f}s",', '.join(f"{q['id']} {q['secs']:.1f}" for q in shots if q['line']==l['id']))
    print(f"film {int(t/FPS//60)}:{t/FPS%60:04.1f}, {t} pictures, today's part {sum(q['n'] for q in shots if q['age']=='now')}")
if __name__=='__main__': main()
