"""When every line and every shot begins. Uses the real recordings if they are there (voice/voice.json), else a guess.
python3 timing.py            prints the plan"""
import json, os, re
HERE=os.path.dirname(os.path.abspath(__file__))
FPS=30
WPS=3.0                        # words a second between the pauses, for a calm narrator
def guess(text):
    """seconds a calm narrator needs: words, a breath at each full stop, less at a comma, more at three dots"""
    words=len(re.findall(r"[A-Za-z’']+(?:-[A-Za-z]+)*",text))+len(re.findall(r"[a-z]-[a-z]",text))*.6
    body=text.strip().rstrip('.')
    dots=body.count('...'); body=body.replace('...','')
    return words/WPS+.4*len(re.findall(r"[.?!]",body))+.18*len(re.findall(r"[,:;]",body))+.45*dots+.3
def plan():
    s=json.load(open(os.path.join(HERE,'script.json'))); v={}
    f=os.path.join(HERE,'voice','voice.json')
    if os.path.exists(f): v=json.load(open(f))
    t=0; shots=[]; lines=[]
    for i,l in enumerate(s['lines']):
        a=t; say=t+l['before']; d=v.get(l['id'],{}).get('seconds') or guess(l['text'])+l.get('hold',0); b=say+d
        if i==len(s['lines'])-1: b+=s['end_hold']
        lines.append({**l,'at':round(say,3),'seconds':round(d,3),'real':l['id'] in v})
        n0=round(a*FPS); n1=round(b*FPS); u=0
        for k,(sid,share) in enumerate(l['shots']):
            m0=n0+round((n1-n0)*u); u+=share; m1=n1 if k==len(l['shots'])-1 else n0+round((n1-n0)*u)
            shots.append({'id':sid,'line':l['id'],'from':m0,'to':m1})
        t=n1/FPS
    return {'title':s['title'],'fps':FPS,'frames':round(t*FPS),'seconds':round(t,2),'lines':lines,'shots':shots}
if __name__=='__main__':
    p=plan(); w=0
    for l in p['lines']:
        n=len(l['text'].split()); w+=n
        print(f"{l['id']} {int(l['at']//60)}:{l['at']%60:04.1f} {l['seconds']:5.1f}s {'voice' if l['real'] else 'guess'} {n:3d} words  "+', '.join(f"{s['id']} {(s['to']-s['from'])/30:.1f}" for s in p['shots'] if s['line']==l['id']))
    print(w,'words, film',f"{int(p['seconds']//60)}:{p['seconds']%60:04.1f}")
