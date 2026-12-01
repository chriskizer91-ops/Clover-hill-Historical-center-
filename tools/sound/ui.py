"""Gate transformations, star, level clear jingle, tip bubble."""
from lib import *
from out import save
from scipy import signal as _sig
import nature as NAT

_IR = {}


def ir(kind):
    if kind not in _IR:
        s = R().bit_generator.state
        seed(5000 + len(_IR))
        _IR[kind] = {'hall': lambda: ir_room(rt60=2.4, predelay=0.025, lp_start=11000, lp_end=3000),
                     'small': lambda: ir_room(rt60=0.6, predelay=0.006, lp_start=12000, lp_end=5000),
                     'cel': lambda: ir_room(rt60=0.9, predelay=0.01, lp_start=12000, lp_end=5000)}[kind]()
        R().bit_generator.state = s
    return _IR[kind]


def ps1_bar(x, wet=0.35):
    """PS1-era treatment kept at 44.1k so it can sit inside a mixed file."""
    y = ps1_sample(x)
    y = _sig.resample_poly(y, 2, 1)
    return schroeder(y, SR, size=1.0, fb=0.80, damp=0.45, wet=wet, spread=37, predelay=0.02,
                     combs=(1557, 1617, 1491, 1422, 1277, 1356), aps=(225, 341, 556), out_hp=320, out_lp=6000)


def chip(f, dur, width=0.25, dec=0.12):
    return pulse(const(f, dur), width) * env_adsr(dur, 0.002, 0.03, 0.7, min(dec, dur * 0.5))


def gate1():
    """Flat picture -> voxel blocks: paper flutter, then the image 'digitises' into chunky blocks."""
    seed(61)
    d = 2.1
    y = np.zeros((n_(d), 2))
    # paper flutter
    fl = bp(white(0.5), 900, 4500) * env_adsr(0.5, 0.02, 0.1, 0.6, 0.3)
    flap = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(glide(18, 34, 0.5)) / SR))
    add_at(y, pan(fl * lp(flap, 300) * 0.6, -0.2), 0)
    # digitising: blips on a pentatonic scale, faster and higher
    scale = [nf(n) for n in ('C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6', 'C7')]
    t = 0.2; k = 0
    while t < 1.3:
        u = (t - 0.2) / 1.1
        f = scale[min(len(scale) - 1, int(u * len(scale) + rng.integers(0, 2)))]
        b = chip(f, 0.05, rng.choice([0.125, 0.25, 0.5]), 0.03) * (0.25 + 0.25 * u)
        add_at(y, pan(b, rng.uniform(-0.6, 0.6)), t)
        t += 0.09 * (1 - 0.75 * u); k += 1
    # resolution riser: sample-and-hold noise whose 'pixel size' shrinks
    rs = np.zeros(n_(1.15))
    w = white(1.15); seg = n_(0.05)
    for s0 in range(0, len(rs), seg):
        fac = int(np.interp(s0 / len(rs), [0, 1], [60, 3]))
        rs[s0:s0 + seg] = samplehold(w[s0:s0 + seg], fac)[:len(rs[s0:s0 + seg])]
    rs = lp(rs, 6000) * env_adsr(1.15, 0.6, 0.0, 1, 0.08) * 0.18
    add_at(y, rs, 0.2)
    # the chunk: blocks snap into place
    cd = 0.75
    chord = sum(chip(nf(n), cd, 0.25, 0.4) for n in ('C5', 'G5', 'C6', 'E6')) * 0.18
    bass = tri(const(nf('C3'), cd), steps=16) * env_exp(cd, 0.25) * 0.5
    thunk = lp(lfsr_noise(0.08, clock=4000), 3000) * env_exp(0.08, 0.02) * 0.6
    add_at(y, ps1_bar(mix(chord * env_exp(cd, 0.3), bass, fit(thunk, n_(cd))), wet=0.25), 1.32)
    return y


def gate2():
    """Voxels -> faceted triangles: ink lines scratch in, then colour fills with a bright chime."""
    seed(62)
    d = 2.6
    y = np.zeros((n_(d), 2))
    t = 0.0
    for k in range(5):
        sd = rng.uniform(0.12, 0.22)
        fc = 2600 * np.exp(0.35 * smooth_random(sd, 28, lo=-1, hi=1))
        st = sweep_fast(white(sd), fc, 'band') * env_adsr(sd, 0.015, 0.03, 0.8, 0.05)
        st *= 0.7 + 0.3 * np.abs(smooth_random(sd, 60, lo=-1, hi=1))
        add_at(y, pan(st * 0.6, rng.uniform(-0.5, 0.5)), t)
        tap = hp(white(0.003), 2000) * env_exp(0.003, 0.001) * 0.3
        add_at(y, tap, t)
        t += sd + rng.uniform(0.02, 0.07)
    brush = sweep_fast(pink(0.35), glide(800, 3500, 0.35), 'band') * env_adsr(0.35, 0.1, 0.05, 0.7, 0.15) * 0.5
    add_at(y, np.stack([brush, np.roll(brush, 80)], 1), t)
    t += 0.2
    for k, n in enumerate(('C6', 'E6', 'G6', 'C7', 'E7')):
        v = glock(nf(n), 1.0) * 0.5 + fit(pluck(nf(n), 0.5, damp=0.993, bright=0.8), n_(1.0)) * 0.3
        add_at(y, pan(v, -0.6 + 0.3 * k), t + 0.055 * k)
    pd = 1.3
    tm = tt(pd)
    pad = sum(sine(const(nf(n), pd)) for n in ('C5', 'E5', 'G5', 'B5')) * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * tm))
    pad *= env_adsr(pd, 0.25, 0.2, 0.6, 0.8) * 0.08
    add_at(y, np.stack([pad, np.roll(pad, 200)], 1), t + 0.05)
    return convolve(y, ir('cel'), 0.15)


