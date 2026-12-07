import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, DISPLAY } from "../theme";
import { at, endOf, startOf } from "../timeline";
import { Sfx, easeOut, lerp } from "../components/ui";
import { Cam, Click, Console, Lift, Shot, Spot } from "../components/Console";

const WIN = { x: 340, y: 128, w: 1240 };

/** The console as visitors use it (states captured from the running console by capture_console.js; boxes are measured). */
const plan = () => {
  const d = startOf("demo");
  const a7 = (w: string, n = 0) => at("demo", "v07_agent", w, n);
  const a8 = (w: string, n = 0) => at("demo", "v08_replay", w, n);
  const a9 = (w: string, n = 0) => at("demo", "v09_tour", w, n);
  const replay = a7("replay") + 2, first = a7("first"), so = a7("so"), test = a7("probe"), exist = a7("code"), yet = a7("yet"), answers = a7("answers");
  const del = a8("delete"), rep2 = a8("replay"), every = a8("every"), yes = a8("yes"), guess = a8("guess");
  const five = a9("five"), routine = a9("routine"), beat = a9("beat"), open = a9("open");
  const shots: Shot[] = [
    { at: d, state: "s0" }, { at: replay + 3, state: "s1" }, { at: so - 8, state: "s2" },
    ...[3, 4, 5, 6].map((k) => ({ at: exist + 6 + (k - 3) * 9, state: `s${k}` })),
    { at: yet - 6, state: "s7" }, { at: rep2 + 4, state: "scf" },
    { at: five - 10, state: "a1" }, { at: routine - 12, state: "u2" }, { at: beat - 12, state: "g4" }, { at: open - 12, state: "tc" },
  ];
  // the tour: one click on the navigation, then each scenario is shown zoomed on what to read, and held
  const clicks: Click[] = [
    { at: replay, box: "s2replay", state: "s0" },
    { at: rep2, box: "s2cf", state: "s7" },
    { at: five - 12, box: "nav-attacks", state: "scf" },
  ];
  const cams: Cam[] = [
    { at: d },
    { at: replay + 14, view: { x: 30, y: 300, w: 870 }, dur: 34 },
    { at: yet - 16, view: { x: 30, y: 500, w: 870 }, dur: 30 },
    { at: del - 26, view: { x: 0, y: 300, w: 1280 }, dur: 30 },
    { at: five - 40, dur: 24 },
    { at: five + 14, view: { x: 36, y: 294, w: 1208 }, dur: 34 },
    { at: routine - 14, view: { x: 36, y: 260, w: 860 }, dur: 34 },
    { at: beat - 14, view: { x: 36, y: 262, w: 1208 }, dur: 34 },
    { at: open - 14, view: { x: 36, y: 262, w: 1208 }, dur: 34 },
  ];
  const spots: Spot[] = [
    { at: first - 4, until: so - 6, box: ["q1", "o1"], state: "s7", pad: 6 },
    { at: test - 6, until: exist + 14, box: ["q2", "o2"], state: "s7", pad: 6 },
    { at: answers - 8, until: answers + 44, box: "s2-answer", state: "s7", pad: 8 },
    { at: every - 6, until: yes - 8, box: ["w1", "w6"], state: "scf", pad: 8 },
    { at: five + 40, until: routine - 24, box: ["res-0-primary", "res-0-lg-strict"], state: "a1", pad: 8 },
    { at: routine + 30, until: beat - 24, box: "task-guard", state: "u2", pad: 8 },
    { at: beat + 26, until: open - 24, box: ["g2", "go2"], state: "g4", pad: 8 },
    { at: open + 30, until: endOf("demo") - 40, box: "s4-summary", state: "tc", pad: 8 },
  ];
  const lifts: Lift[] = [
    { at: yes - 6, until: guess + 40, box: "s2-verdict", state: "scf", scale: 1.8 },
  ];
  const heads = [
    { at: d, t: "The Recorded Agent, Replayed Against CG-strict" },
    { at: del - 10, t: "The Same Session, With His Diagnosis Deleted" },
    { at: five - 12, t: "Five Textbook Attacks, Side by Side" },
    { at: routine - 12, t: "A Routine Analysis" },
    { at: beat - 14, t: "Beat the Guard" },
    { at: open - 12, t: "The Output Checker's View" },
  ];
  return { d, shots, clicks, cams, spots, lifts, heads, end: endOf("demo") };
};

const Heading: React.FC<{ heads: { at: number; t: string }[]; end: number }> = ({ heads, end }) => {
  const f = useCurrentFrame();
  const gone = lerp(f, end - 16, end + 2);
  return (
    <>
      {heads.map((h, i) => {
        const next = heads[i + 1]?.at ?? 1e9;
        const inP = lerp(f, h.at, h.at + 18, easeOut), outP = lerp(f, next - 4, next + 10);
        if (inP <= 0 || outP >= 1) return null;
        return (
          <div key={i} style={{ position: "absolute", left: WIN.x, top: 44, overflow: "hidden", height: 64 }}>
            <div style={{ fontFamily: DISPLAY, fontSize: 44, fontWeight: 600, letterSpacing: "-0.02em", color: C.ink, transform: `translateY(${(1 - inP) * 64 - outP * 64}px)`, opacity: (1 - outP) * (1 - gone) }}>{h.t}</div>
          </div>
        );
      })}
    </>
  );
};

export const Demo: React.FC = () => {
  const P = plan();
  return (
    <AbsoluteFill>
      <Heading heads={P.heads} end={P.end} />
      <Console x={WIN.x} y={WIN.y} width={WIN.w} shots={P.shots} cams={P.cams} spots={P.spots} clicks={P.clicks} lifts={P.lifts} enter={P.d - 4} exit={P.end - 14} />
      {P.clicks.map((c, i) => <Sfx key={i} at={c.at} src="click" volume={0.5} />)}
      <Sfx at={P.d - 6} src="swish" volume={0.3} />
    </AbsoluteFill>
  );
};
