#!/usr/bin/env python3
"""Adds sound to Clover Hill. Starts from index.v10.html (the published game, untouched) and writes index.html.
Every change is a find-and-replace that must match exactly once, so nothing else in the game can shift."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
src = open(os.path.join(ROOT, 'index.v10.html'), encoding='utf-8').read()
mod = open(os.path.join(HERE, 'sfx_module.js'), encoding='utf-8').read()

CSS = r"""#musBtn{position:absolute;right:calc(max(12px,env(safe-area-inset-right)) + 52px);top:max(12px,env(safe-area-inset-top));width:44px;height:44px;padding:0;color:var(--ink);pointer-events:auto;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;-webkit-tap-highlight-color:transparent}
#musBtn svg{width:18px;height:18px;display:block;margin-top:-2px}
#musBtn .sl{display:none}#musBtn.off .sl{display:inline}#musBtn.off .nt{opacity:.45}
#musDots{display:flex;gap:1.5px}#musDots i{width:3px;height:3px;border-radius:50%;background:var(--ink);opacity:.2}#musDots i.on{opacity:1}
#musN{position:absolute;inset:0;display:none;align-items:center;justify-content:center;border-radius:999px;background:var(--sun);font:800 21px 'Baloo 2',sans-serif;color:var(--ink)}
#musBtn.flash #musN{display:flex}#musBtn.off #musN{font-size:15px}
"""
BTN = ('<button id="musBtn" class="pill" aria-label="Music volume 1 of 6. Tap to change">'
       '<svg viewBox="0 0 24 24" aria-hidden="true"><g class="nt" fill="currentColor"><ellipse cx="6.6" cy="18.2" rx="3.3" ry="2.5"/><ellipse cx="16.8" cy="16.2" rx="3.3" ry="2.5"/>'
       '<path d="M8.6 18V5.6L19.6 3v13h-2V6.2l-7 1.7V18z"/></g>'
       '<line class="sl" x1="3" y1="3" x2="21" y2="21" stroke="var(--paper)" stroke-width="5" stroke-linecap="round"/>'
       '<line class="sl" x1="3" y1="3" x2="21" y2="21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>'
       '<span id="musDots"><i></i><i></i><i></i><i></i><i></i><i></i></span><b id="musN" aria-hidden="true"></b></button>')

R = [
 # look: the music button, styled like the ? pill, just left of it
 ("#helpBtn{position:absolute;", CSS + "#helpBtn{position:absolute;"),
 (".btn:focus-visible,#helpBtn:focus-visible{", ".btn:focus-visible,#helpBtn:focus-visible,#musBtn:focus-visible{"),
 ('<button id="helpBtn" class="pill" aria-label="Show the last tip again">?</button>',
  '<button id="helpBtn" class="pill" aria-label="Show the last tip again">?</button>\n  ' + BTN),
 # the sound module, then start it
 ("/* ---------------- boot ---------------- */", mod + "SFX.init();\n\n/* ---------------- boot ---------------- */"),
 ("window.__clover={P,", "window.__clover={audio:SFX.api,P,"),
 ("    loop();\n  });\n}", "    loop();SFX.pre();\n  });\n}"),
 ("else te.style.display='none';\n}\nfunction render(){", "else te.style.display='none';\n  SFX.tick(dt);\n}\nfunction render(){"),
 # game events
 ("{P.vy=9.3;P.ground=false;P.coy=0;jumpBuf=0}", "{P.vy=9.3;P.ground=false;P.coy=0;jumpBuf=0;SFX.ev('jump')}"),
 ("if(s&&s.bounce){P.vy=15.5;P.ground=false;", "if(s&&s.bounce){P.vy=15.5;P.ground=false;SFX.ev('bounce');"),
 ("else{if(!wasG){if(zone===2)fx3('land'", "else{if(!wasG){SFX.ev('land',{vy:P.vy});if(zone===2)fx3('land'"),
 ("if(P.y<V2.WL-.15){fx(['splash_1','splash_2'],P.x,V2.WL+.4,P.z,1.6,.5);", "if(P.y<V2.WL-.15){fx(['splash_1','splash_2'],P.x,V2.WL+.4,P.z,1.6,.5);SFX.ev('splash');"),
 ("if(P.y<WL3-.52){fx3('splash',P.x,WL3,P.z);", "if(P.y<WL3-.52){fx3('splash',P.x,WL3,P.z);SFX.ev('splash');"),
 ("if(P.y<WL3&&!F.inWater&&P.vy<-4){ripple3(P.x,P.z,1.1);", "if(P.y<WL3&&!F.inWater&&P.vy<-4){ripple3(P.x,P.z,1.1);SFX.ev('splash',{gain:.6});"),
 ("if(wl>-90&&P.y<wl-.62){fx(['splash_1','splash_2'],P.x,wl+.4,P.z,1.6,.5);", "if(wl>-90&&P.y<wl-.62){fx(['splash_1','splash_2'],P.x,wl+.4,P.z,1.6,.5);SFX.ev('splash');"),
 ("bugStomp(e);P.vy=8.5}", "bugStomp(e);SFX.ev('stomp');P.vy=8.5}"),
 ("P.vy=6;P.ground=false;P.inv=1.3;P.knock=.35}", "P.vy=6;P.ground=false;P.inv=1.3;P.knock=.35;SFX.ev('hit')}"),
 ("function collectCoin(c){c.got=true;", "function collectCoin(c){c.got=true;SFX.ev('coin');"),
 ("function winGame(){if(ended)return;ended=true;", "function winGame(){if(ended)return;ended=true;SFX.ev('star');"),
 ("setTimeout(()=>{const secs=Math.round(", "setTimeout(()=>{SFX.ev('clear');const secs=Math.round("),
 ("function showBubble(q){curTip=q;", "function showBubble(q){curTip=q;SFX.ev('tip');"),
]
out = src
for a, b in R:
    n = out.count(a)
    if n != 1:
        sys.exit(f'expected exactly one match, found {n}: {a[:70]!r}')
    out = out.replace(a, b)
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(out)
print('index.html written:', len(out), 'bytes (was', len(src), ')')
