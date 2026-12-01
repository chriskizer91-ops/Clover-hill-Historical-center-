"""Loudness normalisation, saving, registry."""
import json, os, subprocess
import numpy as np
import pyloudnorm as pl
from scipy import signal
from scipy.io import wavfile
from lib import fade, mono

HERE = os.path.dirname(os.path.abspath(__file__))
WAV = os.path.join(HERE, 'wav')
OUTDIR = os.path.dirname(HERE)
REG = os.path.join(HERE, 'registry.json')

_meters = {}


def kweight(x, sr):
    if sr not in _meters:
        _meters[sr] = pl.Meter(sr)
    m = _meters[sr]
    y = x.copy()
    for f in m._filters.values():
        y = signal.lfilter(f.b, f.a, y, axis=0)
    return y


def loud_max(x, sr, win=0.2):
    """Max short-window K-weighted loudness (LUFS-like), for short effects."""
    y = kweight(x, sr)
    ms = (y ** 2) if y.ndim == 1 else (y ** 2).sum(1)
    w = max(1, int(win * sr))
    if len(ms) < w:
        ms = np.concatenate([ms, np.zeros(w - len(ms))])
    c = np.convolve(ms, np.ones(w) / w, 'valid')
    return -0.691 + 10 * np.log10(np.max(c) + 1e-12)


def loud_int(x, sr):
    xx = x if x.ndim == 2 else x[:, None]
    m = pl.Meter(sr)
    return m.integrated_loudness(xx if xx.shape[1] > 1 else xx[:, 0])


def normalise(x, sr, target, mode='max', ceiling_db=-1.5):
    cur = loud_max(x, sr) if mode == 'max' else loud_int(x, sr)
    g = 10 ** ((target - cur) / 20)
    y = x * g
    pk = np.max(np.abs(y))
    ceil = 10 ** (ceiling_db / 20)
    limited = False
    if pk > ceil:
        # gentle limiting: soft-knee tanh on the peaks only above 0.7*ceil
        k = 0.7 * ceil
        a = np.abs(y)
        over = a > k
        y = np.where(over, np.sign(y) * (k + (ceil - k) * np.tanh((a - k) / (ceil - k))), y)
        limited = True
    return y, cur, limited


def load_reg():
    if os.path.exists(REG):
        with open(REG) as f:
            return json.load(f)
    return {}


def save(sid, x, sr, target, meta, mode='max', loop=False, fin=0.002, fout=0.015):
    """sid: file id (no extension). meta: dict(zone, label, group, desc)."""
    x = np.asarray(x, float)
    if x.ndim == 2 and np.allclose(x[:, 0], x[:, 1]):
        x = x[:, 0]
    if not loop:
        x = fade(x, fin, fout, sr)
    y, cur, lim = normalise(x, sr, target, mode)
    if np.max(np.abs(y)) > 0.999:
        y = y / np.max(np.abs(y)) * 0.98
    os.makedirs(WAV, exist_ok=True)
    wavfile.write(os.path.join(WAV, sid + '.wav'), sr, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    reg = load_reg()
    reg[sid] = dict(meta, id=sid, sr=sr, loop=loop, ch=1 if y.ndim == 1 else 2,
                    dur=round(len(y) / sr, 3), target=target, limited=bool(lim),
                    peak_db=round(20 * np.log10(np.max(np.abs(y)) + 1e-9), 2))
    with open(REG, 'w') as f:
        json.dump(reg, f, indent=1)
    print(f'  saved {sid:34s} {len(y)/sr:6.2f}s sr={sr} ch={reg[sid]["ch"]} in={cur:6.1f} -> {target} lim={lim}')
    return y
