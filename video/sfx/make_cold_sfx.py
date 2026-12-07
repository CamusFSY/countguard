"""Sound for the cold open, synthesised from scratch (no samples), 48 kHz stereo WAV.

    python make_cold_sfx.py [bed_seconds]   -> ../public/audio/sfx_{coldbed,clock,key,hit,withheld,released}.wav

coldbed  a low pulse that quickens and a Shepard-style rising tone; it ends abruptly (the hit cuts it)
clock    one dry mechanical tick (the clock advances one second per tick, so the ticks speed up with the clock)
key      one keystroke
hit      a low impact with a long tail, for "= 1"
withheld a muted thud for a count withheld below 10
released a soft, short tone for a released count
"""
import os
import sys
import numpy as np
import soundfile as sf

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "audio")
rng = np.random.default_rng(29)


def t(d):
    return np.arange(int(d * SR)) / SR


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s
        y[i] = s
    return y


def save(name, x, width=0.0):
    x = np.asarray(x, dtype=np.float64)
    if width:
        d = int(0.011 * SR)  # a short Haas delay for a little width
        r = np.concatenate([np.zeros(d), x[:-d]])
        st = np.stack([x * (1 - width / 2) + r * width / 2, x], axis=1)
    else:
        st = np.stack([x, x], axis=1)
    pk = np.max(np.abs(st))
    st = st / pk * 0.89 if pk > 0 else st
    sf.write(os.path.join(OUT, f"sfx_{name}.wav"), st.astype(np.float32), SR, subtype="PCM_24")
    print(name, f"{len(x) / SR:.2f}s")


def thump(d=0.42, f0=58, f1=38):
    tt = t(d)
    f = f1 + (f0 - f1) * np.exp(-tt * 18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt * 9) * (1 - np.exp(-tt * 400))


def coldbed(L):
    n = int(L * SR)
    x = np.zeros(n)
    # 1) heartbeat pulse: double thump, tempo rising from 64 to 112 bpm
    tt = 0.9
    while tt < L - 0.2:
        prog = tt / L
        bpm = 64 + 48 * prog ** 1.6
        for off, g in ((0.0, 1.0), (0.17, 0.55)):
            s = int((tt + off) * SR)
            th = thump() * g * (0.55 + 0.45 * prog)
            e = min(n, s + len(th))
            if s < n:
                x[s:e] += th[: e - s]
        tt += 60.0 / bpm
    # 2) Shepard-style rising tone: octave-spaced partials under a fixed bell over log-frequency
    tt = t(L)
    rise = 0.62 * tt / L + 0.12 * (tt / L) ** 2     # octaves climbed, slowly accelerating
    sh = np.zeros(n)
    base, n_oct = 55.0, 7
    for k in range(n_oct):
        pos = (k + rise) % n_oct                    # 0..n_oct
        f = base * 2 ** pos
        amp = np.exp(-0.5 * ((pos - n_oct / 2) / 1.25) ** 2)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sh += amp * np.sin(ph)
    sh *= (np.clip(tt / 3.0, 0, 1) ** 2) * (0.25 + 0.75 * (tt / L) ** 1.4)
    # 3) air: low-passed noise that slowly opens
    air = onepole_lp(rng.standard_normal(n), 900) * (0.15 + 0.5 * (tt / L) ** 2)
    x = 1.0 * x + 0.20 * sh + 0.10 * air
    x *= np.clip(tt / 1.2, 0, 1)                    # fade in
    fo = int(0.006 * SR)
    x[-fo:] *= np.linspace(1, 0, fo)                # cut, without a click
    return x


def clock():
    tt = t(0.07)
    click = rng.standard_normal(len(tt)) * np.exp(-tt * 260)
    body = np.sin(2 * np.pi * 2350 * tt) * np.exp(-tt * 140) * 0.6 + np.sin(2 * np.pi * 1180 * tt) * np.exp(-tt * 90) * 0.4
    hp = click - onepole_lp(click, 1500)
    return 0.6 * hp + body


def key():
    tt = t(0.09)
    n = rng.standard_normal(len(tt))
    hp = n - onepole_lp(n, 2500)
    thock = np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 70)
    return hp * np.exp(-tt * 160) * 0.7 + thock * 0.45


def hit():
    tt = t(4.2)
    f = 30 + 52 * np.exp(-tt * 7)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.15)
    noise = rng.standard_normal(len(tt))
    crack = (noise - onepole_lp(noise, 300)) * np.exp(-tt * 28)
    boom = onepole_lp(noise, 160) * np.exp(-tt * 2.2) * 4
    tail = onepole_lp(rng.standard_normal(len(tt)), 2400) * np.exp(-tt * 1.4) * 0.4
    x = 1.0 * sub + 0.35 * crack + 0.5 * boom + 0.25 * tail
    x *= 1 - np.exp(-tt * 900)
    return x


def withheld():
    tt = t(0.35)
    return np.sin(2 * np.pi * (140 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 16) + 0.15 * onepole_lp(rng.standard_normal(len(tt)), 400) * np.exp(-tt * 30)


def released():
    tt = t(0.5)
    x = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((880, 1.0), (1320, 0.45), (1760, 0.2)))
    return x * np.exp(-tt * 9) * (1 - np.exp(-tt * 600))


if __name__ == "__main__":
    L = float(sys.argv[1]) if len(sys.argv) > 1 else 18.8
    save("coldbed", coldbed(L), width=0.6)
    save("clock", clock())
    save("key", key())
    save("hit", hit(), width=0.4)
    save("withheld", withheld())
    save("released", released())
