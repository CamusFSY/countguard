import React from "react";
import { AbsoluteFill, Audio, Easing, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT } from "../theme";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const easeOut = Easing.bezier(0.22, 1, 0.36, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

/** 0 -> 1 spring from frame `at`. */
export const useIn = (at: number, damping = 22, stiffness = 110) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: f - at, fps, config: { damping, mass: 0.8, stiffness } });
};
/** eased 0 -> 1 between frames a and b. */
export const useLerp = (a: number, b: number, e = easeOut) => interpolate(useCurrentFrame(), [a, b], [0, 1], { ...clamp, easing: e });
export const lerp = (f: number, a: number, b: number, e = easeOut) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });

/** Text that rises out of a mask (one orchestrated entrance; no fade-slide on everything). */
export const Rise: React.FC<{ at: number; children: React.ReactNode; style?: React.CSSProperties; dur?: number }> = ({ at, children, style, dur = 22 }) => {
  const p = useLerp(at, at + dur);
  return (
    <div style={{ overflow: "hidden", ...style }}>
      <div style={{ transform: `translateY(${(1 - p) * 105}%)` }}>{children}</div>
    </div>
  );
};

/** Plain opacity entrance. */
export const Appear: React.FC<{ at: number; children: React.ReactNode; style?: React.CSSProperties; dur?: number; until?: number }> = ({ at, children, style, dur = 14, until }) => {
  const f = useCurrentFrame();
  const o = lerp(f, at, at + dur) * (until ? 1 - lerp(f, until, until + 12) : 1);
  return <div style={{ opacity: o, ...style }}>{children}</div>;
};

/** The stop glyph of the logo: a record that ends at the boundary. p draws it. */
export const Stop: React.FC<{ size?: number; p?: number; color?: string }> = ({ size = 40, p = 1, color = C.guard }) => {
  const w = size * 1.5;
  return (
    <svg width={w} height={size} viewBox="0 0 30 20" style={{ overflow: "visible", display: "inline-block", verticalAlign: "middle" }}>
      <line x1={2} y1={10} x2={2 + 19 * Math.min(1, p * 1.4)} y2={10} stroke={color} strokeWidth={2.6} strokeLinecap="round" />
      <line x1={26} y1={10 - 8 * lerp(p, 0.55, 1)} x2={26} y2={10 + 8 * lerp(p, 0.55, 1)} stroke={color} strokeWidth={3.2} strokeLinecap="round" />
    </svg>
  );
};

export const Check: React.FC<{ size?: number; p?: number; color?: string }> = ({ size = 30, p = 1, color = C.release }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{ display: "inline-block", verticalAlign: "middle" }}>
    <path d="M5.2 12.6l4.3 4.3 9.3-9.6" fill="none" stroke={color} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
  </svg>
);

/* R30 icon set: one 24-unit grid, round caps and joins, strokes of 1.75-2.6 units, so every glyph has the same weight. */

/** A person: round head, shoulders of the same width as the head's halo. */
export const Person: React.FC<{ size: number; color?: string; filled?: boolean; style?: React.CSSProperties; stroke?: number }> = ({ size, color = C.ink, filled = true, style, stroke = 1.6 }) => (
  <svg width={size} height={size * 1.25} viewBox="0 0 20 25" style={{ overflow: "visible", ...style }}>
    <circle cx="10" cy="6.4" r="4.5" fill={filled ? color : "white"} stroke={filled ? "none" : color} strokeWidth={stroke} />
    <path d="M2.2 24c0-5.7 3.4-9.3 7.8-9.3s7.8 3.6 7.8 9.3z" fill={filled ? color : "white"} stroke={filled ? "none" : color} strokeWidth={stroke} strokeLinejoin="round" />
  </svg>
);

/** The AI agent: a dark tile with a four-point spark. */
export const AgentIcon: React.FC<{ size?: number }> = ({ size = 40 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{ display: "block", flex: "none" }}>
    <rect x="0.5" y="0.5" width="23" height="23" rx="6.5" fill={C.ink} />
    <path d="M12 5.6c.55 3.6 2.8 5.85 6.4 6.4-3.6.55-5.85 2.8-6.4 6.4-.55-3.6-2.8-5.85-6.4-6.4 3.6-.55 5.85-2.8 6.4-6.4z" fill="#fff" />
    <circle cx="17.6" cy="6.4" r="1.25" fill="#fff" opacity={0.8} />
  </svg>
);

