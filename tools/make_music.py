"""Makes the background music loops in audio/ from scratch (no samples, no licences).

Needs numpy and ffmpeg. Sa = D. Every layer is a 48 s loop, so they stay together.
Each file carries 0.25 s of the loop on both sides; the app loops only the middle,
which hides the silence that MP3 adds at the ends.
"""
import subprocess, sys
from pathlib import Path
import numpy as np

SR, L, PAD = 44100, 48, 0.25
N = SR * L
SA = 146.83
rng = np.random.default_rng(108)
OUT = Path(__file__).resolve().parent.parent / 'audio'


def add(track, t, sound):
    """Add a sound at t seconds; what runs past the end continues at the start."""
    np.add.at(track, (int(t * SR) + np.arange(len(sound))) % N, sound)


def reverb(x, secs, wet, bright):
    t = np.arange(int(secs * 2.2 * SR)) / SR
    ir = np.zeros(N)
    ir[:len(t)] = rng.standard_normal(len(t)) * np.exp(-t * 6.9 / secs) * np.minimum(1, t / .02)
    f = np.fft.rfftfreq(N, 1 / SR)
    H = np.fft.rfft(ir) / (1 + (f / bright) ** 2) * (f > 90)
    y = np.fft.irfft(np.fft.rfft(x) * H, N)
    return x + wet * y * x.std() / y.std()


def pluck(freq, secs=9):
    """A tanpura string: the upper harmonics bloom after the pluck (jawari)."""
    t = np.arange(int(secs * SR)) / SR
    y = np.zeros(len(t))
    for n in range(1, 26):
        if freq * n > 5200: break
        amp = n ** -.75 * (1 + .9 * np.exp(-((n - 6) / 3.5) ** 2))
        env = (1 - np.exp(-t / (.012 + .022 * n))) * np.exp(-t / (3.6 / (1 + .09 * n)))
        for d in (-.12, .12):
            y += amp * env * np.sin(2 * np.pi * (freq * n + d * n ** .5) * t + rng.uniform(0, 6.28)) / 2
    return y * np.minimum(1, (secs - t) / 1.5)


def tanpura():
    x = np.zeros(N)
    strings = [pluck(SA * .75), pluck(SA), pluck(SA * 1.0006), pluck(SA / 2)]
    for c in range(8):
        for k, (s, g) in enumerate(zip(strings, (.8, .75, .75, 1))):
            add(x, c * 6 + k * 1.4 + rng.uniform(-.03, .03), s * g)
    return reverb(x, 1.8, .3, 2500)


def flute():
    """Slow phrases on Sa Re Ga Pa Dha with long rests between them."""
    x = np.zeros(N)
    phrases = [(1.5, [(4, 1.6), (2, .8), (0, 2.2), (2, .7), (4, 2.4)]),
               (13.5, [(4, .8), (7, 2.0), (9, 1.0), (7, 2.6), (4, 1.6)]),
               (25.5, [(7, 1.0), (9, 1.0), (12, 2.8), (9, 1.0), (7, 2.4)]),
               (37.5, [(4, 1.0), (7, 1.0), (4, 1.0), (2, 1.4), (0, 3.4)])]
    for t0, notes in phrases:
        semis = np.concatenate([np.full(int(d * SR), float(s)) for s, d in notes])
        k = int(.13 * SR); w = np.hanning(k); w /= w.sum()
        semis = np.convolve(np.pad(semis, (k // 2, k - 1 - k // 2), 'edge'), w, 'valid')
        n = len(semis); t = np.arange(n) / SR
        since = np.concatenate([np.arange(int(d * SR)) / SR for _, d in notes])
        semis += .13 * np.clip((since - .5) / .8, 0, 1) * np.sin(2 * np.pi * 4.7 * t)
        ph = 2 * np.pi * np.cumsum(2 * SA * 2 ** (semis / 12)) / SR
        tone = np.sin(ph) + .3 * np.sin(2 * ph) + .1 * np.sin(3 * ph) + .03 * np.sin(4 * ph)
        breath = np.convolve(rng.standard_normal(n), np.hanning(24) / 12, 'same') * .035
        swell = .82 + .18 * np.sin(np.pi * np.clip(since / 1.6, 0, 1))
        env = np.minimum(1, t / .35) ** 1.5 * np.minimum(1, (t[-1] - t) / .9) ** 1.5
        add(x, t0, (tone + breath) * swell * env)
    return reverb(x, 2.8, .55, 3000)


def rhythm():
    """A very soft eight-beat keherwa with manjira."""
    def ge(g):
        t = np.arange(int(.7 * SR)) / SR
        return g * np.sin(2 * np.pi * np.cumsum(78 + 26 * np.exp(-t / .06)) / SR) * np.exp(-t / .2) * np.minimum(1, t / .006)
    def na(g):
        t = np.arange(int(.5 * SR)) / SR
        y = sum(a * np.sin(2 * np.pi * 2 * SA * m * t) * np.exp(-t / d) for m, a, d in ((1, .8, .14), (2, .5, .1), (3, .2, .05)))
        return g * y * np.minimum(1, t / .003)
    def ti(g):
        t = np.arange(int(.12 * SR)) / SR
        return g * np.convolve(rng.standard_normal(len(t)), np.hanning(30) / 15, 'same') * np.exp(-t / .025) * np.minimum(1, t / .003)
    def manjira(g):
        t = np.arange(int(2.4 * SR)) / SR
        return g * sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((2093, .5, .9), (2101, .5, .8), (3340, .25, .5), (5170, .1, .3))) * np.minimum(1, t / .004)
    x = np.zeros(N)
    beats = [(ge, .9, na, .3), (ge, .45), (na, .34), (ti, .3), (na, .3), (ti, .3), (ge, .6, na, .24), (na, .3)]
    for b in range(64):
        s = beats[b % 8]
        for f, g in zip(s[::2], s[1::2]):
            add(x, b * .75 + rng.uniform(0, .012), f(g * rng.uniform(.88, 1)))
        if b % 4 == 0: add(x, b * .75, manjira(.11 if b % 8 == 0 else .06))
    return reverb(x, 1.4, .22, 4000)


def save(name, x, rms_db):
    x = x - x.mean()
    x *= 10 ** (rms_db / 20) / x.std()
    assert abs(x).max() < .9, name
    p = int(PAD * SR)
    y = np.concatenate([x[-p:], x, x[:p]]).astype('<f4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                    '-b:a', '80k', str(OUT / f'{name}.mp3')], input=y.tobytes(), check=True)
    print(f'{name}: rms {rms_db} dB, peak {20*np.log10(abs(x).max()):.1f} dB')


save('tanpura', tanpura(), -23)
save('flute', flute(), -24)
save('rhythm', rhythm(), -27)
