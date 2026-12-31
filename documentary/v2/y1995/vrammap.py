"""Writes vram.png: the whole video memory while the game runs (left: the picture shown and the picture being painted)."""
from shots import *
s=Scene(); s.buf=0; SHOTS['painter'](s,.93,.93*8,8.); s.buf=1; SHOTS['painter'](s,.93+1/240,.93*8+1/30,8.); art.picture(s.mem,H+'/vram.png'); print(art.usage(s.mem))
