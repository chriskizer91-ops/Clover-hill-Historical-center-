"""Zone 2 - PS1 Creek: 'sampled' sounds at 22 kHz, PS1 ADPCM crunch, SPU-style reverb."""
from lib import *
from out import save

ZM = dict(zone=2)
S2 = PS1_SR


def ps1(x, wet=0.3, size=1.0):
    """Render path: 44.1k 'recording' -> 22 kHz ADPCM sample -> SPU reverb (stereo)."""
    y = ps1_sample(x)
    return ps1_reverb(y, wet=wet, size=size)


def grains(dur, count, lo, hi, glen=(0.002, 0.008), shape=None, sr=SR):
    y = np.zeros(n_(dur, sr))
    for _ in range(count):
        g = rng.uniform(*glen)
        c = rng.uniform(lo, hi)
        x = bp(white(g + 0.004, sr), c / 1.4, min(c * 1.4, sr * 0.45), sr=sr) * env_exp(g + 0.004, g / 2, sr, attack=0.0005)
        t0 = rng.uniform(0, dur - g) if shape is None else shape()
        add_at(y, x * rng.uniform(0.3, 1.0), t0, sr)
    return y


def coin():
    seed(21)
    def ting(f, d):
        ratios = [1, 2.005, 3.01, 4.17, 5.43]
        dec = [0.5, 0.3, 0.18, 0.1, 0.06]
        amp = [1, 0.5, 0.3, 0.25, 0.15]
        y = modal([f * r for r in ratios], dec, amp, d)
        return y * env_adsr(d, 0.001, 0, 1, 0.08)
    y = np.zeros(n_(0.9))
    add_at(y, ting(nf('E6'), 0.5) * 0.8, 0)
    add_at(y, ting(nf('B6'), 0.8), 0.075)
    return ps1(y, wet=0.42, size=1.1)


def jump():
    seed(22)
    d = 0.26
    nz = sweep_fast(white(d), glide(500, 2600, d), 'band') * env_adsr(d, 0.04, 0.08, 0.5, 0.12)
    push = lp(white(0.05), 400) * env_exp(0.05, 0.01) * 1.5
    push += sine(glide(130, 70, 0.05)) * env_exp(0.05, 0.015) * 0.7
    y = mix(nz * 1.2, fit(push, n_(d)))
    return ps1(y, wet=0.2)


def land():
    seed(23)
    d = 0.25
    th = lp(white(d), 300, order=4) * env_exp(d, 0.03) * 1.5
    th += sine(glide(95, 45, d)) * env_exp(d, 0.05)
    cr = grains(0.06, 14, 1500, 6000) * 0.5
    return ps1(mix(th, cr), wet=0.18)


def step_grass(i):
    seed(230 + i)
    d = 0.11
    cr = grains(0.07, 10 + 3 * i, 1800, 7000)
    th = lp(white(0.04), 250) * env_exp(0.04, 0.012) * 0.8
    return ps1(mix(cr, th), wet=0.12)


def step_wood(i):
    seed(240 + i)
    s = [1.0, 0.92, 1.08][i]
    d = 0.25
    imp = white(0.004) * np.linspace(1, 0, n_(0.004))
    ex = np.zeros(n_(d)); ex[:len(imp)] = imp
    fr = [s * f for f in (185, 420, 770, 1260, 2150)]
    body = modal(fr, [0.08, 0.05, 0.03, 0.02, 0.012], [1, 0.7, 0.5, 0.35, 0.2], d)
    body *= env_exp(d, 0.08, attack=0.0008)
    th = lp(white(0.05), 500) * env_exp(0.05, 0.01)
    y = mix(body * 0.7, th * 0.6, ex * 0.25)
    return ps1(y, wet=0.16)


