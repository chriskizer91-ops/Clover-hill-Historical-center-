"""Zone 3 - Cel-shaded seaside: GameCube-era bright, bouncy, cartoony (pluck + chime)."""
from lib import *
from out import save

ZM = dict(zone=3)
_IR = None


def room(x, wet=0.12):
    global _IR
    if _IR is None:
        s = R().bit_generator.state
        seed(3000)
        _IR = ir_room(rt60=0.7, predelay=0.008, lp_start=12000, lp_end=5000, width=0.9)
        R().bit_generator.state = s
    return convolve(x, _IR, wet)


def sparkle(dur, count, lo=4500, hi=9000, sr=SR):
    y = np.zeros((n_(dur), 2))
    for _ in range(count):
        f = rng.uniform(lo, hi); d = rng.uniform(0.05, 0.15)
        s = sine(const(f, d)) * env_exp(d, d / 4, attack=0.002)
        add_at(y, pan(s * rng.uniform(0.2, 0.5), rng.uniform(-0.7, 0.7)), rng.uniform(0, dur - d))
    return y


def coin():
    seed(31)
    y = np.zeros((n_(1.1), 2))
    for k, (n, p) in enumerate([('E6', -0.35), ('G#6', 0.0), ('B6', 0.35), ('E7', 0.1)]):
        f = nf(n)
        v = glock(f, 0.8) * 0.8 + fit(pluck(f, 0.4, damp=0.99, bright=0.8), n_(0.8)) * 0.45
        add_at(y, pan(v * (1.0 if k < 3 else 0.8), p), 0.045 * k)
    add_at(y, sparkle(0.6, 10) * 0.6, 0.12)
    return room(y, 0.14)


def jump():
    seed(32)
    d = 0.2
    t = tt(d)
    f = glide(480, 1150, d) * (1 + 0.015 * np.sin(2 * np.pi * 22 * t))
    wh = sine(f) + 0.18 * sine(f * 2) + 0.05 * sine(f * 3)
    wh *= env_adsr(d, 0.01, 0.06, 0.7, 0.08)
    breath = bp(white(d), 1500, 5000) * env_adsr(d, 0.02, 0.05, 0.5, 0.1) * 0.12
    tick = pluck(nf('C6'), 0.12, damp=0.98) * 0.3
    return room(mix(wh * 0.6, breath, tick), 0.1)


def land():
    seed(33)
    d = 0.18
    puff = lp(white(d), 1100) * env_exp(d, 0.035, attack=0.002)
    pom = marimba(nf('G3'), 0.2) * 0.5
    return room(mix(puff, pom), 0.08)


def step_sand(i):
    seed(330 + i)
    d = 0.1
    sh = bp(white(d), 900, 4500) * env_adsr(d, 0.008, 0.02, 0.4, 0.06)
    gr = np.abs(white(d)) > 2.2
    sh *= 0.6 + 0.8 * lp(gr.astype(float), 600)
    tick = marimba(nf(['A5', 'C6', 'G5'][i]), 0.08) * 0.12
    return room(mix(sh * 0.6, tick), 0.06)


def step_wade(i):
    seed(340 + i)
    d = 0.3
    y = np.zeros(n_(d))
    f0 = [700, 820, 620][i]
    pl = sine(glide(f0, f0 * 2.2, 0.05)) * env_exp(0.05, 0.02, attack=0.001)
    add_at(y, pl * 0.6, 0.0)
    sp = bp(white(0.12), 1000, 6000) * env_adsr(0.12, 0.004, 0.03, 0.4, 0.07)
    add_at(y, sp * 0.4, 0.005)
    for k in range(2):
        f = rng.uniform(1500, 2600)
        dr = sine(glide(f, f * 1.6, 0.03)) * env_exp(0.03, 0.01)
        add_at(y, dr * 0.25, rng.uniform(0.07, 0.18))
    return room(y, 0.08)


def stomp():
    seed(35)
    y = np.zeros((n_(0.8), 2))
    pop = sine(glide(1600, 260, 0.03)) * env_exp(0.03, 0.012, attack=0.0005)
    pop = mix(pop, lp(white(0.02), 4000) * env_exp(0.02, 0.004) * 0.6)
    add_at(y, pop, 0)
    sq = sine(glide(300, 120, 0.12)) * env_exp(0.12, 0.04) * 0.6
    add_at(y, sq, 0.005)
    for k, (n, p) in enumerate([('C6', -0.3), ('E6', 0), ('G6', 0.3)]):
        v = marimba(nf(n), 0.4) * 0.7 + glock(nf(n) * 2, 0.4) * 0.18
        add_at(y, pan(v, p), 0.07 + 0.05 * k)
    add_at(y, sparkle(0.35, 6) * 0.5, 0.18)
    return room(y, 0.12)


