"""Zone 4 - Real 3D Hilltop: modern hi-fi, layered, natural foley, stereo, outdoor air."""
from lib import *
from out import save

ZM = dict(zone=4)
_IR = {}


def air(x, wet=0.1, kind='out'):
    if kind not in _IR:
        s = R().bit_generator.state
        seed(4000 + len(_IR))
        _IR[kind] = (ir_room(rt60=0.9, predelay=0.012, lp_start=8000, lp_end=2200, width=1.0) if kind == 'out'
                     else ir_room(rt60=2.2, predelay=0.02, lp_start=10000, lp_end=3000, width=1.0))
        R().bit_generator.state = s
    return convolve(x, _IR[kind], wet)


def grains(dur, count, lo, hi, glen=(0.0015, 0.006), times=None, sr=SR, stereo_w=0.4):
    y = np.zeros((n_(dur, sr), 2))
    for k in range(count):
        g = rng.uniform(*glen)
        c = rng.uniform(lo, hi)
        x = bp(white(g + 0.004, sr), c / 1.35, min(c * 1.35, sr * 0.45), sr=sr) * env_exp(g + 0.004, g / 2, sr, attack=0.0004)
        t0 = rng.uniform(0, dur - g - 0.004) if times is None else times()
        add_at(y, pan(x * rng.uniform(0.2, 1.0) ** 1.5, rng.uniform(-stereo_w, stereo_w)), max(0, t0), sr)
    return y


def coin():
    seed(41)
    y = np.zeros((n_(1.6), 2))
    base = 2480
    ratios = [1, 1.52, 2.07, 2.71, 3.34, 4.12, 4.9]
    dec = [0.5, 0.36, 0.27, 0.19, 0.14, 0.1, 0.07]
    amp = [1, 0.7, 0.55, 0.4, 0.3, 0.2, 0.12]
    for k, (dt, g, p, sc) in enumerate([(0, 0.7, -0.15, 1.0), (0.038, 1.0, 0.15, 1.012)]):
        tick = hp(white(0.003), 3000) * np.linspace(1, 0, n_(0.003))
        ring = modal([base * sc * r for r in ratios], dec, amp, 1.5, detune=0.0025)
        ring = fit(ring, n_(1.5)); ring[:len(tick)] += tick * 0.8
        add_at(y, pan(ring * g, p), dt)
    # warm magical chime layer (quiet, musical)
    ch = mix(bell(nf('E6'), 1.5) * 0.12, glock(nf('B6'), 1.2) * 0.12)
    add_at(y, pan(fit(ch, n_(1.5)), 0.0), 0.04)
    # air sparkle
    sp = hp(white(0.5), 7000) * env_exp(0.5, 0.12, attack=0.02) * 0.06
    add_at(y, np.stack([sp, np.roll(sp, 311)], 1), 0.03)
    return air(y, 0.18)


def jump():
    seed(42)
    d = 0.36
    y = np.zeros((n_(d), 2))
    push = grains(0.05, 22, 2000, 9000) * 0.8
    add_at(y, push, 0)
    thud = lp(white(0.06), 180, order=4) * env_exp(0.06, 0.018) * 1.2
    add_at(y, thud, 0)
    wh = sweep_fast(pink(0.3), glide(350, 1400, 0.3), 'band') * env_adsr(0.3, 0.06, 0.08, 0.6, 0.15) * 0.9
    add_at(y, np.stack([wh, np.roll(wh, 90)], 1), 0.015)
    fur = hp(white(0.25), 4000) * env_adsr(0.25, 0.05, 0.05, 0.4, 0.15) * 0.08
    add_at(y, pan(fur, 0.2), 0.03)
    return air(y, 0.06)


def land():
    seed(43)
    d = 0.4
    y = np.zeros((n_(d), 2))
    thump = lp(white(0.12), 160, order=4) * env_exp(0.12, 0.03) * 2.0
    thump = mix(thump, sine(glide(75, 42, 0.12)) * env_exp(0.12, 0.04) * 0.8)
    add_at(y, thump, 0)
    add_at(y, grains(0.13, 70, 1800, 9500) * 0.9, 0.0)
    add_at(y, grains(0.15, 12, 1500, 5000, glen=(0.003, 0.01)) * 0.5, 0.05)
    return air(y, 0.06)


