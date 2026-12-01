"""Contact sheets (waveform + spectrogram) and click/seam/clip checks."""
import sys, os, glob, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
WAV = os.path.join(HERE, 'wav'); CHK = os.path.join(HERE, 'check')


def load(p):
    sr, x = wavfile.read(p)
    x = x.astype(float) / 32768
    return sr, x


def metrics(x, sr, loop):
    m = x if x.ndim == 1 else x.mean(1)
    start, end = abs(m[0]), abs(m[-1])
    pk = np.max(np.abs(x))
    # click detector: high-passed signal spikes vs local RMS
    h = signal.sosfilt(signal.butter(2, min(0.99, 9000 / (sr / 2)), 'high', output='sos'), m)
    seam = None
    if loop:
        # seam jump compared with typical sample-to-sample step
        d = np.abs(np.diff(m))
        seam = abs(m[0] - m[-1]) / (np.percentile(d, 99) + 1e-9)
    return dict(start=start, end=end, peak_db=20 * np.log10(pk + 1e-9), seam=seam,
                hf_spike=float(np.max(np.abs(h)) / (np.sqrt(np.mean(h ** 2)) + 1e-9)))


def sheet(pattern, outname):
    reg = json.load(open(os.path.join(HERE, 'registry.json')))
    files = sorted(glob.glob(os.path.join(WAV, pattern + '.wav')))
    if not files:
        print('no files'); return
    n = len(files)
    fig, axes = plt.subplots(n, 2, figsize=(12, 1.25 * n + 0.5), squeeze=False,
                             gridspec_kw=dict(width_ratios=[1, 1.4]))
    for i, p in enumerate(files):
        sid = os.path.basename(p)[:-4]
        sr, x = load(p)
        m = x if x.ndim == 1 else x.mean(1)
        loop = reg.get(sid, {}).get('loop', False)
        if loop:  # show seam: end then start
            k = min(len(m) // 2, int(0.05 * sr))
            seamv = np.concatenate([m[-k:], m[:k]])
        mt = metrics(x, sr, loop)
        ax = axes[i][0]
        t = np.arange(len(m)) / sr
        ax.plot(t, m, lw=0.4, color='k')
        ax.set_ylim(-1, 1); ax.set_xlim(0, t[-1])
        lab = f"{sid}  {len(m)/sr:.2f}s pk{mt['peak_db']:.1f}dB s{mt['start']:.3f} e{mt['end']:.3f}"
        if loop: lab += f" seam{mt['seam']:.2f}"
        ax.set_title(lab, fontsize=7, loc='left'); ax.tick_params(labelsize=5)
        ax = axes[i][1]
        f, tt_, S = signal.spectrogram(m, sr, nperseg=512 if sr > 30000 else 256, noverlap=384 if sr > 30000 else 192)
        ax.pcolormesh(tt_, f / 1000, 10 * np.log10(S + 1e-12), vmin=-120, vmax=-30, shading='auto', cmap='magma')
        ax.set_ylim(0, sr / 2000); ax.tick_params(labelsize=5)
    plt.tight_layout()
    out = os.path.join(CHK, outname + '.png')
    plt.savefig(out, dpi=80); plt.close()
    print(out)


def report():
    reg = json.load(open(os.path.join(HERE, 'registry.json')))
    for p in sorted(glob.glob(os.path.join(WAV, '*.wav'))):
        sid = os.path.basename(p)[:-4]
        sr, x = load(p)
        mt = metrics(x, sr, reg.get(sid, {}).get('loop', False))
        flag = []
        if mt['peak_db'] > -0.5: flag.append('CLIP?')
        if not reg.get(sid, {}).get('loop') and (mt['start'] > 0.01 or mt['end'] > 0.01): flag.append('EDGE')
        if mt['seam'] is not None and mt['seam'] > 1.5: flag.append('SEAM')
        print(f"{sid:34s} pk {mt['peak_db']:6.1f}  s {mt['start']:.3f} e {mt['end']:.3f} seam {mt['seam'] if mt['seam'] is None else round(mt['seam'],2)} {' '.join(flag)}")


if __name__ == '__main__':
    if sys.argv[1] == 'report':
        report()
    else:
        sheet(sys.argv[1], sys.argv[2])
