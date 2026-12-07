"""Synthesize every sound effect of the video from scratch (no third-party samples), 48 kHz stereo WAV.

    python make_sfx.py   -> ../public/audio/sfx_*.wav
"""
import os
import numpy as np
import soundfile as sf

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "audio")
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(d * SR)) / SR


def env(n, a, r, curve=4.0):
    """attack seconds a, then exponential-ish release to the end."""
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na) ** 2
    rel = np.linspace(0, 1, n - na)
    e[na:] = np.exp(-curve * rel) * (1 - rel)
    return e


def svf_bandpass(x, fc, q=2.0):
    """time-varying state-variable band-pass; fc may be an array (Hz)."""
    fc = np.broadcast_to(fc, x.shape)
    low = band = 0.0
    y = np.empty_like(x)
    damp = 1.0 / q
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(fc[i], SR / 6) / SR)
        high = x[i] - low - damp * band
        band += f * high
        low += f * band
        y[i] = band
    return y


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s
        y[i] = s
    return y


def reverb(x, secs=1.4, mix=0.22, tone=5000):
    """convolution with a decaying, low-passed, decorrelated noise tail; returns stereo."""
    n = int(secs * SR)
    outs = []
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-6.0 * np.arange(n) / n)
        ir = lowpass(ir, tone)
        ir /= np.sqrt((ir ** 2).sum())
        wet = np.convolve(x, ir)
        wet = np.pad(wet, (0, len(x) + n - len(wet)))
        dry = np.concatenate([x, np.zeros(n)])
        outs.append((1 - mix) * dry + mix * wet * 0.6)
    return np.stack(outs, 1)


def stereo(x, pan=0.0):
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l * 1.414, x * r * 1.414], 1)


def save(name, y, peak=0.8):
    if y.ndim == 1:
        y = stereo(y)
    fade = int(0.01 * SR)
    y[-fade:] *= np.linspace(1, 0, fade)[:, None]
    y = peak * y / (np.abs(y).max() + 1e-9)
    sf.write(os.path.join(OUT, f"sfx_{name}.wav"), y.astype(np.float32), SR)
    print(name, round(len(y) / SR, 2), "s")


def whoosh(d=0.75, f0=250, f1=3200, peak=0.7):
    n = int(d * SR)
    x = rng.standard_normal(n)
    pos = np.linspace(0, 1, n)
    fc = f0 * (f1 / f0) ** (np.sin(np.pi * pos / 2) ** 2)
    y = svf_bandpass(x, fc, q=1.6)
    shape = np.sin(np.pi * pos) ** 1.6
    y *= shape
    pan = np.linspace(-0.7, 0.7, n)
    st = np.stack([y * np.cos((pan + 1) * np.pi / 4), y * np.sin((pan + 1) * np.pi / 4)], 1)
    return st, peak


def main():
    os.makedirs(OUT, exist_ok=True)
    y, p = whoosh(); save("whoosh", y, p)
    y, p = whoosh(0.45, 400, 2600); save("whoosh_short", y, 0.5)

    # deep cinematic impact for the title
    tt = t(2.6)
    f = 58 * np.exp(-tt * 1.2) + 34
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.2)
    burst = lowpass(rng.standard_normal(len(tt)), 900) * np.exp(-tt * 9)
    save("impact", reverb(boom + 0.5 * burst, 2.2, 0.3, 3000), 0.9)

    # riser into the title
    tt = t(2.4)
    pos = tt / tt[-1]
    nz = svf_bandpass(rng.standard_normal(len(tt)), 300 * (12 ** pos), q=3.0) * pos ** 2.2
    sweep = np.sin(2 * np.pi * np.cumsum(180 * (6 ** pos)) / SR) * 0.25 * pos ** 3
    save("riser", reverb(nz + sweep, 0.8, 0.2), 0.55)

    # soft UI tick
    tt = t(0.06)
    tick = np.sin(2 * np.pi * 2900 * tt) * np.exp(-tt * 140) + 0.3 * rng.standard_normal(len(tt)) * np.exp(-tt * 400)
    save("tick", stereo(tick), 0.35)

    # appear "pop"
    tt = t(0.16)
    pop = np.sin(2 * np.pi * np.cumsum(np.linspace(520, 820, len(tt))) / SR) * env(len(tt), 0.004, 0.15, 6)
    save("pop", reverb(pop, 0.5, 0.15), 0.4)

    # blocked: two low muted tones and a thump
    parts = []
    for fq in (233.1, 196.0):
        tt = t(0.14)
        tone = np.tanh(2.2 * np.sin(2 * np.pi * fq * tt)) * env(len(tt), 0.003, 0.14, 5)
        parts.append(lowpass(tone, 1800))
        parts.append(np.zeros(int(0.025 * SR)))
    tt = t(0.25)
    thump = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-tt * 10) + 45) / SR) * np.exp(-tt * 14)
    blk = np.concatenate(parts)
    blk[: len(thump)] += 0.8 * thump
    save("block", reverb(blk, 0.6, 0.15), 0.55)

    # leak / alarm hit (for the cold open's "he has the disease")
    tt = t(1.8)
    cluster = sum(np.sin(2 * np.pi * fq * tt + rng.uniform(0, 6)) for fq in (110, 116.5, 220, 233.1, 329.6))
    hit = cluster * np.exp(-tt * 2.5) + 0.6 * np.sin(2 * np.pi * np.cumsum(70 * np.exp(-tt * 3) + 40) / SR) * np.exp(-tt * 4)
    save("leak", reverb(lowpass(hit, 2500), 1.8, 0.35, 2500), 0.75)

    # success chime (bell partials)
    tt = t(1.6)
    bell = sum(a * np.sin(2 * np.pi * 1046.5 * m * tt) * np.exp(-tt * d) for a, m, d in
               ((1, 1, 3.5), (0.5, 2.0, 5), (0.35, 2.76, 6), (0.2, 5.4, 9)))
    save("chime", reverb(bell * env(len(tt), 0.002, 1.6, 1.0), 1.5, 0.3), 0.45)

    # gentle shimmer for the logo
    tt = t(2.2)
    sh = sum(np.sin(2 * np.pi * fq * tt) for fq in (1568, 2093, 2637, 3136)) * np.sin(np.pi * tt / tt[-1]) ** 2
    save("shimmer", reverb(sh * 0.3, 1.8, 0.45), 0.3)

    # mouse click: press and release transients
    tt = t(0.12)
    press = np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 420) + 0.5 * rng.standard_normal(len(tt)) * np.exp(-tt * 900)
    rel = np.zeros_like(tt); i0 = int(0.045 * SR)
    rel[i0:] = (np.sin(2 * np.pi * 3300 * tt[: len(tt) - i0]) * np.exp(-tt[: len(tt) - i0] * 520)) * 0.6
    save("click", stereo(lowpass(press + rel, 7000)), 0.4)

    # soft airy swish for transitions
    y, p = whoosh(0.6, 900, 5200); save("swish", y, 0.35)

    # typing: a burst of soft key clicks with human timing (1.2 s)
    n = int(1.2 * SR)
    y = np.zeros(n)
    pos = 0.0
    while pos < 1.15:
        i = int(pos * SR)
        tt = t(0.03)
        k = svf_bandpass(rng.standard_normal(len(tt)), 3200 + rng.uniform(-600, 600), q=4) * np.exp(-tt * 260)
        y[i:i + len(k)] += k[: n - i] * rng.uniform(0.6, 1.0)
        pos += rng.uniform(0.045, 0.11)
    save("typing", stereo(y), 0.25)


if __name__ == "__main__":
    main()