/** A funnel: the per-number small-cell check. */
export const FunnelIcon: React.FC<{ size?: number; color?: string }> = ({ size = 28, color = C.ink2 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{ display: "block", flex: "none" }}>
    <path d="M4.5 5.5h15l-5.8 7.1v5.6l-3.4 1.8v-7.4z" fill="none" stroke={color} strokeWidth={1.9} strokeLinejoin="round" strokeLinecap="round" />
  </svg>
);

/** A small spinner for "Checking…". */
export const Spinner: React.FC<{ size?: number; color?: string }> = ({ size = 18, color = C.ink3 }) => {
  const f = useCurrentFrame();
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" style={{ display: "inline-block", verticalAlign: "-0.15em", transform: `rotate(${f * 14}deg)` }}>
      <circle cx="12" cy="12" r="9" fill="none" stroke={C.rule} strokeWidth={2.6} />
      <path d="M12 3a9 9 0 0 1 9 9" fill="none" stroke={color} strokeWidth={2.6} strokeLinecap="round" />
    </svg>
  );
};

/** Status badge on light frames: a tinted disc with a ring; check = released, dash = below 10, withheld. */
export const StatusBadge: React.FC<{ kind: "ok" | "held"; p?: number; size?: number; pulse?: number }> = ({ kind, p = 1, size = 42, pulse = 0 }) => {
  const col = kind === "ok" ? C.release : C.held;
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" style={{ display: "block", overflow: "visible", opacity: Math.min(1, p * 2), transform: `scale(${(0.7 + 0.3 * p) * (1 + 0.22 * pulse)})` }}>
      <circle cx="12" cy="12" r="10.8" fill={kind === "ok" ? "#e7f3ee" : "#f0f2f4"} stroke={col} strokeWidth={1.5} />
      {kind === "ok"
        ? <path d="M7.4 12.4l3.1 3.1 6.1-6.6" fill="none" stroke={col} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
        : <path d="M8 12h8" stroke={col} strokeWidth={2} strokeLinecap="round" />}
    </svg>
  );
};

export const Counter: React.FC<{ from?: number; to: number; at: number; dur?: number; decimals?: number }> = ({ from = 0, to, at, dur = 24, decimals = 0 }) => {
  const p = useLerp(at, at + dur, Easing.out(Easing.cubic));
  return <span style={{ fontVariantNumeric: "tabular-nums" }}>{(from + (to - from) * p).toFixed(decimals)}</span>;
};

export const Sfx: React.FC<{ at: number; src: string; volume?: number }> = ({ at, src, volume = 1 }) => (
  <Sequence from={Math.max(0, Math.round(at))} layout="none">
    <Audio src={staticFile(`audio/sfx_${src}.wav`)} volume={volume} />
  </Sequence>
);

/** Global subtitles: a quiet dark pill, readable over a light frame. */
export const CaptionBar: React.FC<{ items: { text: string; from: number; to: number }[] }> = ({ items }) => {
  const f = useCurrentFrame();
  const cur = items.find((c) => f >= c.from && f < c.to);
  if (!cur) return null;
  const o = Math.min(interpolate(f, [cur.from, cur.from + 5], [0, 1], clamp), interpolate(f, [cur.to - 5, cur.to], [1, 0], clamp));
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 40, pointerEvents: "none" }}>
      <div style={{ opacity: o, maxWidth: 1480, padding: "10px 26px", borderRadius: 12, background: "rgba(27,31,36,0.82)", color: "#fff", fontFamily: FONT, fontWeight: 500, fontSize: 32, lineHeight: 1.32, letterSpacing: "-0.005em", textAlign: "center" }}>
        {cur.text}
      </div>
    </AbsoluteFill>
  );
};

export const T: React.FC<{ size: number; weight?: number; color?: string; children: React.ReactNode; style?: React.CSSProperties }> = ({ size, weight = 400, color = C.ink, children, style }) => (
  <div style={{ fontFamily: FONT, fontSize: size, fontWeight: weight, color, letterSpacing: size >= 48 ? "-0.022em" : size >= 30 ? "-0.012em" : 0, lineHeight: 1.15, fontVariantNumeric: "tabular-nums", ...style }}>{children}</div>
);
