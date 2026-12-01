"""Ambience loops (one per zone) and spot sounds. Every loop is built to be seamless:
beds are rendered long and crossfaded into their own start; events are placed on a circle (wrapping);
reverbs and resampling are done circularly (tile x3, keep the middle)."""
import sys
from lib import *
from out import save
from scipy import signal as sg
import nature as NAT


# ------------------------------------------------------------------ loop helpers
def circ(fn, x, ratio=1.0):
    """Apply fn to a 3x tiled copy and keep the middle, so the result is exactly periodic."""
    L = len(x)
    big = np.concatenate([x, x, x])
    y = fn(big)
    Lo = int(round(L * ratio))
    return y[Lo:2 * Lo]


def fold(y, L):
    """Fold anything past L back to the start (circular tail)."""
    out = y[:L].copy()
    rest = y[L:]
    while len(rest):
        m = min(len(rest), L)
        out[:m] += rest[:m]
        rest = rest[m:]
    return out


def bed(fn, L_sec, xf=1.5):
    """Render a bed of L+xf seconds via fn(dur) and crossfade it into a seamless L-second loop."""
    x = fn(L_sec + xf)
    return loop_xfade(x, n_(L_sec), n_(xf))


def circ_conv(x, ir, wet):
    """Seamless convolution reverb of a periodic stereo signal."""
    x = stereo(x); L = len(x)
    out = np.zeros((L + len(ir) - 1, 2))
    for ch in range(2):
        out[:, ch] = sg.fftconvolve(x[:, ch], ir[:, ch])
    return x + fold(out, L) * wet


def circ_lp(x, fc, sr=SR, order=2):
    return circ(lambda b: lp(b, fc, order=order, sr=sr), x)


def place(buf, x, t, p=0.0):
    add_at(buf, pan(mono(x), p) if buf.ndim == 2 else mono(x), t, wrap=True)


def ps1_loop(x, wet=0.25, send=None):
    """Seamless PS1 path for a 44.1k stereo loop: circular downsample to 22050, ADPCM, circular SPU reverb."""
    chans = []
    for ch in range(2):
        d = circ(lambda b: sg.resample_poly(b, 1, 2), x[:, ch], 0.5)
        pk = np.max(np.abs(d)) + 1e-9
        chans.append(ps1_adpcm(d / pk * 0.9) * pk / 0.9)
    y = np.stack(chans, 1)
    src = y if send is None else np.stack([circ(lambda b: sg.resample_poly(b, 1, 2), send[:, c], 0.5) for c in range(2)], 1)
    L = len(y)
    rv = ps1_reverb(mono(src), wet=1.0, size=1.15)  # returns dry*(0.5)+wet*3 ; isolate wet
    dry_part = np.concatenate([mono(src), np.zeros(len(rv) - L)]) * 0.5
    wet_only = rv - np.stack([dry_part, dry_part], 1)
    return y + fold(wet_only, L) * wet / 3.0


# ------------------------------------------------------------------ Zone 1: meadow, N64-style
def amb_z1():
    seed(71)
    Ls = 24.0; L = n_(Ls)
    y = np.zeros((L, 2))
    # wind: soft filtered noise, two slow periodic swells
    w = pink(Ls)  # FFT noise is periodic by construction
    sw = 0.55 + 0.45 * (0.5 - 0.5 * np.cos(2 * np.pi * 2 * np.arange(L) / L))
    wind = circ(lambda b: bp(b, 250, 1400), w) * sw * 0.08
    y += np.stack([wind, np.roll(wind, n_(0.4))], 1)
    # chip birds: the What the Water Brings bird recipes, played on triangle/pulse waves in semitone steps
    NAT.STYLE.update(type='triangle', quant=True)
    calls = [(0.6, NAT.cardinal, -0.5), (4.3, NAT.chickadee, 0.6), (8.0, NAT.wren, 0.2),
             (12.2, NAT.cardinal, 0.5), (15.5, NAT.chickadee, -0.4), (19.6, NAT.wren, -0.1), (21.8, NAT.swallows, 0.3)]
    for t0, fn, p in calls:
        c = fn()
        c = lp(c, 7000) * 0.55
        place(y, c, t0, p)
    NAT.STYLE.clear()
    # windmill creak, chip style (pulse wave with wobbling pitch), three times a loop
    for t0 in (2.5, 10.5, 18.5):
        d = 0.7
        f = 82 * (1 + 0.12 * np.sin(2 * np.pi * 3.3 * tt(d))) * glide(1.0, 0.85, d)
        cr = bp(pulse(f, 0.125), 300, 2400) * env_adsr(d, 0.08, 0.1, 0.8, 0.25) * 0.12
        place(y, cr, t0, 0.35)
    return y


