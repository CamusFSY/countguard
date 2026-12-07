import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { CAPTIONS, TOTAL, endOf, startOf } from "./timeline";
import { C, FONT } from "./theme";
import { CaptionBar, lerp } from "./components/ui";
import { AudioTrack } from "./AudioTrack";
import { Opening } from "./sections/Opening";
import { Mechanism } from "./sections/Mechanism";
import { Demo } from "./sections/Demo";
import { Closing } from "./sections/Closing";

/** A section is mounted only while visible and cross-fades with its neighbours. */
const Section: React.FC<{ from: number; to: number; fadeIn?: number; fadeOut?: number; children: React.ReactNode }> = ({ from, to, fadeIn = 0, fadeOut = 0, children }) => {
  const f = useCurrentFrame();
  if (f < from || f > to) return null;
  const o = (fadeIn ? lerp(f, from, from + fadeIn) : 1) * (fadeOut ? 1 - lerp(f, to - fadeOut, to) : 1);
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

/** R30: where the viewer is. Four chapters, a quiet label and four short bars in the top-right corner. */
const CHAPTERS = [
  { id: "problem", t: "The Problem" },
  { id: "mech", t: "How CountGuard Works" },
  { id: "demo", t: "At the Booth" },
  { id: "results", t: "The Evidence" },
];
const Chapter: React.FC = () => {
  const f = useCurrentFrame();
  const starts = CHAPTERS.map((c) => startOf(c.id));
  const show = lerp(f, starts[0] + 6, starts[0] + 24) * (1 - lerp(f, startOf("outro") - 20, startOf("outro")));
  if (show <= 0) return null;
  const k = starts.reduce((i, s, j) => (f >= s - 8 ? j : i), 0);
  return (
    <div style={{ position: "absolute", right: 96, top: 50, display: "flex", alignItems: "center", gap: 18, opacity: show }}>
      <div style={{ position: "relative", height: 26, width: 300 }}>
        {CHAPTERS.map((c, j) => {
          const o = lerp(f, starts[j] - 8, starts[j] + 8) * (j + 1 < CHAPTERS.length ? 1 - lerp(f, starts[j + 1] - 8, starts[j + 1] + 4) : 1);
          if (o <= 0) return null;
          return <div key={c.id} style={{ position: "absolute", right: 0, top: 0, whiteSpace: "nowrap", fontFamily: FONT, fontWeight: 600, fontSize: 20, color: C.ink2, opacity: o, transform: `translateY(${(1 - o) * 6}px)` }}>{c.t}</div>;
        })}
      </div>
      <div style={{ display: "flex", gap: 6 }}>
        {CHAPTERS.map((c, j) => {
          const fill = lerp(f, starts[j] - 8, starts[j] + 10);
          return (
            <div key={c.id} style={{ width: 30, height: 4, borderRadius: 2, background: C.rule, overflow: "hidden" }}>
              <div style={{ width: `${100 * fill}%`, height: "100%", background: j === k ? C.ink : C.ink3 }} />
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const Video: React.FC = () => {
  const pr = startOf("problem"), dm = startOf("demo"), res = startOf("results");
  return (
    <AbsoluteFill style={{ background: C.paper, fontFamily: FONT }}>
      <Section from={0} to={pr + 6} fadeOut={18}><Opening /></Section>
      <Section from={pr - 10} to={endOf("mech") + 12} fadeIn={16} fadeOut={22}><Mechanism /></Section>
      <Section from={dm - 12} to={endOf("demo") + 12} fadeOut={22}><Demo /></Section>
      <Section from={res - 14} to={TOTAL} fadeIn={22}><Closing /></Section>
      <Chapter />
      <CaptionBar items={CAPTIONS} />
      <AudioTrack />
    </AbsoluteFill>
  );
};