def step_stone(i):
    seed(250 + i)
    d = 0.14
    clk = hp(white(0.006), 1500) * env_exp(0.006, 0.0015, attack=0.0003)
    s = [1.0, 1.1, 0.9][i]
    ring = modal([1850 * s, 2950 * s, 4400 * s], [0.012, 0.009, 0.006], [1, 0.6, 0.4], d) * 0.5
    grit = grains(0.05, 8, 2500, 8000, glen=(0.001, 0.003)) * 0.5
    th = lp(white(0.03), 400) * env_exp(0.03, 0.008) * 0.6
    y = mix(fit(clk, n_(d)), ring, grit, th)
    return ps1(y, wet=0.3, size=1.2)  # grotto: wetter


def stomp():
    seed(26)
    d = 0.45
    y = np.zeros(n_(d))
    for k in range(3):
        add_at(y, bp(white(0.012), 900, 5000) * env_exp(0.012, 0.003) * (1 - 0.2 * k), 0.006 * k)
    bw = sine(glide(520, 110, 0.18)) * env_adsr(0.18, 0.002, 0.05, 0.6, 0.06)
    bw += 0.3 * saw(glide(520, 110, 0.18)) * env_exp(0.18, 0.05)
    add_at(y, lp(bw, 2500) * 0.8, 0.01)
    squish = sweep_fast(white(0.2), glide(1800, 500, 0.2), 'band') * env_exp(0.2, 0.06)
    add_at(y, squish * 0.6, 0.02)
    return ps1(y, wet=0.28)


def hit():
    seed(27)
    d = 0.5
    punch = lp(white(0.1), 900) * env_exp(0.1, 0.02) * 1.3 + sine(glide(120, 50, 0.1)) * env_exp(0.1, 0.03)
    f = glide(1.0, 0.78, d)
    stab = sum(saw(nf(n) * f * (1 + dt)) for n in ('A4', 'D#5') for dt in (-0.004, 0.004))
    stab = lp(stab, 3200) * env_adsr(d, 0.004, 0.12, 0.35, 0.25) * 0.25
    y = mix(fit(punch, n_(d)), stab)
    return ps1(y, wet=0.3)


def splash():
    seed(28)
    d = 0.9
    body = sweep_fast(white(d), glide(7000, 900, d), 'low') * env_adsr(d, 0.008, 0.12, 0.35, 0.6)
    y = body * 0.9
    for _ in range(26):
        b = bubble(rng.uniform(1.5, 6), amp=rng.uniform(0.15, 0.45))
        add_at(y, b, rng.uniform(0.03, 0.55))
    slap = hp(white(0.01), 800) * env_exp(0.01, 0.003)
    add_at(y, slap * 0.8, 0)
    return ps1(y, wet=0.3)


def run():
    print('zone 2')
    save('z2_coin', coin(), S2, -14, dict(ZM, label='Coin', group='coin', desc='Two-note crystal "ting" sample in big PS1 reverb'))
    save('z2_jump', jump(), S2, -18, dict(ZM, label='Jump', group='jump', desc='Sampled whoosh with a foot push'))
    save('z2_land', land(), S2, -21, dict(ZM, label='Land', group='land', desc='Dull thud with a grass crunch'))
    for i in range(3):
        save(f'z2_step_grass_{i+1}', step_grass(i), S2, -26, dict(ZM, label='Footsteps on grass', group='step_grass', desc='Crunchy grass sample'))
    for i in range(3):
        save(f'z2_step_wood_{i+1}', step_wood(i), S2, -25, dict(ZM, label='Footsteps on the wooden bridge', group='step_wood', desc='Hollow plank knock'))
    for i in range(3):
        save(f'z2_step_stone_{i+1}', step_stone(i), S2, -26, dict(ZM, label='Footsteps on stone (grotto)', group='step_stone', desc='Hard click with cave reverb'))
    save('z2_stomp', stomp(), S2, -15, dict(ZM, label='Thornbug stomp', group='stomp', desc='Crunch and a squishy "bwomp"'))
    save('z2_hit', hit(), S2, -16, dict(ZM, label='Pip gets hit', group='hit', desc='Punch plus a falling synth stab'))
    save('z2_splash', splash(), S2, -17, dict(ZM, label='Splash', group='splash', desc='Sampled splash and bubbles in reverb'))


if __name__ == '__main__':
    run()