# ------------------------------------------------------------------ Zone 2: creek valley, PS1-style
def amb_z2():
    seed(72)
    Ls = 30.0; L = n_(Ls)
    y = np.zeros((L, 2))
    cb = bed(lambda d: np.stack(NAT.creek(d, flow=0.3), 1), Ls)
    y += cb * 0.9
    # distant waterfall
    fa = bed(lambda d: NAT.falls(d), Ls)
    fa = circ_lp(fa, 900) * 0.25
    y += np.stack([fa * 0.8, fa], 1)
    send = np.zeros((L, 2))
    # crickets: a field of them (BEDS.crickets)
    for i in range(6):
        dist = rnd_ = R().uniform(5, 12) if i < 2 else R().uniform(12, 45)
        cp = NAT.chain_params(dist)
        c = NAT.cricket(Ls) * 0.5 * cp['gain'] * 0.35
        c = circ_lp(c, cp['lp'])
        p = R().uniform(-0.9, 0.9)
        y += pan(c, p); send += pan(c, p) * cp['wet']
    # frogs along the bank now and then
    for t0, fn, dist, p in [(3.0, NAT.cricketfrog, 14, -0.6), (14.0, NAT.treefrog, 25, 0.5), (22.5, NAT.cricketfrog, 18, 0.2)]:
        cp = NAT.chain_params(dist)
        c = lp(fn(), cp['lp']) * cp['gain'] * 0.8
        place(y, c, t0, p); place(send, c * cp['wet'], t0, p)
    return ps1_loop(y, wet=0.6, send=send)


# ------------------------------------------------------------------ Zone 3: seaside, cel-shaded cartoon
def gull(k=1.0):
    s = NAT.Seq()
    n = 2 + int(R().random() * 3)
    for i in range(n):
        d = R().uniform(0.28, 0.4)
        s.tonal(i * R().uniform(0.36, 0.48), d, dict(type='sawtooth', f=[[0, 1050 * k], [0.18, 1500 * k], [1, 900 * k]],
                a=[[0, 0], [0.1, 1], [0.6, 0.7], [1, 0]], jit=[38, 0.35], filt=[['bandpass', 2200 * k, 1.2]], amp=0.5))
        s.tonal(i * 0.42 + 0.01, d, dict(f=[[0, 2100 * k], [0.18, 3000 * k], [1, 1800 * k]], a=[[0, 0], [0.1, 1], [1, 0]], amp=0.08))
    return s.render()


def amb_z3():
    seed(73)
    Ls = 30.0; L = n_(Ls)
    y = np.zeros((L, 2))
    # waves: four rolls of 7.5 s, each a swell, a soft crash and a long sparkling wash
    for k in range(4):
        t0 = k * 7.5 + R().uniform(-0.2, 0.2)
        d = 7.4
        fc = interp_curve([(0, 300), (2.2, 1800), (2.8, 6000), (4.0, 2500), (d, 600)], d, log=True)
        wv = sweep_fast(pink(d), fc, 'low')
        wv *= interp_curve([(0, 0.0), (2.2, 0.5), (2.8, 1.0), (3.5, 0.6), (6.0, 0.25), (d, 0.0)], d) * 0.5
        p = R().uniform(-0.3, 0.3)
        place(y, wv, t0, p)
        wv2 = np.roll(wv, n_(0.03))
        place(y, wv2 * 0.5, t0, -p)
        # foam glints: tiny high sine twinkles on the wash (the cartoon foam)
        for _ in range(10):
            f = R().uniform(3500, 7500); gd = R().uniform(0.06, 0.15)
            g = sine(const(f, gd)) * env_exp(gd, gd / 3, attack=0.004) * R().uniform(0.01, 0.03)
            place(y, g, t0 + R().uniform(2.9, 5.5), R().uniform(-0.8, 0.8))
    # wind trails: soft airy whistles that glide
    for t0 in (1.5, 11.0, 20.5):
        d = 4.5
        fc = interp_curve([(0, 900), (2.0, 1500), (d, 1100)], d, log=True)
        wh = sweep_fast(white(d), fc, 'band') * env_adsr(d, 1.2, 0.5, 0.7, 2.0) * 0.1
        wh = mix(wh, sine(fc) * env_adsr(d, 1.5, 0.5, 0.6, 2.0) * 0.012)
        place(y, wh, t0, R().uniform(-0.6, 0.6))
    # gulls
    for t0, k, p in ((4.0, 1.0, -0.6), (13.5, 1.1, 0.5), (24.0, 0.95, 0.1)):
        place(y, gull(k) * 0.9, t0, p)
    ir = ir_room(rt60=0.9, predelay=0.01, lp_start=12000, lp_end=5000)
    return circ_conv(y, ir, 0.12)