def step_grass(i):
    seed(430 + i)
    d = 0.2
    y = np.zeros((n_(d), 2))
    heel = lp(white(0.05), 140, order=4) * env_exp(0.05, 0.012) * 0.9
    add_at(y, heel, 0)
    # heel crush then toe roll: two lumps of rustle
    add_at(y, grains(0.07, 26 + 4 * i, 1800, 9500), 0.0)
    add_at(y, grains(0.06, 14 + 3 * i, 2500, 9000) * 0.6, 0.06 + 0.01 * i)
    return air(y, 0.04)


def step_stone(i):
    seed(440 + i)
    d = 0.2
    y = np.zeros((n_(d), 2))
    click = hp(white(0.003), 1200) * env_exp(0.003, 0.0008, attack=0.0002)
    body = bp(white(0.03), 250, 900) * env_exp(0.03, 0.006) * 0.8
    add_at(y, mix(click, body), 0)
    add_at(y, grains(0.06, 10, 2500, 7500, glen=(0.0008, 0.0025)) * 0.5, 0.003)
    toe = hp(white(0.002), 1500) * env_exp(0.002, 0.0006) * 0.3
    add_at(y, toe, 0.07 + 0.015 * i)
    add_at(y, grains(0.04, 6, 3000, 8000, glen=(0.0008, 0.002)) * 0.35, 0.072 + 0.015 * i)
    return air(y, 0.07)


def step_wade(i):
    seed(450 + i)
    d = 0.6
    y = np.zeros((n_(d), 2))
    body = sweep_fast(white(0.28), glide(2600, 700, 0.28), 'low') * env_adsr(0.28, 0.015, 0.06, 0.4, 0.18) * 0.8
    add_at(y, pan(body, 0.0), 0)
    low = lp(white(0.15), 300) * env_adsr(0.15, 0.02, 0.05, 0.3, 0.08) * 0.8
    add_at(y, low, 0)
    for _ in range(10 + 3 * i):
        add_at(y, pan(bubble(rng.uniform(1.2, 5), amp=rng.uniform(0.08, 0.3)), rng.uniform(-0.4, 0.4)), rng.uniform(0.01, 0.25))
    for _ in range(5):  # drips falling back off the leg
        add_at(y, pan(bubble(rng.uniform(0.8, 2.2), amp=rng.uniform(0.05, 0.15), rise=0.3), rng.uniform(-0.5, 0.5)), rng.uniform(0.2, 0.5))
    return air(y, 0.05)


def stomp():
    seed(46)
    d = 0.6
    y = np.zeros((n_(d), 2))
    # chitin shell cracking
    for k in range(7):
        c = bp(white(0.004), 1800, 8000) * env_exp(0.004, 0.0012, attack=0.0002)
        add_at(y, pan(c * rng.uniform(0.4, 1.0), rng.uniform(-0.3, 0.3)), rng.uniform(0, 0.05) if k else 0)
    thud = lp(white(0.1), 220, order=4) * env_exp(0.1, 0.025) * 1.5
    add_at(y, thud, 0)
    sq = sweep_fast(white(0.25), glide(1600, 420, 0.25), 'band') * env_adsr(0.25, 0.01, 0.05, 0.5, 0.15) * 0.35
    add_at(y, pan(sq, 0.05), 0.02)
    # defeat: a soft puff of air as it poofs
    pf = lp(pink(0.35), 1400) * env_adsr(0.35, 0.05, 0.1, 0.4, 0.2) * 0.35
    add_at(y, np.stack([pf, np.roll(pf, 120)], 1), 0.12)
    return air(y, 0.08)


def hit():
    seed(47)
    d = 0.6
    y = np.zeros((n_(d), 2))
    boom = mix(sine(glide(85, 38, 0.2)) * env_exp(0.2, 0.06), lp(white(0.15), 250, order=4) * env_exp(0.15, 0.03) * 1.5)
    add_at(y, boom, 0)
    smack = bp(white(0.02), 600, 4000) * env_exp(0.02, 0.005)
    add_at(y, smack * 0.9, 0)
    fur = sweep_fast(pink(0.3), glide(2500, 800, 0.3), 'band') * env_adsr(0.3, 0.01, 0.08, 0.4, 0.18) * 0.5
    add_at(y, np.stack([fur, np.roll(fur, 70)], 1), 0.01)
    # a subtle tonal 'sting' (modern games mark damage with a short dissonant tone)
    st = (sine(const(nf('F#5'), 0.35)) + sine(const(nf('G5'), 0.35)) * 0.7) * env_exp(0.35, 0.1, attack=0.004) * 0.07
    add_at(y, st, 0.01)
    return air(y, 0.1)


