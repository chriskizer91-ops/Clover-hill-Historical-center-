"""Zone 1 - Billboard Meadow: 16-bit / N64-style chip tones."""
from lib import *
from out import save

Z = 'z1'
ZM = dict(zone=1)


def coin():
    a = pulse(const(nf('C6'), 0.07), 0.25) * env_adsr(0.07, 0.002, 0.02, 0.8, 0.005)
    d = 0.5
    t = tt(d)
    f = nf('F6') * (1 + 0.006 * np.sin(2 * np.pi * 7 * t))
    b = pulse(f, interp_curve([(0, 0.25), (d, 0.45)], d)) * env_exp(d, 0.16, attack=0.001)
    b += 0.25 * tri(f * 2) * env_exp(d, 0.08)
    b *= env_adsr(d, 0, 0, 1, 0.15)
    y = concat(a, b)
    echo = np.concatenate([np.zeros(n_(0.09)), y])[:len(y) + n_(0.09)] * 0.25
    return mix(y, echo)


def jump():
    d = 0.22
    f = interp_curve([(0, 240), (0.13, 760), (d, 820)], d, log=True)
    w = interp_curve([(0, 0.5), (d, 0.15)], d)
    return pulse(f, w) * env_adsr(d, 0.003, 0.05, 0.6, 0.12)


def land():
    d = 0.12
    body = tri(glide(170, 55, d), steps=16) * env_exp(d, 0.05)
    nz = lp(lfsr_noise(0.06, clock=3500), 2500) * env_exp(0.06, 0.015)
    return mix(body, nz * 0.6)


def step_grass(i):
    seed(100 + i)
    clk = [7000, 9000, 11000][i]
    d = 0.06
    nz = bp(lfsr_noise(d, clock=clk), 1500, 8000) * env_exp(d, 0.012, attack=0.001)
    tick = tri(const([220, 247, 196][i], 0.03), steps=16) * env_exp(0.03, 0.008) * 0.35
    return mix(nz, tick)


def stomp():
    seed(11)
    hit = lp(lfsr_noise(0.03, clock=6000), 5000) * env_exp(0.03, 0.008)
    d = 0.14
    sq = pulse(glide(900, 130, d), 0.5) * env_adsr(d, 0.001, 0.04, 0.7, 0.04)
    pop = tri(const(nf('G5'), 0.07), steps=16) * env_exp(0.07, 0.03)
    pop2 = tri(const(nf('C6'), 0.12), steps=16) * env_exp(0.12, 0.05)
    y = np.zeros(n_(0.42))
    add_at(y, hit * 0.8, 0); add_at(y, sq * 0.7, 0.0)
    add_at(y, pop * 0.6, 0.15); add_at(y, pop2 * 0.6, 0.22)
    return y


def hit():
    seed(12)
    d = 0.55
    t = tt(d)
    f = glide(640, 160, d) * (1 + 0.09 * np.sin(2 * np.pi * 17 * t))
    tone = pulse(f, 0.25) * env_adsr(d, 0.002, 0.1, 0.6, 0.25)
    nz = lfsr_noise(0.12, clock=5000, short=True) * env_exp(0.12, 0.03)
    return mix(tone * 0.8, nz * 0.5)


def splash():
    seed(13)
    d = 0.6
    clk = glide(14000, 1800, d)
    nzz = np.zeros(n_(d))
    # chip noise with sweeping clock: piecewise
    seg = n_(0.02)
    for s in range(0, len(nzz), seg):
        nzz[s:s + seg] = lfsr_noise(0.02, clock=clk[s])[:len(nzz[s:s + seg])]
    nzz *= env_adsr(d, 0.004, 0.08, 0.35, 0.45)
    y = nzz * 0.7
    for k, (t0, f0) in enumerate([(0.12, 380), (0.2, 520), (0.29, 450), (0.37, 640), (0.46, 560)]):
        bd = 0.05
        b = tri(glide(f0, f0 * 2.3, bd), steps=16) * env_exp(bd, 0.02)
        add_at(y, b * 0.55, t0)
    return y


def run():
    print('zone 1')
    save('z1_coin', coin(), SR, -14, dict(ZM, label='Coin', group='coin', desc='Two-note square-wave chime with a tiny echo'))
    save('z1_jump', jump(), SR, -17, dict(ZM, label='Jump', group='jump', desc='Rising square-wave "bwip"'))
    save('z1_land', land(), SR, -21, dict(ZM, label='Land', group='land', desc='Stepped-triangle thump'))
    for i in range(3):
        save(f'z1_step_grass_{i+1}', step_grass(i), SR, -26, dict(ZM, label='Footsteps on grass', group='step_grass', desc='Chip-noise ticks'))
    save('z1_stomp', stomp(), SR, -15, dict(ZM, label='Thornbug stomp', group='stomp', desc='Squash sweep then a two-note pop'))
    save('z1_hit', hit(), SR, -16, dict(ZM, label='Pip gets hit', group='hit', desc='Wobbly falling square tone'))
    save('z1_splash', splash(), SR, -17, dict(ZM, label='Splash', group='splash', desc='Sweeping chip noise with bubble blips'))


if __name__ == '__main__':
    run()