def gate3():
    """Faceted triangles -> real fur: a deep cinematic swell that opens out into a wide, warm chord."""
    seed(63)
    d = 4.2
    y = np.zeros((n_(d), 2))
    rd = 1.7
    riser = sweep_fast(pink(rd), glide(250, 7000, rd), 'low') * env_adsr(rd, 1.5, 0, 1, 0.12) ** 1.5 * 0.5
    add_at(y, np.stack([riser, np.roll(riser, 300)], 1), 0)
    sub = sine(glide(38, 55, rd)) * env_adsr(rd, 1.4, 0, 1, 0.15) * 0.5
    add_at(y, sub, 0)
    rb = bell(nf('G5'), 1.6)[::-1] * 0.25
    rb = rb * env_adsr(1.6, 0.05, 0, 1, 0.02)
    add_at(y, pan(rb, 0.0), rd - 1.6)
    hit_t = rd
    boom = mix(sine(glide(62, 32, 0.8)) * env_exp(0.8, 0.25), lp(white(0.5), 180, order=4) * env_exp(0.5, 0.1) * 1.4)
    add_at(y, boom * 0.9, hit_t)
    pd = 2.5
    for n, p in (('C3', 0), ('G3', -0.3), ('D4', 0.3), ('E4', -0.5), ('B4', 0.5), ('G5', 0)):
        f = nf(n)
        v = sum(saw(const(f * (1 + dt), pd)) for dt in (-0.004, 0, 0.0045)) / 3
        v = lp(v, 1800 if f < 300 else 2600, order=2) * env_adsr(pd, 0.08, 0.4, 0.6, 1.6) * 0.16
        add_at(y, pan(v, p), hit_t)
    add_at(y, pan(bell(nf('E6'), 2.0) * 0.12, 0.25), hit_t + 0.02)
    # a gust of real wind (What the Water Brings wind recipe) carries it off
    body, leaves = NAT.wind(2.4, strength=0.8)
    wg = (body + leaves) * env_adsr(2.4, 0.3, 0.3, 0.7, 1.4) * 1.3
    add_at(y, np.stack([wg, np.roll(wg, 400)], 1), hit_t + 0.1)
    return convolve(y, ir('hall'), 0.2)


def star():
    seed(64)
    d = 3.0
    y = np.zeros((n_(d), 2))
    notes = ('C6', 'D6', 'E6', 'G6', 'A6', 'C7', 'D7', 'E7', 'G7', 'A7', 'C8')
    for k, n in enumerate(notes):
        add_at(y, pan(glock(nf(n), 0.9) * (0.35 + 0.03 * k), -0.8 + 1.6 * k / (len(notes) - 1)), 0.045 * k)
    t0 = 0.045 * len(notes)
    for n, p in (('C6', -0.3), ('E6', 0.3), ('G6', 0), ('C7', 0)):
        add_at(y, pan(bell(nf(n), 2.4) * 0.12, p), t0)
    pd = 2.4
    pad = sum(sum(saw(const(nf(n) * (1 + dt), pd)) for dt in (-0.003, 0.003)) for n in ('C4', 'G4', 'E5'))
    pad = lp(pad, 2200) * env_adsr(pd, 0.15, 0.4, 0.5, 1.5) * 0.06
    add_at(y, np.stack([pad, np.roll(pad, 250)], 1), t0)
    wh = sweep_fast(pink(0.6), glide(500, 4000, 0.6), 'band') * env_adsr(0.6, 0.4, 0, 1, 0.15) * 0.3
    add_at(y, np.stack([wh, np.roll(wh, 90)], 1), 0)
    add_at(y, mix(sine(glide(70, 40, 0.5)) * env_exp(0.5, 0.15) * 0.4), t0)
    return convolve(y, ir('hall'), 0.2)