def splash():
    seed(48)
    d = 2.0
    y = np.zeros((n_(d), 2))
    slap = hp(white(0.012), 600) * env_exp(0.012, 0.003, attack=0.0003)
    add_at(y, slap * 1.2, 0)
    body = sweep_fast(white(0.9), interp_curve([(0, 3000), (0.04, 9000), (0.9, 900)], 0.9, log=True), 'low')
    body *= env_adsr(0.9, 0.012, 0.15, 0.45, 0.65)
    add_at(y, np.stack([body, np.roll(body, 150)], 1) * 0.7, 0.002)
    cav = sine(glide(180, 60, 0.3)) * env_exp(0.3, 0.08) * 0.5 + lp(white(0.3), 200) * env_exp(0.3, 0.07)
    add_at(y, cav, 0.01)
    for _ in range(140):
        t0 = 0.02 + rng.exponential(0.18)
        if t0 > 1.2: continue
        add_at(y, pan(bubble(rng.uniform(1.0, 8.0), amp=rng.uniform(0.03, 0.18)), rng.uniform(-0.6, 0.6)), t0)
    for _ in range(40):  # droplets raining back down
        t0 = rng.uniform(0.35, 1.3)
        dr = mix(bubble(rng.uniform(0.6, 2.0), amp=rng.uniform(0.04, 0.14), rise=0.4),
                 lp(hp(white(0.003), 2500), 9000) * env_exp(0.003, 0.001) * rng.uniform(0.01, 0.03))
        add_at(y, pan(dr, rng.uniform(-0.8, 0.8)), t0)
    return air(y, 0.1)


def bounce():
    seed(49)
    d = 0.8
    y = np.zeros((n_(d), 2))
    t = tt(0.5)
    f = 95 * (1 + 0.5 * (1 - np.exp(-t / 0.05))) * (1 + 0.12 * np.exp(-t / 0.15) * np.sin(2 * np.pi * 9 * t))
    mem = sine(f) * env_exp(0.5, 0.12, attack=0.003) + 0.3 * sine(2.1 * f) * env_exp(0.5, 0.06)
    add_at(y, mem * 0.9, 0)
    squish = sweep_fast(white(0.15), glide(900, 2200, 0.15), 'band') * env_adsr(0.15, 0.005, 0.03, 0.4, 0.09) * 0.3
    add_at(y, squish, 0)
    up = sweep_fast(pink(0.4), glide(400, 1800, 0.4), 'band') * env_adsr(0.4, 0.08, 0.05, 0.6, 0.25) * 0.5
    add_at(y, np.stack([up, np.roll(up, 100)], 1), 0.05)
    spores = hp(white(0.6), 6000) * env_adsr(0.6, 0.05, 0.1, 0.3, 0.4) * 0.04
    add_at(y, np.stack([spores, np.roll(spores, 500)], 1), 0.05)
    return air(y, 0.07)


def run():
    print('zone 4')
    save('z4_coin', coin(), SR, -14, dict(ZM, label='Coin', group='coin', desc='Two real-sounding metal coin rings with a soft chime and air'))
    save('z4_jump', jump(), SR, -19, dict(ZM, label='Jump', group='jump', desc='Grass push-off, fur whoosh'))
    save('z4_land', land(), SR, -21, dict(ZM, label='Land', group='land', desc='Body thump into crushed grass'))
    for i in range(3):
        save(f'z4_step_grass_{i+1}', step_grass(i), SR, -26, dict(ZM, label='Footsteps on grass', group='step_grass', desc='Heel and toe rustle in real grass'))
    for i in range(3):
        save(f'z4_step_stone_{i+1}', step_stone(i), SR, -26, dict(ZM, label='Footsteps on stone (ruins)', group='step_stone', desc='Paw clicks and grit on stone'))
    for i in range(3):
        save(f'z4_step_wade_{i+1}', step_wade(i), SR, -25, dict(ZM, label='Wading in shallow water', group='step_wade', desc='Splash, bubbles and drips'))
    save('z4_stomp', stomp(), SR, -15, dict(ZM, label='Thornbug stomp', group='stomp', desc='Shell crack, squish and a puff'))
    save('z4_hit', hit(), SR, -16, dict(ZM, label='Pip gets hit', group='hit', desc='Low impact, fur swish, faint sting'))
    save('z4_splash', splash(), SR, -16, dict(ZM, label='Splash', group='splash', desc='Big layered splash, bubbles and falling drops'))
    save('z4_bounce', bounce(), SR, -16, dict(ZM, label='Mushroom bounce', group='bounce', desc='Rubbery cap thump, squish and an upward whoosh'))


if __name__ == '__main__':
    run()
