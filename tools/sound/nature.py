"""Offline Python port of the nature recipes in What the Water Brings (src/25_nature.js, PKNature).
tonal() and hiss() follow the JS building blocks; the R_* calls follow the JS recipes. Each call returns a
mono numpy snippet (starting at its own t=0) that the ambience composer places, pans and reverbs per era."""
import numpy as np
from scipy import signal
from lib import SR, rng as _rng0, n_, lp, hp, reson, sweep_fast
import lib


def rnd(a, b):
    return lib.rng.uniform(a, b)


def curve(pts, n, log=False):
    u = np.linspace(0, 1, n)
    xs = np.array([p[0] for p in pts]); vs = np.array([p[1] for p in pts], float)
    if log:
        return np.exp(np.interp(u, xs, np.log(np.maximum(vs, 1e-4))))
    return np.interp(u, xs, vs)


def _filt(x, fl, sr):
    kind, f = fl[0], fl[1]
    q = fl[2] if len(fl) > 2 and fl[2] is not None else 0.7
    if isinstance(f, list):  # swept
        fc = curve(f, len(x), True)
        kd = {'bandpass': 'band', 'lowpass': 'low', 'highpass': 'high'}[kind]
        return sweep_fast(x, fc, kd, sr=sr)
    w = 2 * np.pi * min(f, sr * 0.45) / sr
    al = np.sin(w) / (2 * q); c = np.cos(w)
    if kind == 'bandpass':
        b = [al, 0, -al]
    elif kind == 'lowpass':
        b = [(1 - c) / 2, 1 - c, (1 - c) / 2]
    else:
        b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
    a = [1 + al, -2 * c, 1 - al]
    return signal.lfilter(b, a, x)


