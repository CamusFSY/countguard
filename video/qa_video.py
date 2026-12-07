"""QA for the rendered video: limits (<= 5 min, <= 50 MB), loudness, clipping, a frame contact sheet, and a Whisper
transcript of the final mix compared with the narration script (is the voice intelligible over the music?).
Usage: <tts-venv>/bin/python qa_video.py out/countguard_demo_final.mp4"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image

mp4 = sys.argv[1]
D = os.path.dirname(os.path.abspath(__file__))
tmp = os.path.join(D, "out", "qa"); os.makedirs(tmp, exist_ok=True)
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", mp4], capture_output=True, text=True).stdout)
dur = float(info["format"]["duration"]); size = os.path.getsize(mp4) / 1e6
v = [s for s in info["streams"] if s["codec_type"] == "video"][0]; a = [s for s in info["streams"] if s["codec_type"] == "audio"][0]
print(f"duration {dur:.1f} s ({'OK' if dur <= 300 else 'TOO LONG'}), size {size:.1f} MB ({'OK' if size <= 50 else 'TOO BIG'}), "
      f"video {v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']}, audio {a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch")
r = subprocess.run(["ffmpeg", "-nostats", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
summ = r[r.rfind("Summary:"):]
I = re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1); LRA = re.search(r"LRA:\s+([\d.]+) LU", summ).group(1)
peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1)
print(f"loudness {I} LUFS integrated, LRA {LRA} LU, true peak {peak} dBFS")
# contact sheet: one frame every 15 s
frames = []
for t in range(5, int(dur), 15):
    p = os.path.join(tmp, f"f{t:03d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", mp4, "-frames:v", "1", "-vf", "scale=480:-1", p])
    frames.append(Image.open(p))
cols = 4; rows = (len(frames) + cols - 1) // cols
sheet = Image.new("RGB", (480 * cols, 270 * rows))
for i, im in enumerate(frames):
    sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
sheet.save(os.path.join(tmp, "contact_sheet.png")); print("contact sheet:", os.path.join(tmp, "contact_sheet.png"))
# intelligibility of the final mix
wav = os.path.join(tmp, "mix16k.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-ac", "1", "-ar", "16000", wav])
from faster_whisper import WhisperModel
x, _ = sf.read(wav, dtype="float32")
segs, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(x, beam_size=5, language="en")
hyp = " ".join(s.text.strip() for s in segs)
ref = " ".join(s["text"].replace("|", " ") for s in json.load(open(os.path.join(D, "narration", "script.json"))))
norm = lambda s: re.findall(r"[a-z]+", s.lower())
r_, h_ = norm(ref), norm(hyp)
import difflib
sm = difflib.SequenceMatcher(None, r_, h_)
match = sum(b.size for b in sm.get_matching_blocks())
print(f"final-mix transcript: {match}/{len(r_)} script words recovered in order ({100 * match / len(r_):.1f}%)")
open(os.path.join(tmp, "final_mix_transcript.txt"), "w").write(hyp)