def clear_jingle():
    """Four bars that walk through the four eras: chip, PS1, cel-shaded, modern."""
    seed(65)
    e8 = 0.15
    bar = 4 * e8
    y = np.zeros((n_(bar * 3 + 3.0), 2))
    # bar 1 - chip (C)
    b1 = np.zeros(n_(bar + 0.3))
    for k, n in enumerate(('C5', 'E5', 'G5', 'C6')):
        add_at(b1, chip(nf(n), e8 * 0.9, 0.25, 0.05) * 0.4, k * e8)
    add_at(b1, tri(const(nf('C3'), bar), steps=16) * env_adsr(bar, 0.005, 0.1, 0.7, 0.05) * 0.5, 0)
    add_at(y, b1, 0)
    # bar 2 - PS1 sampled (F): electric-piano-ish tines + soft bass, through ADPCM and SPU reverb
    b2 = np.zeros(n_(bar + 0.3))
    for k, n in enumerate(('A4', 'C5', 'F5', 'A5')):
        f = nf(n)
        ep = modal([f, 2 * f, 3.98 * f, 7.1 * f], [0.5, 0.2, 0.06, 0.02], [1, 0.3, 0.25, 0.1], e8 * 1.6)
        add_at(b2, ep * 0.45, k * e8)
    bs = lp(saw(const(nf('F2'), bar)), 600) * env_adsr(bar, 0.01, 0.1, 0.6, 0.06) * 0.5
    add_at(b2, bs, 0)
    add_at(y, ps1_bar(b2, wet=0.3), bar)
    # bar 3 - cel-shaded (G): marimba + glock, bright and bouncy
    b3 = np.zeros((n_(bar + 0.5), 2))
    for k, n in enumerate(('B4', 'D5', 'G5', 'B5')):
        v = mix(marimba(nf(n), 0.35) * 0.5, glock(nf(n) * 2, 0.35) * 0.18)
        add_at(b3, pan(v, -0.4 + 0.27 * k), k * e8)
    add_at(b3, marimba(nf('G2'), 0.5) * 0.6, 0)
    add_at(y, convolve(b3, ir('cel'), 0.12), 2 * bar)
    # bar 4 - modern (C): a wide warm chord, bell top, low drum
    pd = 2.6
    b4 = np.zeros((n_(pd + 0.1), 2))
    for n, p in (('C3', 0), ('G3', -0.3), ('E4', 0.3), ('C5', -0.2), ('G5', 0.2), ('C6', 0)):
        f = nf(n)
        v = sum(saw(const(f * (1 + dt), pd)) for dt in (-0.004, 0.004)) / 2
        v = lp(v, 2400) * env_adsr(pd, 0.03, 0.4, 0.55, 1.6) * 0.14
        add_at(b4, pan(v, p), 0)
    add_at(b4, pan(bell(nf('C6'), 2.4) * 0.22, 0.0), 0)
    add_at(b4, pan(glock(nf('G6'), 1.5) * 0.15, 0.4), 0.0)
    drum = mix(sine(glide(90, 55, 0.6)) * env_exp(0.6, 0.18), lp(white(0.1), 400) * env_exp(0.1, 0.02))
    add_at(b4, drum * 0.6, 0)
    add_at(y, convolve(b4, ir('hall'), 0.22), 3 * bar)
    return trim_tail(y, SR)


def tip():
    seed(66)
    d = 0.18
    f = interp_curve([(0, 560), (0.045, 930), (d, 960)], d, log=True)
    v = (sine(f) + 0.12 * sine(2 * f)) * env_adsr(d, 0.004, 0.05, 0.35, 0.1)
    tk = glock(nf('E7'), 0.15) * 0.06
    return convolve(mix(v, tk), ir('small'), 0.08)


def run():
    print('ui')
    save('gate_1_picture_to_voxels', gate1(), SR, -15, dict(zone='gates', label='Gate 1: flat picture to voxel blocks', group='gate1',
         desc='Paper flutter, chip blips that speed up as the picture "digitises", then the blocks clunk into place'))
    save('gate_2_voxels_to_triangles', gate2(), SR, -15, dict(zone='gates', label='Gate 2: voxels to triangles (ink, then colour)', group='gate2',
         desc='Pen strokes scratch in the ink lines, a brush swish, then a bright chime as the colour fills'))
    save('gate_3_triangles_to_real', gate3(), SR, -15, dict(zone='gates', label='Gate 3: triangles to real fur', group='gate3',
         desc='A deep rising swell that opens into a wide warm chord and a gust of real wind'))
    save('star_collect', star(), SR, -14, dict(zone='finish', label='Goal star collect', group='star',
         desc='Glittering run up the scale into a bell chord'))
    save('level_clear', clear_jingle(), SR, -15, dict(zone='finish', label='Level clear jingle', group='clear',
         desc='Four bars, one per era: chip, PS1, cel-shaded, then a big modern chord'))
    save('tip_bubble', tip(), SR, -25, dict(zone='finish', label='Tip bubble pop-up', group='tip',
         desc='Soft little "bloop" with a tiny sparkle, quiet because it plays often'))


if __name__ == '__main__':
    run()