# ------------------------------------------------------------------ Zone 4: real hilltop, modern hi-fi
def amb_z4():
    seed(74)
    Ls = 40.0; L = n_(Ls)
    y = np.zeros((L, 2)); send = np.zeros((L, 2))
    # wind in grass and trees (BEDS.wind), independent left/right for width
    for ch, p in ((0, -0.7), (1, 0.7)):
        b = bed(lambda d: np.stack(NAT.wind(d, strength=0.35), 1), Ls)
        y[:, ch] += (b[:, 0] * 1.0 + lp(b[:, 1], 6000) * 0.3) * 0.9
    # a stream nearby, a little to the right
    cb = bed(lambda d: np.stack(NAT.creek(d, flow=0.35), 1), Ls)
    y += np.stack([cb[:, 0] * 0.25 + cb[:, 1] * 0.1, cb[:, 1] * 0.45 + cb[:, 0] * 0.2], 1) * 0.6
    # forest birds at their usual distances (RANGE), through the air/level/echo chain
    calls = [(0.8, NAT.cardinal, 25, -0.5), (5.5, NAT.chickadee, 20, 0.6), (9.0, NAT.wren, 18, -0.2),
             (13.5, NAT.dove, 60, 0.7), (17.0, NAT.cardinal, 35, 0.4), (21.5, NAT.chickadee, 28, -0.7),
             (25.0, NAT.swallows, 12, 0.1), (28.5, NAT.wren, 30, 0.5), (33.0, NAT.cardinal, 40, -0.3), (36.5, NAT.chickadee, 22, 0.3)]
    for t0, fn, dist, p in calls:
        cp = NAT.chain_params(dist)
        c = lp(fn(), cp['lp']) * cp['gain'] * 2.4
        place(y, c, t0, p); place(send, c * cp['wet'], t0, p)
    ir = NAT.make_ir(2.4)
    x = y + fold(np.stack([sg.fftconvolve(send[:, c], ir[:, c]) for c in range(2)], 1), L)
    return x


# ------------------------------------------------------------------ spot sounds
def spot_waterfall(modern=True):
    seed(81)
    Ls = 10.0
    def f(d):
        a = NAT.falls(d); b = NAT.falls(d)
        spray = hp(white(d), 3000) * 0.04
        mid = bp(pink(d), 500, 3000) * 0.12 * (0.85 + 0.15 * smooth_random(d, 3, lo=-1, hi=1))
        return np.stack([a + spray + mid, b + np.roll(spray, 500) + np.roll(mid, 300)], 1)
    y = bed(f, Ls)
    if modern:
        return y
    return ps1_loop(y, wet=0.4)


def spot_torch():
    seed(82)
    Ls = 8.0; L = n_(Ls)
    y = bed(lambda d: np.stack([NAT.fire_bed(d)] * 2, 1), Ls) * 0.8
    fl = bed(lambda d: lp(white(d), 700) * (0.6 + 0.4 * smooth_random(d, 6, lo=-1, hi=1)), Ls) * 0.12  # flame flutter
    y += np.stack([fl, fl], 1)
    for t0, x in NAT.fire_events(Ls):
        place(y, x, t0, R().uniform(-0.3, 0.3))
    return ps1_loop(y, wet=0.5)


