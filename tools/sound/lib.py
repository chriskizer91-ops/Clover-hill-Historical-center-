"""Small synthesis toolkit for the Clover Hill sound set (numpy/scipy only)."""
import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(7)


def seed(s):
    global rng
    rng = np.random.default_rng(s)
    return rng


def R():
    return rng


def n_(dur, sr=SR):
    return int(round(dur * sr))


def tt(dur, sr=SR):
    return np.arange(n_(dur, sr)) / sr


def silence(dur, sr=SR):
    return np.zeros(n_(dur, sr))


# ---------------------------------------------------------------- envelopes
def env_exp(dur, decay, sr=SR, attack=0.002):
    t = tt(dur, sr)
    e = np.exp(-t / decay)
    a = n_(attack, sr)
    if a > 0:
        e[:a] *= np.linspace(0, 1, a) ** 1.0
    r = min(n_(0.02, sr), len(e) // 4)
    if r > 0:
        e[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return e


def env_adsr(dur, a, d, s, r, sr=SR, curve=1.0):
    n = n_(dur, sr)
    na, nd, nr = n_(a, sr), n_(d, sr), n_(r, sr)
    ns = max(0, n - na - nd - nr)
    e = np.concatenate([
        np.linspace(0, 1, na, endpoint=False) ** curve,
        np.linspace(1, s, nd, endpoint=False),
        np.full(ns, s),
        np.linspace(s, 0, nr) ** curve,
    ])
    return fit(e, n)


def fit(x, n):
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros(n - len(x))])


def fade(x, fin=0.002, fout=0.01, sr=SR):
    x = x.copy()
    a, b = n_(fin, sr), n_(fout, sr)
    if x.ndim == 1:
        if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
        if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    else:
        if a: x[:a] *= (np.sin(np.linspace(0, np.pi / 2, a)) ** 2)[:, None]
        if b: x[-b:] *= (np.cos(np.linspace(0, np.pi / 2, b)) ** 2)[:, None]
    return x


def interp_curve(points, dur, sr=SR, log=False):
    """points: list of (time, value). Piecewise-linear (or log) curve."""
    t = tt(dur, sr)
    ts = np.array([p[0] for p in points]); vs = np.array([p[1] for p in points], float)
    if log:
        return np.exp(np.interp(t, ts, np.log(vs)))
    return np.interp(t, ts, vs)


# ---------------------------------------------------------------- oscillators
def phase_from_freq(f, sr=SR):
    return np.cumsum(f) / sr


def _blep(p, dt):
    out = np.zeros_like(p)
    m = p < dt
    x = p[m] / dt[m]
    out[m] = x + x - x * x - 1
    m = p > 1 - dt
    x = (p[m] - 1) / dt[m]
    out[m] = x * x + x + x + 1
    return out


def pulse(f, width=0.5, sr=SR, ph0=0.0):
    f = np.asarray(f, float)
    ph = (phase_from_freq(f, sr) + ph0) % 1.0
    dt = np.clip(f / sr, 1e-6, 0.5)
    w = np.broadcast_to(np.asarray(width, float), ph.shape)
    y = np.where(ph < w, 1.0, -1.0)
    y += _blep(ph, dt)
    y -= _blep((ph - w) % 1.0, dt)
    return y - (2 * w - 1)  # remove DC


def saw(f, sr=SR, ph0=0.0):
    f = np.asarray(f, float)
    ph = (phase_from_freq(f, sr) + ph0) % 1.0
    dt = np.clip(f / sr, 1e-6, 0.5)
    return 2 * ph - 1 - _blep(ph, dt)


def tri(f, sr=SR, steps=None):
    ph = phase_from_freq(np.asarray(f, float), sr) % 1.0
    y = 4 * np.abs(ph - 0.5) - 1
    if steps:  # N64/NES style stepped triangle
        y = np.round(y * steps / 2) / (steps / 2)
    return y


def sine(f, sr=SR, ph0=0.0):
    return np.sin(2 * np.pi * (phase_from_freq(np.asarray(f, float), sr) + ph0))


def const(v, dur, sr=SR):
    return np.full(n_(dur, sr), float(v))


def glide(f0, f1, dur, sr=SR, shape='exp'):
    t = tt(dur, sr) / max(dur, 1e-9)
    if shape == 'exp':
        return f0 * (f1 / f0) ** t
    return f0 + (f1 - f0) * t


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6,
        'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}