def _amp_curve(o, n, dur, default):
    ac = curve(o.get('a', default), n)
    if o.get('jit'):
        rate, depth = o['jit']
        step = max(1, int(SR / rate))
        holds = 1 - depth * lib.rng.random(n // step + 1)
        # smooth the held steps a little (WebAudio curve interpolates between points)
        hv = np.repeat(holds, step)[:n]
        hv = signal.lfilter([0.02], [1, -0.98], hv) / 1.0
        hv = hv / max(1e-9, hv[step:].mean() if n > step else 1) * (1 - depth / 2)
        ac = ac * np.clip(hv, 0, 1)
    return ac * o.get('amp', 1.0)


def _osc(kind, f, sr):
    ph = np.cumsum(f) / sr
    if kind == 'pulse':
        return lib.pulse(f, 0.25, sr)
    if kind == 'sawtooth':
        return lib.saw(f, sr)
    if kind == 'square':
        return lib.pulse(f, 0.5, sr)
    if kind == 'triangle':
        return lib.tri(f, sr)
    return np.sin(2 * np.pi * ph)


STYLE = {}   # era restyling: {'type': 'triangle'|'square', 'quant': True (semitone steps)}


def tonal(dur, o, sr=SR):
    n = n_(dur, sr)
    t = np.arange(n) / sr
    fbase = curve(o['f'], n, True) if isinstance(o['f'], list) else np.full(n, float(o['f']))
    if STYLE.get('quant'):
        st = np.round(12 * np.log2(fbase / 440.0) * STYLE.get('steps', 1)) / STYLE.get('steps', 1)
        fbase = 440.0 * 2 ** (st / 12)
    if o.get('vib'):
        vr, vd = o['vib']
        fbase = fbase + fbase[0] * vd * np.sin(2 * np.pi * vr * t)
    y = np.zeros(n)
    for h in [[1, 1]] + o.get('harm', []):
        kind = h[2] if len(h) > 2 else o.get('type', 'sine')
        if kind == 'sine' and STYLE.get('type'):
            kind = STYLE['type']
        y += h[1] * _osc(kind, fbase * h[0], sr)
    y *= _amp_curve(o, n, dur, [[0, 0], [0.12, 1], [0.75, 1], [1, 0]])
    if o.get('am'):
        r, d = o['am']
        y *= (1 - d / 2) + d / 2 * np.sin(2 * np.pi * r * t)
    for fl in o.get('filt', []):
        y = _filt(y, fl, sr)
    return y


_NB = {}


def _noise(kind, n):
    if kind == 'pink':
        return lib.pink(n / SR) * 0.25
    if kind == 'brown':
        return lib.brown(n / SR) * 0.3
    return lib.rng.uniform(-0.5, 0.5, n)


def hiss(dur, o, sr=SR):
    n = n_(dur, sr)
    x = _noise(o.get('buf', 'white'), n)
    for fl in o.get('filt', []):
        x = _filt(x, fl, sr)
    x *= _amp_curve(o, n, dur, [[0, 0], [0.1, 1], [0.7, 0.8], [1, 0]])
    if o.get('am'):
        r, d = o['am']
        t = np.arange(n) / sr
        x *= (1 - d / 2) + d / 2 * np.sin(2 * np.pi * r * t)
    return x


class Seq:
    """Collects (time, snippet) pairs; returns a mono buffer."""
    def __init__(self):
        self.ev = []

    def tonal(self, t, dur, o):
        self.ev.append((t, tonal(dur, o))); return t + dur

    def hiss(self, t, dur, o):
        self.ev.append((t, hiss(dur, o))); return t + dur

    def render(self):
        end = max(t + len(x) / SR for t, x in self.ev) + 0.01
        y = np.zeros(n_(end))
        for t, x in self.ev:
            i = n_(t); y[i:i + len(x)] += x
        return y


# ------------------------------------------------------------------ the calls (ported recipes)
def cardinal(birdy=None):
    s = Seq(); n = 3 + int(lib.rng.random() * 4); hi = rnd(3600, 4100); lo = rnd(1900, 2200)
    for i in range(n):
        s.tonal(i * 0.31, 0.23, dict(f=[[0, hi * 0.82], [0.14, hi], [1, lo]], a=[[0, 0], [0.12, 1], [0.6, 0.85], [1, 0]], harm=[[2, 0.06]], amp=0.32))
    if (lib.rng.random() < 0.5) if birdy is None else birdy:
        t2 = n * 0.31 + 0.1
        for q in range(6):
            s.tonal(t2 + q * 0.11, 0.08, dict(f=[[0, 2100], [1, 3300]], a=[[0, 0], [0.2, 1], [1, 0]], harm=[[2, 0.05]], amp=0.25))
    return s.render()


def wren():
    s = Seq(); n = 3 + int(lib.rng.random() * 3); k = rnd(0.95, 1.08)
    for i in range(n):
        p = i * 0.34
        s.tonal(p, 0.075, dict(f=[[0, 2600 * k], [1, 4300 * k]], a=[[0, 0], [0.2, 1], [1, 0]], harm=[[2, 0.12]], amp=0.34))
        s.tonal(p + 0.09, 0.08, dict(f=[[0, 4400 * k], [1, 2800 * k]], a=[[0, 0], [0.15, 1], [1, 0]], harm=[[2, 0.12]], amp=0.34))
        s.tonal(p + 0.19, 0.1, dict(f=[[0, 3000 * k], [0.4, 3700 * k], [1, 2600 * k]], a=[[0, 0], [0.2, 1], [1, 0]], harm=[[2, 0.1]], amp=0.3))
    return s.render()


def chickadee():
    s = Seq(); k = rnd(0.96, 1.04)
    for i, f in enumerate([4100, 3150, 3800, 2850]):
        s.tonal(i * 0.3, 0.22, dict(f=[[0, f * k * 1.01], [1, f * k * 0.98]], a=[[0, 0], [0.15, 1], [0.8, 0.9], [1, 0]], amp=0.22))
    return s.render()


def dove():
    s = Seq(); k = rnd(0.95, 1.05)
    def coo(p, dur, f0, f1, a):
        s.hiss(p, dur, dict(buf='pink', filt=[['bandpass', f0 * 2, 3]], a=[[0, 0], [0.25, 1], [0.7, 0.7], [1, 0]], amp=a * 0.25))
        s.tonal(p, dur, dict(f=[[0, f0], [1, f1]], a=[[0, 0], [0.22, 1], [0.7, 0.85], [1, 0]], harm=[[2, 0.14]], vib=[5, 0.006], amp=a))
    coo(0, 0.34, 470 * k, 560 * k, 0.5); coo(0.4, 0.46, 600 * k, 540 * k, 0.62)
    for p in (1.15, 1.75, 2.35):
        coo(p, 0.4, 525 * k, 480 * k, 0.5)
    return s.render()


def swallows():
    s = Seq(); n = 9 + int(lib.rng.random() * 8)
    for i in range(n):
        f0 = rnd(2800, 6200); f1 = f0 * rnd(0.7, 1.4)
        s.tonal(rnd(0, 1.7), rnd(0.03, 0.07), dict(f=[[0, f0], [1, f1]], a=[[0, 0], [0.25, 1], [1, 0]], amp=rnd(0.08, 0.2)))
    return s.render()


def cricketfrog():
    s = Seq(); n = 12 + int(lib.rng.random() * 16); p = 0; gap = 0.55; f = rnd(3300, 3800)
    for i in range(n):
        s.tonal(p, 0.025, dict(f=[[0, f], [1, f * 0.86]], a=[[0, 0], [0.05, 1], [1, 0]], amp=0.3))
        s.hiss(p, 0.015, dict(filt=[['bandpass', 3000, 4]], a=[[0, 1], [1, 0]], amp=0.35))
        p += gap; gap = max(0.15, gap * 0.9)
    return s.render()


def treefrog():
    s = Seq(); n = 5 + int(lib.rng.random() * 6); gap = rnd(0.6, 0.8); f = rnd(840, 940)
    for i in range(n):
        s.tonal(i * gap, 0.14, dict(type='sawtooth', f=[[0, f], [0.3, f * 1.05], [1, f * 0.97]], a=[[0, 0], [0.1, 1], [0.6, 0.7], [1, 0]], filt=[['bandpass', 1800, 2.2]], amp=0.7))
    return s.render()


def leopard():
    s = Seq()
    s.hiss(0, 1.5, dict(buf='pink', filt=[['bandpass', 1100, 1.4]], am=[rnd(14, 20), 1], a=[[0, 0], [0.05, 1], [0.8, 0.8], [1, 0]], amp=1.4))
    for i in range(3 + int(lib.rng.random() * 3)):
        s.tonal(1.7 + i * 0.18, 0.08, dict(type='sawtooth', f=[[0, 360], [1, 330]], a=[[0, 0], [0.15, 1], [1, 0]], jit=[50, 0.4], filt=[['bandpass', 1000, 2]], amp=0.5))
    return s.render()


def plop():
    s = Seq()
    s.hiss(0, 0.09, dict(filt=[['lowpass', 1800, 0.7]], a=[[0, 0], [0.05, 1], [1, 0]], amp=0.6))
    s.tonal(0.01, 0.09, dict(f=[[0, 300], [1, 720]], a=[[0, 0], [0.05, 1], [1, 0]], amp=0.5))
    return s.render()


def fish_splash():
    s = Seq()
    s.hiss(0, 0.35, dict(filt=[['lowpass', [[0, 4000], [1, 800]], 0.7]], a=[[0, 0], [0.03, 1], [0.4, 0.4], [1, 0]], amp=1.0))
    s.tonal(0.02, 0.12, dict(f=[[0, 260], [1, 140]], a=[[0, 0], [0.1, 1], [1, 0]], amp=0.4))
    for i in range(7):
        s.tonal(rnd(0.1, 0.6), 0.03, dict(f=[[0, rnd(1300, 2600)], [1, rnd(2600, 3800)]], a=[[0, 0], [0.1, 1], [1, 0]], amp=rnd(0.08, 0.2)))
    return s.render()


# ------------------------------------------------------------------ the beds (offline, seamless-friendly)
def _wander(dur, every=(0.25, 0.6), lo=0.55, hi=1.05, tau=0.3):
    """setTargetAtTime-style random wandering control signal."""
    n = n_(dur)
    tgt = np.zeros(n); t = 0.0; v = rnd(lo, hi)
    while t < dur:
        e = t + rnd(*every)
        tgt[n_(t):n_(min(e, dur))] = v
        v = rnd(lo, hi); t = e
    a = np.exp(-1 / (tau * SR))
    return signal.lfilter([1 - a], [1, -a], tgt, zi=[tgt[0] * a])[0]


def creek(dur, flow=0.3):
    """Babble in three bands that wander, little bubbles (BEDS.creek). Returns (L, R) mono pair."""
    p = lib.pink(dur) * 0.25; w = lib.rng.uniform(-0.5, 0.5, n_(dur))
    L = np.zeros(n_(dur)); Rr = np.zeros(n_(dur))
    bands = [('bandpass', 450, 0.8, 0.9, p, 'L'), ('bandpass', 1300, 1.1, 0.6, p, 'R'),
             ('bandpass', 700, 0.9, 0.6, p, 'R'), ('highpass', 3500, 0.7, 0.12, w, 'L')]
    for kind, fc, q, base, src, side in bands:
        # wandering centre frequency: approximate by mixing 3 fixed filters weighted by a wander
        g = _wander(dur) * base * ((0.6 + flow) if fc > 3000 else 1)
        if kind == 'bandpass':
            parts = [_filt(src, [kind, fc * k, q], SR) for k in (0.87, 1.0, 1.15)]
            m = _wander(dur, lo=0, hi=1, tau=0.4)
            y = parts[0] * (1 - m) + parts[2] * m * 0.9 + parts[1] * 0.5
        else:
            y = _filt(src, [kind, fc, q], SR)
        (L if side == 'L' else Rr)[:] += y * g
    rate = 6 + 26 * flow
    t = 0.0
    while True:
        t += -np.log(1 - lib.rng.random()) / rate
        if t > dur: break
        f0 = rnd(350, 1400) * (0.9 + 0.4 * flow)
        x = tonal(rnd(0.015, 0.05), dict(f=[[0, f0], [1, f0 * rnd(1.4, 2.4)]], a=[[0, 0], [0.08, 1], [1, 0]], amp=rnd(0.03, 0.14)))
        tgt = L if lib.rng.random() < 0.5 else Rr
        i = n_(t); m = min(len(x), len(tgt) - i); tgt[i:i + m] += x[:m]
    return L * 0.55, Rr * 0.55


def wind(dur, strength=0.3):
    """Soft wash in gusts and the leaves answering each gust (BEDS.wind)."""
    p = lib.pink(dur) * 0.25; w = lib.rng.uniform(-0.5, 0.5, n_(dur))
    n = n_(dur)
    gust = _wander(dur, every=(0.8, 3), lo=0.3 * (0.4 + 0.6 * strength), hi=1.3 * (0.4 + 0.6 * strength), tau=0.9)
    body_g = (0.25 + 0.35 * strength) * gust
    leaves_g = 0.22 * np.power(np.maximum(gust, 0), 1.6) * (0.3 + 0.5 * strength)
    fc = 450 + 700 * gust * (0.5 + 0.5 * strength)
    body = sweep_fast(p, fc, 'band')
    leaves = _filt(w, ['highpass', 2600], SR)
    return body * body_g, leaves * leaves_g


def falls(dur):
    br = lib.brown(dur) * 0.3; w = lib.rng.uniform(-0.5, 0.5, n_(dur))
    return _filt(br, ['lowpass', 500], SR) * 1.2 + _filt(w, ['bandpass', 1800, 0.4], SR) * 0.35


def fire_events(dur):
    """Crackles and pops (BEDS.fire), as a list of (t, snippet)."""
    ev = []; t = 0.0
    while True:
        t += -np.log(1 - lib.rng.random()) / 9
        if t > dur: break
        if lib.rng.random() < 0.06:
            s = Seq(); s.tonal(0, 0.05, dict(f=rnd(700, 1400), a=[[0, 1], [1, 0]], amp=0.25))
            s.hiss(0, 0.03, dict(filt=[['highpass', 1200]], a=[[0, 1], [1, 0]], amp=0.8)); ev.append((t, s.render()))
        else:
            ev.append((t, hiss(rnd(0.004, 0.012), dict(filt=[['highpass', 1500]], a=[[0, 1], [1, 0]], amp=0.15 + 0.6 * lib.rng.random() ** 3))))
    return ev


def fire_bed(dur):
    br = lib.brown(dur) * 0.3; w = lib.rng.uniform(-0.5, 0.5, n_(dur))
    return _filt(br, ['lowpass', 250], SR) * 0.9 + _filt(w, ['bandpass', 2500, 0.7], SR) * 0.05


def cricket(dur, freq=None, per=None, sr=SR):
    """One field cricket (BEDS.crickets): three 15 ms pulses every ~0.5 s, with rests."""
    f = freq or rnd(4300, 4900); per = per or rnd(0.38, 0.62)
    n = n_(dur, sr); t = np.arange(n) / sr
    tone = np.sin(2 * np.pi * f * t) + 0.05 * np.sin(2 * np.pi * 2 * f * t)
    g = np.zeros(n); nx = rnd(0, 0.6)
    while nx < dur:
        if lib.rng.random() < 0.02:
            nx += rnd(2, 7); continue
        for q in range(3):
            p = nx + q * 0.028
            seg = np.interp(np.arange(n_(0.016, sr)) / sr, [0, 0.003, 0.012, 0.015], [0, 1, 1, 0])
            i = n_(p, sr); m = min(len(seg), n - i)
            if m > 0: g[i:i + m] = np.maximum(g[i:i + m], seg[:m])
        nx += per * rnd(0.97, 1.03)
    return tone * g


def make_ir(sec=2.4, sr=SR):
    """Port of makeIR: the valley's echo - a soft darkening tail with a few reflections off the bluff."""
    n = n_(sec, sr); out = np.zeros((n, 2)); t = np.arange(n) / sr
    for ch in range(2):
        x = lib.rng.uniform(-1, 1, n) * np.exp(-t / 0.5) * np.where(t < 0.015, t / 0.015, 1)
        a = 0.15 + 0.8 * np.minimum(1, t / 1.6)
        # time-varying one-pole y += (1-a)(x-y), done blockwise
        y = np.zeros(n); yy = 0.0
        for s0 in range(0, n, 64):
            k = 1 - a[s0]
            seg, zf = signal.lfilter([k], [1, -(1 - k)], x[s0:s0 + 64], zi=[yy * (1 - k)])
            y[s0:s0 + 64] = seg; yy = seg[-1]
        for r0, r1 in ((0.07, 0.35), (0.13, 0.22), (0.21, 0.14), (0.34, 0.08)):
            k0 = int((r0 + (0.006 if ch else 0)) * sr)
            q = np.arange(220); m = k0 + q < n
            y[k0 + q[m]] += r1 * lib.rng.uniform(-1, 1, m.sum()) * (1 - q[m] / 220)
        out[:, ch] = y
    return out / np.sqrt(np.sum(out ** 2) / 2)


def chain_params(dist):
    """The one chain every sound goes through: air low-pass, level, echo share."""
    d = max(1.0, dist); near = min(1.0, 8.0 / d)
    return dict(lp=max(1400.0, 17000 * np.exp(-d / 70)), gain=near, wet=0.3 * near ** 0.4)
