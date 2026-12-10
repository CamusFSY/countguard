# Rebuild the research film

The archived film runs for 3 min 52 s at 1920 × 1080 and 30 frames per second, with H.264 video and AAC stereo audio. The Remotion composition is named `CountGuard`. Its sequence timing follows the recorded narration in `public/audio`, the transcript in `narration/script.json` and the word times in `src/words.json`. The console sequence uses the recorded frames in `public/ui4`.

[Watch the original and find a chapter](../paper/video/README.md) · [Download the final film](../paper/video/countguard_demo.mp4?raw=1) · [Music, narration and font credits](MUSIC_CREDITS.md)

From this directory, use Node.js and npm with the supplied lockfile.

```sh
npm ci
npm run still -- out/preview.png --frame=4200
npm run render
```

`npm run render` writes `out/countguard.mp4`. The committed MP4 is the original mastered release. The original mix used a 4.3 dB gain, a peak limiter and two-pass loudness normalization to −16 LUFS. The prepared audio and screenshots let the composition render offline once Remotion and its browser are installed. To use an installed Chrome executable, append `-- --browser-executable=/path/to/chrome` to the render command.

To edit the narration, update `narration/script.json`, run `narration/synth.py` with the directory containing `kokoro-v1.0.onnx` and `voices-v1.0.bin`, then run `narration/align.py` for word timings and captions. These optional tools use `kokoro-onnx`, `soundfile`, NumPy and `faster-whisper`. `sfx/` contains the sound-effect generators. `qa_video.py` uses FFmpeg, FFprobe, Pillow and Whisper to check a newly mastered cut.
