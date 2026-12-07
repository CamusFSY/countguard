import React from "react";
import { Audio, Sequence, interpolate, staticFile } from "remotion";
import { NARRATION, TOTAL, startOf } from "./timeline";
import { HIT } from "./sections/Opening";

const RAMP = 9;
/** 1 while narration is speaking (with short ramps), else 0. */
const speaking = (f: number) => {
  let v = 0;
  for (const n of NARRATION) {
    const a = n.from - RAMP, b = n.from + n.dur + RAMP;
    if (f >= a && f <= b) v = Math.max(v, Math.min((f - a) / RAMP, (b - f) / RAMP, 1));
  }
  return v;
};

/** Cold open: only the synthesised bed (pulse, rising tone), cut dead at the hit; silence; the theme enters with the title. */
const MUSIC_SEC = 200.04; // length of music_bright.mp3

export const AudioTrack: React.FC = () => {
  const bedLen = Math.round(HIT * 30);
  const mainFrom = startOf("title") + 30;
  // R31: the film outgrew the track by a few seconds; slow it just enough (pitch kept: Remotion uses ffmpeg atempo)
  const rate = Math.min(1, (MUSIC_SEC - 1) / ((TOTAL - mainFrom) / 30));
  return (
    <>
      <Sequence from={0} durationInFrames={bedLen} layout="none">
        <Audio src={staticFile("audio/sfx_coldbed.wav")} volume={0.7} />
      </Sequence>
      {NARRATION.map((n) => (
        <Sequence key={n.seg} from={n.from} durationInFrames={n.dur + 10} layout="none">
          <Audio src={staticFile(`audio/${n.seg}.wav`)} volume={1} />
        </Sequence>
      ))}
      <Sequence from={mainFrom} durationInFrames={TOTAL - mainFrom} layout="none">
        <Audio
          src={staticFile("audio/music_bright.mp3")}
          playbackRate={rate}
          volume={(f) => {
            const abs = f + mainFrom;
            const fade = interpolate(abs, [mainFrom, mainFrom + 60, TOTAL - 150, TOTAL - 8], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
            return fade * (0.5 - 0.3 * speaking(abs));
          }}
        />
      </Sequence>
    </>
  );
};