def hit():
    seed(36)
    y = np.zeros((n_(0.75), 2))
    bonk = modal([780, 1850, 3100, 4200], [0.05, 0.02, 0.01, 0.006], [1, 0.5, 0.3, 0.15], 0.15)
    bonk = bonk * env_exp(0.15, 0.06, attack=0.0005)
    add_at(y, bonk * 0.9, 0)
    d = 0.4
    t = tt(d)
    f = glide(1250, 380, d) * (1 + 0.02 * np.sin(2 * np.pi * 9 * t))
    sw = (sine(f) + 0.15 * sine(2 * f)) * env_adsr(d, 0.01, 0.1, 0.6, 0.15) * 0.45
    add_at(y, sw, 0.04)
    for k in range(3):  # little 'stars'
        add_at(y, pan(glock(nf(['E7', 'C7', 'A6'][k]), 0.25) * 0.15, [-0.6, 0.6, 0][k]), 0.18 + 0.08 * k)
    return room(y, 0.12)


def splash():
    seed(37)
    d = 1.1
    y = np.zeros((n_(d), 2))
    body = sweep_fast(white(0.7), interp_curve([(0, 1500), (0.06, 7000), (0.7, 1200)], 0.7, log=True), 'low')
    body *= env_adsr(0.7, 0.01, 0.1, 0.5, 0.5)
    add_at(y, body * 0.7, 0)
    plop = sine(glide(260, 90, 0.18)) * env_exp(0.18, 0.06) * 0.7
    add_at(y, plop, 0)
    for _ in range(18):
        b = bubble(rng.uniform(2, 7), amp=rng.uniform(0.2, 0.5), rise=0.25)
        add_at(y, pan(b, rng.uniform(-0.6, 0.6)), rng.uniform(0.05, 0.5))
    for k in range(6):  # droplets falling back: bright plinks
        f = rng.uniform(1800, 3200)
        add_at(y, pan(sine(glide(f, f * 1.8, 0.04)) * env_exp(0.04, 0.012) * 0.3, rng.uniform(-0.7, 0.7)), 0.45 + 0.07 * k + rng.uniform(0, 0.03))
    return room(y, 0.1)


def bounce():
    seed(38)
    d = 0.65
    t = tt(d)
    f = glide(110, 160, d) * (1 + 0.25 * np.exp(-t / 0.18) * np.sin(2 * np.pi * 11 * t))
    buzz = saw(f)
    fc = interp_curve([(0, 400), (0.05, 2400), (0.3, 900), (d, 500)], d, log=True)
    tw = sweep_fast(buzz, fc, 'band') * env_adsr(d, 0.003, 0.15, 0.5, 0.3)
    body = sine(f * 2) * env_exp(d, 0.2) * 0.4
    thump = sine(glide(150, 70, 0.08)) * env_exp(0.08, 0.025)
    y = mix(tw * 1.2, body, thump * 0.8)
    return room(y, 0.1)


def run():
    print('zone 3')
    save('z3_coin', coin(), SR, -14, dict(ZM, label='Coin', group='coin', desc='Quick four-note glockenspiel and pluck sparkle'))
    save('z3_jump', jump(), SR, -18, dict(ZM, label='Jump', group='jump', desc='Little slide-whistle "fwip" up'))
    save('z3_land', land(), SR, -21, dict(ZM, label='Land', group='land', desc='Soft "pomf" with a wooden tock'))
    for i in range(3):
        save(f'z3_step_sand_{i+1}', step_sand(i), SR, -26, dict(ZM, label='Footsteps on sand', group='step_sand', desc='Soft "shff" with a tiny marimba tick'))
    for i in range(3):
        save(f'z3_step_wade_{i+1}', step_wade(i), SR, -25, dict(ZM, label='Wading in shallow water', group='step_wade', desc='Cartoon "plip" splashes'))
    save('z3_stomp', stomp(), SR, -15, dict(ZM, label='Thornbug stomp', group='stomp', desc='Pop then a happy marimba triad'))
    save('z3_hit', hit(), SR, -16, dict(ZM, label='Pip gets hit', group='hit', desc='Wooden "bonk", falling whistle, little stars'))
    save('z3_splash', splash(), SR, -17, dict(ZM, label='Splash', group='splash', desc='Cartoon sploosh, bubbles and droplets'))
    save('z3_bounce', bounce(), SR, -16, dict(ZM, label='Mushroom bounce', group='bounce', desc='Jaw-harp "boing"'))


if __name__ == '__main__':
    run()
