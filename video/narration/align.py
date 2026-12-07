"""Word timestamps for every narration clip (Whisper), used to sync visual beats and burn-in subtitles.
Writes ../src/words.json {segment: [{w, s, e}]} and ../src/captions.json {segment: [{text, s, e}]}."""
import json, os, re
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
D = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(D, "..", "public", "audio")
FIX = [(r"\b[Cc]ount ?[Gg]uard\b", "CountGuard"), (r"\b[Dd]eep ?-?[Ss]eek\b", "DeepSeek"), (r"\bLLM\b", "LLM"), (r"\bLineage Guard\b", "LineageGuard"), (r"\blineage guard\b", "LineageGuard"), (r"Lineage Based Disclosure Control for LLM Data Agents",
       "Lineage-based disclosure control for LLM data agents"), (r"\bmodel context protocol\b", "Model Context Protocol"),
       (r"\beveryone is blocked\b", "every one is blocked"), (r"\bK\b", "k"), (r"\banalyzed\b", "analysed"), (r"(\d) \.(\d)", r"\1.\2"), (r"\bGPT 5\.4\b", "GPT-5.4"), (r"(\d) %", r"\1%")]

import difflib, math
SHOW = [("zero point nine six", "0.96"), ("zero point four nine", "0.49"), ("a hundred and forty", "140"), ("six hundred", "600"),
        ("sixty-nine percent", "69%"), ("Thirty-two seconds", "32 seconds"), ("below ten", "below 10"), ("fewer than ten", "fewer than 10")]
_n = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())


BEFORE = set("for and so with that of to in on but or under over against".split())


def script_captions(text, ws, width=64):
    toks = text.split()
    keep = set()                             # no line break inside a phrase that SHOW rewrites (e.g. "a hundred and forty")
    low = [t.lower().strip(",.:;") for t in toks]
    for x, _ in SHOW:
        xs = x.lower().split()
        for k in range(len(toks) - len(xs) + 1):
            if low[k:k + len(xs)] == xs:
                keep.update(range(k + 1, k + len(xs)))
    a, b = [_n(t) for t in toks], [_n(w["w"]) for w in ws]
    tim = [None] * len(toks)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            tim[blk.a + k] = (ws[blk.b + k]["s"], ws[blk.b + k]["e"])
    t0, t1 = ws[0]["s"], ws[-1]["e"]
    i = 0
    while i < len(toks):                     # interpolate unmatched runs between their neighbours, by length
        if tim[i] is not None:
            i += 1; continue
        j = i
        while j < len(toks) and tim[j] is None:
            j += 1
        lo = tim[i - 1][1] if i > 0 else t0
        hi = tim[j][0] if j < len(toks) else t1
        tot = sum(len(t) for t in toks[i:j]) or 1
        c = lo
        for k in range(i, j):
            d = (hi - lo) * len(toks[k]) / tot
            tim[k] = (round(c, 3), round(c + d, 3)); c += d
        i = j
    # sentences, then balanced lines of at most `width` characters, preferring breaks after commas and colons
    sents, cur = [], []
    for k, t in enumerate(toks):
        cur.append(k)
        if re.search(r"[.?!]$", t):
            sents.append(cur); cur = []
    if cur:
        sents.append(cur)
    out = []
    for sn in sents:
        L = len(" ".join(toks[k] for k in sn))
        parts = max(1, math.ceil(L / width))
        best, cuts = None, []
        if parts > 1:
            import itertools
            for cs in itertools.combinations([c for c in range(1, len(sn)) if sn[c] not in keep], parts - 1):
                segs = [sn[x:y] for x, y in zip((0,) + cs, cs + (len(sn),))]
                lens = [len(" ".join(toks[k] for k in g)) for g in segs]
                if max(lens) > width + 6:
                    continue
                cost = (sum((l - L / parts) ** 2 for l in lens) - sum(900 for g in segs[:-1] if re.search(r"[,:;]$", toks[g[-1]]))
                        - sum(350 for g in segs[1:] if low[g[0]] in BEFORE))
                if best is None or cost < best:
                    best, cuts = cost, segs
        for g in (cuts or [sn]):
            t = " ".join(toks[k] for k in g)
            for x, y in SHOW:
                t = t.replace(x, y)
            out.append(dict(text=t, s=tim[g[0]][0], e=tim[g[-1]][1]))
    return out

model = WhisperModel("small.en", device="cpu", compute_type="int8")
words, caps = {}, {}
for seg in json.load(open(os.path.join(D, "script.json"))):
    x, sr = sf.read(os.path.join(A, seg["id"] + ".wav"), dtype="float32")
    x16 = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32)
    segs, _ = model.transcribe(x16, beam_size=5, language="en", word_timestamps=True)
    ws = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for s in segs for w in s.words if w.word.strip(" .")]
    for i in range(len(ws) - 1, 0, -1):       # Whisper splits "dataset"; merge so the caption keeps the script's word
        if ws[i - 1]["w"].lower() == "data" and ws[i]["w"].lower().startswith("set"):
            ws[i - 1] = dict(w=ws[i - 1]["w"] + ws[i]["w"], s=ws[i - 1]["s"], e=ws[i]["e"]); del ws[i]
    words[seg["id"]] = ws
    # R29: captions show the script's own words (Whisper mishears homophones, e.g. "passed" as "past"); Whisper only
    # supplies the timing. Script tokens are matched to Whisper words; unmatched runs are timed by interpolation.
    out = script_captions(" ".join(seg["text"].replace("|", " ").split()), ws)
    caps[seg["id"]] = out
    print(seg["id"], len(ws), "words,", len(out), "captions")
json.dump(words, open(os.path.join(D, "..", "src", "words.json"), "w"), indent=0)
json.dump(caps, open(os.path.join(D, "..", "src", "captions.json"), "w"), indent=1)