def nf(name):
    """'C5' -> Hz"""
    p, o = name[:-1], int(name[-1])
    return mtof(12 * (o + 1) + NOTE[p])


# ---------------------------------------------------------------- noise
def white(dur, sr=SR):
    return rng.standard_normal(n_(dur, sr))


def pink(dur, sr=SR):
    n = n_(dur, sr)
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / sr)
    f[0] = f[1]
    X /= np.sqrt(f)
    y = np.fft.irfft(X, n)
    return y / (np.std(y) + 1e-12)


def brown(dur, sr=SR):
    n = n_(dur, sr)
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / sr)
    f[0] = f[1]
    X /= np.maximum(f, 20)
    y = np.fft.irfft(X, n)
    return y / (np.std(y) + 1e-12)


def lfsr_noise(dur, clock=8000, sr=SR, short=False):
    """NES/chip style noise: random bits held at a clock rate."""
    n = n_(dur, sr)
    steps = int(n * clock / sr) + 2
    if short:  # periodic 'metallic' noise
        pat = rng.choice([-1.0, 1.0], 93)
        bits = np.tile(pat, steps // 93 + 1)[:steps]
    else:
        bits = rng.choice([-1.0, 1.0], steps)
    idx = (np.arange(n) * clock / sr).astype(int)
    return bits[idx]


def smooth_random(dur, rate, sr=SR, lo=0.0, hi=1.0, periodic=False):
    """Slowly wandering random curve (control signal)."""
    n = n_(dur, sr)
    k = max(2, int(dur * rate) + 2)
    pts = rng.uniform(lo, hi, k)
    from scipy.interpolate import CubicSpline
    if periodic:
        pts[-1] = pts[0]
    xs = np.linspace(0, n, k)
    cs = CubicSpline(xs, pts, bc_type='periodic' if periodic else 'not-a-knot')
    return np.clip(cs(np.arange(n)), min(lo, hi) - 0.2 * abs(hi - lo), max(lo, hi) + 0.2 * abs(hi - lo))


# ---------------------------------------------------------------- filters
def _sos(kind, fc, sr, order=2, q=None):
    nyq = sr / 2
    if kind in ('low', 'high'):
        return signal.butter(order, min(fc / nyq, 0.999), btype=kind, output='sos')
    lo, hi = fc
    return signal.butter(order, [max(lo / nyq, 1e-4), min(hi / nyq, 0.999)], btype='band', output='sos')


def lp(x, fc, order=2, sr=SR):
    return signal.sosfilt(_sos('low', fc, sr, order), x, axis=0)


def hp(x, fc, order=2, sr=SR):
    return signal.sosfilt(_sos('high', fc, sr, order), x, axis=0)


def bp(x, lo, hi, order=2, sr=SR):
    return signal.sosfilt(_sos('band', (lo, hi), sr, order), x, axis=0)


def peak(x, fc, q, gain_db, sr=SR):
    """RBJ peaking EQ."""
    A = 10 ** (gain_db / 40); w = 2 * np.pi * fc / sr; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return signal.lfilter(b, a, x, axis=0)


def reson(x, fc, q, sr=SR):
    """Resonant band-pass (RBJ constant peak gain)."""
    w = 2 * np.pi * fc / sr; al = np.sin(w) / (2 * q)
    b = [al, 0, -al]; a = [1 + al, -2 * np.cos(w), 1 - al]
    return signal.lfilter(b, a, x, axis=0)


def sweep_filter(x, fc, kind='low', q=0.707, sr=SR, block=128):
    """Time-varying 2-pole state-variable filter (Chamberlin, TPT form), blockwise coeffs."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    y = np.zeros_like(x)
    ic1 = ic2 = 0.0
    k = 1.0 / q
    for s in range(0, len(x), block):
        e = min(len(x), s + block)
        g = np.tan(np.pi * np.clip(fc[s], 10, sr * 0.45) / sr)
        a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2
        xs = x[s:e]
        out = np.empty(e - s)
        for i in range(e - s):
            v3 = xs[i] - ic2
            v1 = a1 * ic1 + a2 * v3
            v2 = ic2 + a2 * ic1 + a3 * v3
            ic1 = 2 * v1 - ic1; ic2 = 2 * v2 - ic2
            if kind == 'low':
                out[i] = v2
            elif kind == 'band':
                out[i] = v1
            else:
                out[i] = xs[i] - k * v1 - v2
        y[s:e] = out
    return y


def sweep_fast(x, fc, kind='low', sr=SR, block=256, order=2):
    """Faster time-varying filter: butter per block with carried state (fine for slow sweeps)."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    y = np.zeros_like(x)
    zi = None
    for s in range(0, len(x), block):
        e = min(len(x), s + block)
        f = fc[s]
        if kind == 'band':
            sos = _sos('band', (f / 1.5, f * 1.5), sr, order)
        else:
            sos = _sos(kind, f, sr, order)
        if zi is None:
            zi = np.zeros((sos.shape[0], 2))
        y[s:e], zi = signal.sosfilt(sos, x[s:e], zi=zi)
    return y


# ---------------------------------------------------------------- physical-ish models
def modal(freqs, decays, amps, dur, sr=SR, detune=0.0, phases=None):
    t = tt(dur, sr)
    y = np.zeros_like(t)
    for i, (f, d, a) in enumerate(zip(freqs, decays, amps)):
        if f >= sr / 2 * 0.95:
            continue
        ph = rng.uniform(0, 2 * np.pi) if phases is None else phases
        y += a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + ph)
        if detune:
            y += a * 0.5 * np.exp(-t / d) * np.sin(2 * np.pi * f * (1 + detune) * t + ph)
    r = min(n_(0.015, sr), len(y) // 4)
    if r > 0:
        y[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    a = min(n_(0.0006, sr), len(y) // 4)
    if a > 0:
        y[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    return y


def glock(f, dur=1.2, bright=1.0, sr=SR):
    ratios = [1, 2.76, 5.40, 8.93]
    dec = [0.9, 0.35, 0.12, 0.05]
    amp = [1, 0.45 * bright, 0.25 * bright, 0.1 * bright]
    y = modal([f * r for r in ratios], [d * min(1.0, 1200 / f) ** 0.3 for d in dec], amp, dur, sr)
    return y * env_adsr(dur, 0.001, 0, 1, 0.02, sr)


def marimba(f, dur=0.8, sr=SR):
    y = modal([f, f * 3.93, f * 9.2], [0.35, 0.08, 0.02], [1, 0.35, 0.08], dur, sr)
    click = bp(white(0.004, sr), 1500, 6000, sr=sr) * 0.3
    y[:len(click)] += click * np.linspace(1, 0, len(click))
    return y * env_adsr(dur, 0.001, 0, 1, 0.02, sr)


def bell(f, dur=2.0, sr=SR):
    ratios = [0.56, 0.92, 1.19, 1.71, 2.0, 2.74, 3.0, 3.76, 4.07]
    dec = [1.0, 0.8, 0.6, 0.45, 0.35, 0.25, 0.2, 0.15, 0.12]
    amp = [0.6, 0.6, 1.0, 0.6, 0.7, 0.4, 0.3, 0.25, 0.2]
    return modal([f * r for r in ratios], [d * dur / 2 for d in dec], amp, dur, sr)


def pluck(f, dur=0.8, damp=0.996, bright=0.6, sr=SR):
    """Karplus-Strong via lfilter."""
    N = max(2, int(round(sr / f - 0.5)))
    exc = rng.standard_normal(N)
    exc = lp(exc, 800 + bright * 9000, sr=sr) if bright < 1 else exc
    x = np.zeros(n_(dur, sr)); x[:N] = exc
    a = np.zeros(N + 2); a[0] = 1; a[N] = -damp / 2; a[N + 1] = -damp / 2
    y = signal.lfilter([1], a, x)
    return y / (np.max(np.abs(y)) + 1e-9) * env_adsr(dur, 0.0005, 0, 1, 0.03, sr)


def bubble(radius_mm, dur=None, sr=SR, rise=0.1, amp=1.0):
    """Van den Doel bubble: rising damped sinusoid."""
    r = radius_mm / 1000.0
    f0 = 3.0 / r
    d = 0.13 + 0.0072 * f0 ** 1.5
    if dur is None:
        dur = min(0.25, 6.0 / d)
    t = tt(dur, sr)
    f = f0 * (1 + rise * d * t)
    y = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-d * t)
    a = n_(0.0006, sr)
    y[:a] *= np.linspace(0, 1, a)
    return amp * y


def add_at(buf, x, t, sr=SR, wrap=False):
    """Mix x into buf at time t (sec). Supports stereo buf (n,2) with mono/stereo x."""
    i = int(round(t * sr))
    n = len(buf)
    if x.ndim == 1 and buf.ndim == 2:
        x = np.stack([x, x], 1)
    if wrap:
        i %= n
        L = len(x)
        first = min(L, n - i)
        buf[i:i + first] += x[:first]
        rest = x[first:]
        k = 0
        while len(rest) > 0:
            m = min(len(rest), n)
            buf[:m] += rest[:m]
            rest = rest[m:]
        return buf
    if i >= n:
        return buf
    if i < 0:
        x = x[-i:]; i = 0
    m = min(len(x), n - i)
    buf[i:i + m] += x[:m]
    return buf


def pan(x, p):
    """p in [-1,1], equal power. returns (n,2)."""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def stereo(x):
    return x if x.ndim == 2 else np.stack([x, x], 1)


def mono(x):
    return x if x.ndim == 1 else x.mean(1)


def mix(*xs):
    st = any(x.ndim == 2 for x in xs)
    n = max(len(x) for x in xs)
    out = np.zeros((n, 2)) if st else np.zeros(n)
    for x in xs:
        if st and x.ndim == 1:
            x = stereo(x)
        out[:len(x)] += x
    return out


def concat(*xs):
    st = any(x.ndim == 2 for x in xs)
    return np.concatenate([stereo(x) if st else x for x in xs])


def norm(x, peak=1.0):
    m = np.max(np.abs(x))
    return x * (peak / m) if m > 0 else x


def softclip(x, drive=1.0):
    return np.tanh(x * drive) / np.tanh(drive)


def bitcrush(x, bits):
    q = 2 ** (bits - 1)
    return np.round(x * q) / q


def samplehold(x, factor):
    idx = (np.arange(len(x)) // factor) * factor
    return x[idx]


# ---------------------------------------------------------------- reverbs
def _comb(x, N, g, d):
    b = [1, -d]
    a = np.zeros(N + 1); a[0] = 1; a[1] = -d; a[N] += -g * (1 - d)
    return signal.lfilter(b, a, x)


def _allpass(x, N, g):
    b = np.zeros(N + 1); b[0] = -g; b[N] = 1
    a = np.zeros(N + 1); a[0] = 1; a[N] = -g
    return signal.lfilter(b, a, x)


def schroeder(x, sr, size=1.0, fb=0.84, damp=0.25, wet=0.3, spread=23, predelay=0.012,
              combs=(1116, 1188, 1277, 1356), aps=(556, 441), out_hp=150, out_lp=None):
    """Freeverb-ish stereo reverb. x mono -> (n,2)."""
    x = mono(x)
    tail = int(sr * 2.5 * size)
    xx = np.concatenate([x, np.zeros(tail)])
    pd = int(predelay * sr)
    src = np.concatenate([np.zeros(pd), xx])[:len(xx)]
    outs = []
    for ch in range(2):
        acc = np.zeros(len(xx))
        for c in combs:
            N = int((c + spread * ch) * size * sr / 44100)
            acc += _comb(src, N, fb, damp)
        for ap in aps:
            N = int((ap + spread * ch) * sr / 44100)
            acc = _allpass(acc, N, 0.5)
        outs.append(acc / len(combs))
    w = np.stack(outs, 1)
    if out_hp:
        w = hp(w, out_hp, sr=sr)
    if out_lp:
        w = lp(w, out_lp, sr=sr)
    dry = np.stack([xx, xx], 1)
    y = dry * (1 - wet * 0.5) + w * wet * 3.0
    # trim trailing silence
    return trim_tail(y, sr)


def trim_tail(y, sr, thresh_db=-60, keep=0.03):
    a = np.abs(mono(y)) if y.ndim == 2 else np.abs(y)
    th = np.max(a) * 10 ** (thresh_db / 20)
    idx = np.where(a > th)[0]
    if len(idx) == 0:
        return y
    end = min(len(y), idx[-1] + int(keep * sr))
    return y[:end]


def ir_room(sr=SR, rt60=1.0, predelay=0.01, lp_start=9000, lp_end=2500, er=True, width=1.0, dur=None):
    """Synthetic stereo impulse response: decaying decorrelated noise with darkening."""
    if dur is None:
        dur = rt60 * 1.1
    n = n_(dur, sr)
    t = np.arange(n) / sr
    decay = np.exp(-6.9 * t / rt60)
    irs = []
    for ch in range(2):
        nz = rng.standard_normal(n)
        # progressive darkening: crossfade bright -> dark versions
        b = lp(nz, lp_start, sr=sr); d = lp(nz, lp_end, sr=sr)
        m = np.clip(t / rt60, 0, 1)
        ir = (b * (1 - m) + d * m) * decay
        a = n_(0.004, sr); ir[:a] *= np.linspace(0, 1, a)
        if er:
            for k in range(8):
                ti = rng.uniform(0.003, 0.04)
                ii = int(ti * sr)
                if ii < n:
                    ir[ii] += rng.uniform(-1, 1) * 3.0 * np.exp(-ti * 30)
        irs.append(ir)
    ir = np.stack(irs, 1)
    mid = ir.mean(1, keepdims=True); side = (ir[:, :1] - ir[:, 1:]) / 2
    ir = np.concatenate([mid + side * width, mid - side * width], 1)
    pd = np.zeros((n_(predelay, sr), 2))
    ir = np.concatenate([pd, ir])
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


def convolve(x, ir, wet=0.25, sr=SR):
    x = stereo(x)
    out = np.zeros((len(x) + len(ir) - 1, 2))
    for ch in range(2):
        out[:, ch] = signal.fftconvolve(x[:, ch], ir[:, ch])
    dry = np.concatenate([x, np.zeros((len(ir) - 1, 2))])
    return trim_tail(dry + out * wet, sr)


# ---------------------------------------------------------------- PS1 SPU ADPCM crunch
_VAG_F = [(0.0, 0.0), (60 / 64, 0.0), (115 / 64, -52 / 64), (98 / 64, -55 / 64), (122 / 64, -60 / 64)]


def ps1_adpcm(x):
    """Encode/decode through a simplified PS1 VAG ADPCM (4-bit, 28-sample blocks).
    Gives the real 'crunchy sampled' PS1 character. x mono float in [-1,1]."""
    s = np.clip(x, -1, 1) * 32767.0
    out = np.zeros_like(s)
    h1 = h2 = 0.0
    for b0 in range(0, len(s), 28):
        blk = s[b0:b0 + 28]
        best = None
        for fi, (k1, k2) in enumerate(_VAG_F):
            # estimate residual with original-signal history
            prev1 = s[b0 - 1] if b0 >= 1 else 0.0
            prev2 = s[b0 - 2] if b0 >= 2 else 0.0
            ext = np.concatenate([[prev2, prev1], blk])
            res = ext[2:] - k1 * ext[1:-1] - k2 * ext[:-2]
            m = np.max(np.abs(res)) if len(res) else 0
            if best is None or m < best[0]:
                best = (m, fi)
        m, fi = best
        k1, k2 = _VAG_F[fi]
        shift = 12
        while shift > 0 and m > (7 << (12 - shift)):
            shift -= 1
        scale = float(1 << (12 - shift))
        for i, v in enumerate(blk):
            pred = k1 * h1 + k2 * h2
            q = int(np.clip(np.round((v - pred) / scale), -8, 7))
            r = np.clip(q * scale + pred, -32768, 32767)
            out[b0 + i] = r
            h2, h1 = h1, r
    return out / 32767.0


def ps1_sample(x, sr_in=SR, crunch=True):
    """Downsample to 22050 and pass through ADPCM: 'a PS1 sample'."""
    y = signal.resample_poly(x, 1, 2) if sr_in == 44100 else x
    if crunch:
        pk = np.max(np.abs(y)) + 1e-9
        y = ps1_adpcm(y / pk * 0.9) * pk / 0.9
    return y


PS1_SR = 22050


def ps1_reverb(x, wet=0.35, size=1.0, sr=PS1_SR):
    """PS1 SPU-flavoured reverb: sparse metallic combs, dark, grainy, a bit long."""
    return schroeder(x, sr, size=size, fb=0.80 + 0.04 * (size - 1), damp=0.45, wet=wet, spread=37, predelay=0.02,
                     combs=(1557, 1617, 1491, 1422, 1277, 1356), aps=(225, 341, 556), out_hp=320, out_lp=6000)


# ---------------------------------------------------------------- loops
def loop_xfade(x, loop_len_samples, xf_samples):
    """x has length >= loop_len + xf. Returns seamless loop of loop_len samples
    (equal-power crossfade of the overhang into the start)."""
    L, C = loop_len_samples, xf_samples
    y = x[:L].copy()
    over = x[L:L + C]
    w = np.linspace(0, np.pi / 2, C)
    fi, fo = np.sin(w) ** 1, np.cos(w) ** 1
    if y.ndim == 2:
        fi, fo = fi[:, None], fo[:, None]
    y[:C] = y[:C] * fi + over * fo
    return y
