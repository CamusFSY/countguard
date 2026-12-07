"""Synthesize the narration locally with Kokoro (af_heart). No text leaves this machine.
R30: slower (speed 0.9) and with a pause at every "|" in the script, so each sentence lands before the next.
Usage: <tts-venv>/bin/python synth.py <kokoro-model-dir> [segment-id ...]   (only the listed segments are re-synthesized)"""
import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "..", "public", "audio")
m = sys.argv[1]
k = Kokoro(os.path.join(m, "kokoro-v1.0.onnx"), os.path.join(m, "voices-v1.0.bin"))
only = set(sys.argv[2:])
SPEED, PAUSE = 0.87, 0.8                            # Kokoro speed; seconds of silence at each "|"
dpath = os.path.join(D, "..", "src", "narration_durations.json")
durs = json.load(open(dpath)) if only and os.path.exists(dpath) else {}
for seg in json.load(open(os.path.join(D, "script.json"))):
    if only and seg["id"] not in only:
        continue
    parts = []
    for i, chunk in enumerate(c.strip() for c in seg["text"].split("|")):
        y, sr = k.create(chunk, voice="af_heart", speed=SPEED, lang="en-us")
        y = np.asarray(y, dtype=np.float32)
        nz = np.flatnonzero(np.abs(y) > 0.01)      # trim each chunk's leading/trailing silence
        y = y[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.08 * sr)]
        if i:
            parts.append(np.zeros(int(PAUSE * sr), np.float32))
        parts.append(y)
    x = np.concatenate(parts)
    x = 0.89 * x / np.abs(x).max()                 # normalise to -1 dBFS peak
    sf.write(os.path.join(OUT, seg["id"] + ".wav"), x, sr)
    durs[seg["id"]] = round(len(x) / sr, 3)
    print(seg["id"], durs[seg["id"]])
json.dump(durs, open(dpath, "w"), indent=1)
print("total", round(sum(durs.values()), 1))