def spot_windmill():
    seed(83)
    Ls = 8.0; L = n_(Ls)
    y = np.zeros((L, 2))
    # blades passing: whoosh 4 times per turn, one turn per 4 s -> 1 Hz
    w = pink(Ls)
    ph = np.arange(L) / SR * 1.0
    am = (0.5 - 0.5 * np.cos(2 * np.pi * ph)) ** 3
    bl = circ(lambda b: bp(b, 200, 1100), w) * (0.15 + 0.85 * am) * 0.15
    y += np.stack([bl, np.roll(bl, n_(0.05))], 1)
    # wooden creak: stick-slip pulses through wood resonances, twice per loop
    for t0 in (1.2, 5.2):
        d = 1.1
        rate = interp_curve([(0, 35), (0.4, 90), (0.8, 60), (d, 30)], d)
        ph_ = np.cumsum(rate) / SR
        imp = np.zeros(n_(d)); idx = np.where(np.diff(np.floor(ph_)) > 0)[0]
        imp[idx] = R().uniform(0.5, 1.0, len(idx))
        cr = sum(reson(imp, f, q) * a for f, q, a in ((420, 12, 1.0), (980, 15, 0.6), (1750, 18, 0.35)))
        cr *= env_adsr(d, 0.1, 0.2, 0.8, 0.3) * 5.0
        place(y, cr, t0, 0.2)
        # axle knock at the top of the turn
        kn = modal([160, 410, 900], [0.06, 0.03, 0.015], [1, 0.5, 0.3], 0.2) * 0.1
        place(y, kn, t0 + 1.4, -0.1)
    ir = ir_room(rt60=0.8, predelay=0.01, lp_start=8000, lp_end=2500)
    return circ_conv(y, ir, 0.12)


def spot_chimney():
    seed(84)
    Ls = 8.0; L = n_(Ls)
    y = bed(lambda d: np.stack([NAT.fire_bed(d)] * 2, 1), Ls) * 0.5
    for t0, x in NAT.fire_events(Ls)[::2]:  # fewer, cuter crackles
        place(y, x * 0.8, t0, R().uniform(-0.4, 0.4))
    # cartoon smoke puffs from the chimney: soft "pff" every 2 s with a tiny rising tone
    for k in range(4):
        d = 0.5
        pf = sweep_fast(pink(d), glide(500, 1600, d), 'low') * env_adsr(d, 0.06, 0.1, 0.5, 0.3) * 0.35
        pf = mix(pf, sine(glide(320, 520, 0.25)) * env_adsr(0.25, 0.02, 0.05, 0.6, 0.15) * 0.05)
        place(y, pf, 0.6 + 2.0 * k, 0.1)
    ir = ir_room(rt60=0.6, predelay=0.006, lp_start=12000, lp_end=5000)
    return circ_conv(y, ir, 0.1)


def spot_lighthouse():
    """Cartoon foghorn, heard from across the water (one shot)."""
    seed(85)
    d = 3.2
    t = tt(d)
    f = 98 * interp_curve([(0, 0.97), (0.25, 1.0), (2.6, 1.0), (d, 0.94)], d)
    v = sum(saw(f * r * (1 + dt)) for r, dt in ((1, 0), (1, 0.006), (1.5, -0.003)))
    v = lp(v, 900, order=2) * env_adsr(d, 0.25, 0.2, 0.85, 0.8)
    v = mix(v * 0.4, sine(f) * env_adsr(d, 0.3, 0.2, 0.8, 0.8) * 0.3)
    bellv = bell(nf('A5'), 2.5) * 0.08
    y = np.zeros((n_(d + 1.0), 2))
    add_at(y, v, 0); add_at(y, pan(bellv, 0.3), 2.7)
    return convolve(y, ir_room(rt60=2.5, predelay=0.06, lp_start=5000, lp_end=1500), 0.35)


