import React from "react";
import { useCurrentFrame } from "remotion";
import { C, DISPLAY } from "../theme";
import { easeOut, lerp } from "./ui";

/** Geometry of the logo mark (viewBox 32): three records travel right; the middle one stops at the boundary bar. */
export const MARK = {
  bar: { x: 20, y1: 3.5, y2: 28.5, w: 3.4 },
  rec: [
    { y: 9, a: 9, b: 29, gap: [16.4, 23.6] as [number, number] },
    { y: 23, a: 6, b: 26.6, gap: [16.4, 23.6] as [number, number] },
  ],
  mid: { y: 16, a: 3, b: 13.2, dot: 15.9 },
};

/** Layout of the title lock-up (also used by the global boundary line, which becomes the bar). */
export const LOCKUP = (() => {
  const size = 190, gap = 44, word = 681; // "CountGuard" in Inter Display Bold at 124 px, tracking -0.02em (fontTools advance widths)
  const left = Math.round((1920 - (size + gap + word)) / 2);
  const cy = 500;
  const top = cy - size / 2;
  const u = size / 32;
  return {
    size, left, top, cy, u, wordX: left + size + gap,
    bar: { x: left + MARK.bar.x * u, y1: top + MARK.bar.y1 * u, y2: top + MARK.bar.y2 * u, w: MARK.bar.w * u },
  };
})();

/** The mark, drawn by frame: records slide in from the left (top and bottom pass the bar, the middle stops). */
export const Mark: React.FC<{ size: number; at: number; bar?: boolean; barP?: number; dot?: boolean; style?: React.CSSProperties }> = ({ size, at, bar = true, barP = 1, dot: showDot = true, style }) => {
  const f = useCurrentFrame();
  const draw = (d: number) => lerp(f, at + d, at + d + 22, easeOut);
  const seg = (a: number, b: number, p: number, gap?: [number, number]) => {
    const e = a + (b - a) * p;
    if (!gap || e <= gap[0]) return `M${a} 0H${Math.min(e, gap ? gap[0] : e)}`;
    return `M${a} 0H${gap[0]}` + (e > gap[1] ? `M${gap[1]} 0H${e}` : "");
  };
  const pTop = draw(4), pBot = draw(10), pMid = draw(16);
  const dot = lerp(f, at + 34, at + 44, easeOut);
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" fill="none" strokeLinecap="round" style={{ overflow: "visible", ...style }}>
      {pTop > 0 && <path transform={`translate(0 ${MARK.rec[0].y})`} d={seg(MARK.rec[0].a, MARK.rec[0].b, pTop, MARK.rec[0].gap)} stroke={C.ink} strokeWidth={2.6} />}
      {pBot > 0 && <path transform={`translate(0 ${MARK.rec[1].y})`} d={seg(MARK.rec[1].a, MARK.rec[1].b, pBot, MARK.rec[1].gap)} stroke={C.ink} strokeWidth={2.6} />}
      {pMid > 0 && <path transform={`translate(0 ${MARK.mid.y})`} d={seg(MARK.mid.a, MARK.mid.b, pMid)} stroke={C.ink} strokeWidth={2.6} />}
      {showDot && dot > 0 && <circle cx={MARK.mid.dot} cy={MARK.mid.y} r={2.4 * dot} fill={C.ink} />}
      {bar && barP > 0 && (() => {
        const c = (MARK.bar.y1 + MARK.bar.y2) / 2, h = ((MARK.bar.y2 - MARK.bar.y1) / 2) * barP;
        return <path d={`M${MARK.bar.x} ${c - h}V${c + h}`} stroke={C.guard} strokeWidth={MARK.bar.w} />;
      })()}
    </svg>
  );
};

export const Wordmark: React.FC<{ size: number; style?: React.CSSProperties }> = ({ size, style }) => (
  <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: size, letterSpacing: "-0.02em", color: C.ink, lineHeight: 1, ...style }}>CountGuard</div>
);
