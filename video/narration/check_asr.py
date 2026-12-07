"""QA: transcribe each narration clip with Whisper and report word error rate against the script."""
import json, os, re, sys
from faster_whisper import WhisperModel
D = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(D, "..", "public", "audio")
model = WhisperModel("small.en", device="cpu", compute_type="int8")
def norm(s):
    s = s.lower().replace("-", " ")
    return re.findall(r"[a-z0-9']+", s)
def wer(r, h):
    d = [[0] * (len(h) + 1) for _ in range(len(r) + 1)]
    for i in range(len(r) + 1): d[i][0] = i
    for j in range(len(h) + 1): d[0][j] = j
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (r[i-1] != h[j-1]))
    return d[-1][-1] / max(1, len(r))
for seg in json.load(open(os.path.join(D, "script.json"))):
    import numpy as np, soundfile as sf
    x, sr = sf.read(os.path.join(A, seg["id"] + ".wav"), dtype="float32")
    x16 = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32)
    segs, _ = model.transcribe(x16, beam_size=5, language="en")
    hyp = " ".join(s.text.strip() for s in segs)
    print(f"{seg['id']:12s} WER {wer(norm(seg['text'].replace('|', ' ')), norm(hyp)):.2f} | {hyp}")