def spot_thornbug():
    """A Thornbug nearby: stridulating chitters and mandible clicks (loop)."""
    seed(86)
    Ls = 6.0; L = n_(Ls)
    y = np.zeros((L, 2))
    for t0 in (0.3, 1.6, 2.4, 3.9, 5.0):
        d = R().uniform(0.25, 0.5)
        rate = R().uniform(45, 75)
        ph = np.cumsum(np.full(n_(d), rate)) / SR
        imp = np.zeros(n_(d)); idx = np.where(np.diff(np.floor(ph)) > 0)[0]
        imp[idx] = R().uniform(0.6, 1.0, len(idx))
        ch = sum(reson(imp, f, q) * a for f, q, a in ((2600, 6, 1.0), (4300, 8, 0.6), (6100, 10, 0.3)))
        ch *= env_adsr(d, 0.03, 0.05, 0.8, 0.1) * 3.0
        place(y, ch, t0, R().uniform(-0.3, 0.3))
    for t0 in (1.1, 3.3, 3.45, 5.6):
        c = bp(white(0.006), 1500, 6000) * env_exp(0.006, 0.0015, attack=0.0003)
        c = mix(c, modal([1300, 2900], [0.008, 0.005], [1, 0.5], 0.03) * 0.5)
        place(y, c * 0.3, t0, R().uniform(-0.3, 0.3))
    ir = ir_room(rt60=0.5, predelay=0.005, lp_start=10000, lp_end=4000)
    return circ_conv(y, ir, 0.08)


AMB = -28
SPOT = -26


def run(which=None):
    jobs = [
        ('amb_z1_meadow', amb_z1, SR, AMB, dict(zone=1, label='Meadow ambience', group='amb', desc='Chip-tone birds (WtWB bird songs played on simple waves), soft wind, a windmill creak')),
        ('amb_z2_creek', amb_z2, PS1_SR, AMB, dict(zone=2, label='Creek valley ambience', group='amb', desc='Creek babble, a field of crickets, frogs, distant waterfall, all crunched to 22 kHz with PS1 reverb')),
        ('amb_z3_seaside', amb_z3, SR, AMB, dict(zone=3, label='Seaside ambience', group='amb', desc='Rolling cartoon waves with twinkling foam, gulls, airy wind whistles')),
        ('amb_z4_hilltop', amb_z4, SR, AMB, dict(zone=4, label='Hilltop ambience', group='amb', desc='Wind in grass and trees, a stream, cardinal, wren, chickadee, dove, swallows at real distances')),
        ('spot_waterfall', lambda: spot_waterfall(True), SR, SPOT, dict(zone=4, label='Waterfall (modern)', group='spot', desc='Deep rumble and broad spray hiss, wide stereo')),
        ('spot_waterfall_ps1', lambda: spot_waterfall(False), PS1_SR, SPOT, dict(zone=2, label='Waterfall (PS1)', group='spot', desc='The same waterfall through the PS1 crunch and reverb')),
        ('spot_torch', spot_torch, PS1_SR, SPOT, dict(zone=2, label='Grotto torch', group='spot', desc='Crackling torch with flame flutter, PS1 cave reverb')),
        ('spot_windmill', spot_windmill, SR, SPOT, dict(zone=4, label='Windmill', group='spot', desc='Blades swishing past and a wooden creak each turn')),
        ('spot_chimney', spot_chimney, SR, SPOT, dict(zone=3, label='Hut chimney fire', group='spot', desc='Cosy crackle with cartoon smoke puffs')),
        ('spot_lighthouse', spot_lighthouse, SR, SPOT + 2, dict(zone=3, label='Lighthouse foghorn', group='spot', desc='A friendly foghorn across the water, then a small bell')),
        ('spot_thornbug', spot_thornbug, SR, SPOT - 2, dict(zone='all', label='Thornbug nearby', group='spot', desc='Scratchy chitters and mandible clicks, loops while one is close')),
    ]
    for sid, fn, sr, tgt, meta in jobs:
        if which and sid not in which:
            continue
        x = fn()
        loop = sid != 'spot_lighthouse'
        save(sid, x, sr, tgt, meta, mode='int' if loop else 'max', loop=loop)


if __name__ == '__main__':
    run(sys.argv[1:] or None)
