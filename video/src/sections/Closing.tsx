import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, DISPLAY, FONT } from "../theme";
import { TOTAL, at, startOf } from "../timeline";
import { Check, Sfx, easeInOut, easeOut, lerp } from "../components/ui";
import { LOCKUP, Mark, Wordmark } from "../components/Mark";

/* Numbers, all from paper/icde/CLAIMS.md:
   agent balanced accuracy 0.96 under primary rules, 0.49 under CG-strict (DeepSeek-V4.1-Flash, 140 attack sessions per
   setting, experiments/R16_agents_final); best of 600 searched attacks 0.57 with one seeded ledger, pre-registered bound
   0.60 (R14/R15); 69% of routine counts exact over 50 sessions on one ledger (R15); median added time per query at
   1 M people under 0.1 s (R15 M4). */
const AX = { x0: 300, x1: 1620, y: 560, v0: 0.4, v1: 1.0 };
const px = (v: number) => AX.x0 + ((v - AX.v0) / (AX.v1 - AX.v0)) * (AX.x1 - AX.x0);

const Results: React.FC = () => {
  const f = useCurrentFrame();
  const r = (w: string, n = 0) => at("results", "v10_results", w, n);
  const s = startOf("results");
  const head = lerp(f, s + 4, s + 22, easeOut);
  // the scale draws in under the first sentence, so the screen is never empty
  const axis = lerp(f, s + 30, s + 70, easeInOut);
  const p96 = lerp(f, r("found"), r("found") + 40, easeInOut);
  const v96 = 0.5 + (0.955 - 0.5) * p96;
  const n96 = lerp(f, r("0", 0) - 2, r("0", 0) + 12, easeOut);
  const p49 = lerp(f, r("count", 0) - 4, r("count", 0) + 30, easeInOut);
  const v49 = 0.955 + (0.49 - 0.955) * p49;
  const n49 = lerp(f, r("0", 1) - 2, r("0", 1) + 12, easeOut);
  const coin = Math.sin(Math.PI * lerp(f, r("coin") - 4, r("coin") + 20, (x) => x));
  const cards = [
    { at: r("search") - 4, big: "600", label: "Attack Designs Searched", note: "Best 0.57; Pre-registered Bound 0.60" },
    { at: r("69") - 4, big: "69%", label: "Routine Counts Returned Exact", note: "50 Analysis Sessions on One Ledger" },
    { at: r("median") - 4, big: "< 0.1 s", label: "Median Added Time per Query", note: "With 1 Million People in the Data" },
  ];
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: AX.x0, top: 92, opacity: head, transform: `translateY(${(1 - head) * 16}px)` }}>
        <div style={{ fontFamily: DISPLAY, fontWeight: 600, fontSize: 46, color: C.ink, letterSpacing: "-0.02em" }}>A Real Agent, 140 Attack Sessions per Setting</div>
        <div style={{ fontFamily: FONT, fontSize: 24, color: C.ink3, marginTop: 10 }}>DeepSeek-V4.1-Flash · Ulcerative Colitis and Epilepsy · Pre-registered</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={AX.x0} x2={AX.x0 + (AX.x1 - AX.x0) * axis} y1={AX.y} y2={AX.y} stroke={C.ink} strokeWidth={2.5} />
        {[0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0].map((v, i) => (
          <g key={v} opacity={lerp(f, s + 40 + i * 4, s + 54 + i * 4)}>
            <line x1={px(v)} x2={px(v)} y1={AX.y} y2={AX.y + 12} stroke={C.ink} strokeWidth={2} />
            <text x={px(v)} y={AX.y + 48} textAnchor="middle" fontFamily={FONT} fontSize={26} fill={C.ink2}>{v.toFixed(1)}</text>
          </g>
        ))}
        <text x={AX.x1} y={AX.y + 92} textAnchor="end" fontFamily={FONT} fontSize={24} fontWeight={600} fill={C.ink2} opacity={axis}>Balanced Accuracy of the Agent's Answers</text>
        <line x1={px(0.5)} x2={px(0.5)} y1={AX.y - 250} y2={AX.y} stroke={coin > 0 ? C.ink : C.ink3} strokeWidth={2 + 1.5 * coin} strokeDasharray="7 8" opacity={axis} />
        <text x={px(0.5) + 14} y={AX.y - 230} textAnchor="start" fontFamily={FONT} fontSize={24} fontWeight={coin > 0.3 ? 600 : 500} fill={coin > 0 ? C.ink : C.ink3} opacity={axis}>Coin Flip</text>
        {p96 > 0 && <circle cx={px(v96)} cy={AX.y} r={16} fill={C.leak} stroke="white" strokeWidth={4} />}
        {p49 > 0 && <circle cx={px(v49)} cy={AX.y} r={16} fill={C.guard} stroke="white" strokeWidth={4} />}
      </svg>
      {/* the two numbers, above their marks */}
      <div style={{ position: "absolute", left: px(0.955) - 300, width: 300, top: AX.y - 210, textAlign: "right", opacity: n96 }}>
        <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 112, lineHeight: 1, color: C.leak, letterSpacing: "-0.02em", fontVariantNumeric: "tabular-nums" }}>0.96</div>
        <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 26, color: C.ink, marginTop: 12 }}>Primary Rules</div>
        <div style={{ fontFamily: FONT, fontSize: 21, color: C.ink3, marginTop: 4 }}>Small-Cell Check Only</div>
      </div>
      <div style={{ position: "absolute", left: px(0.5) - 22 - 300, width: 300, textAlign: "right", top: AX.y - 210, opacity: n49 }}>
        <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 112, lineHeight: 1, color: C.guard, letterSpacing: "-0.02em", fontVariantNumeric: "tabular-nums" }}>0.49</div>
        <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 26, color: C.ink, marginTop: 12 }}>CountGuard, CG-strict</div>
      </div>
      {/* three smaller results */}
      {cards.map((c, i) => {
        const p = lerp(f, c.at, c.at + 18, easeOut);
        return (
          <div key={i} style={{ position: "absolute", left: AX.x0 + i * 450, top: 708, width: 420, opacity: p, transform: `translateY(${(1 - p) * 24}px)`, borderTop: `2px solid ${C.ink}`, paddingTop: 18 }}>
            <div style={{ fontFamily: DISPLAY, fontWeight: 600, fontSize: 64, lineHeight: 1, color: C.ink, letterSpacing: "-0.02em" }}>{c.big}</div>
            <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 25, color: C.ink, marginTop: 14 }}>{c.label}</div>
            <div style={{ fontFamily: FONT, fontSize: 21, color: C.ink3, marginTop: 6 }}>{c.note}</div>
          </div>
        );
      })}
      <Sfx at={r("found")} src="whoosh_short" volume={0.22} />
      <Sfx at={r("count", 0) - 4} src="whoosh_short" volume={0.22} />
      {cards.map((c, i) => <Sfx key={i} at={c.at + 2} src="tick" volume={0.28} />)}
    </AbsoluteFill>
  );
};

/** Bookend: the same two counts, now with 210 blocked; then the name. */
const Outro: React.FC = () => {
  const f = useCurrentFrame();
  const s = startOf("outro");
  const o = (w: string, n = 0) => at("outro", "v11_outro", w, n);
  const stackIn = lerp(f, s, s + 18, easeOut);
  const blk = lerp(f, s + 34, s + 44, easeOut);
  const ok = lerp(f, s + 18, s + 30, easeOut);
  const stackOut = lerp(f, o("count") - 30, o("count") - 10, easeInOut);
  const L = LOCKUP;
  const word = lerp(f, o("count") - 2, o("count") + 22, easeOut);
  const line1 = lerp(f, o("checks") - 6, o("checks") + 12, easeOut);
  const line2 = lerp(f, o("everything") - 4, o("everything") + 14, easeOut);
  const tag = lerp(f, o("released") + 40, o("released") + 58, easeOut);
  const cred = lerp(f, o("released") + 70, o("released") + 90);
  const fadeAll = lerp(f, TOTAL - 40, TOTAL - 4, easeInOut);
  const big: React.CSSProperties = { fontFamily: DISPLAY, fontWeight: 600, fontSize: 170, lineHeight: 1, letterSpacing: "-0.02em", fontVariantNumeric: "tabular-nums", textAlign: "right", width: 360 };
  return (
    <AbsoluteFill style={{ opacity: 1 - fadeAll }}>
      {stackOut < 1 && (
        <AbsoluteFill style={{ opacity: stackIn * (1 - stackOut), transform: `scale(${1 - 0.04 * stackOut})` }}>
          <div style={{ ...big, position: "absolute", left: 700, top: 260, color: C.ink }}>211</div>
          <div style={{ ...big, position: "absolute", left: 650, width: 120, top: 470, color: C.ink3, opacity: 1 - blk }}>−</div>
          <div style={{ ...big, position: "absolute", left: 700, top: 470, color: blk ? `rgba(134,141,152,${0.35 + 0.65 * (1 - blk)})` : C.ink }}>210</div>
          <div style={{ position: "absolute", left: 1110, top: 318, display: "flex", alignItems: "center", gap: 16, opacity: ok }}>
            <Check size={44} p={ok} />
            <span style={{ fontFamily: FONT, fontWeight: 600, fontSize: 32, color: C.release }}>Released</span>
          </div>
          <div style={{ position: "absolute", left: 1110, top: 520, opacity: blk, transform: `scale(${1.3 - 0.3 * blk})`, transformOrigin: "0 50%" }}>
            <span style={{ display: "inline-block", fontFamily: FONT, fontWeight: 700, fontSize: 40, color: C.guard, padding: "10px 24px", borderRadius: 12, boxShadow: `inset 0 0 0 3px ${C.guard}`, background: "#e8f2fa" }}>Blocked</span>
          </div>
          <div style={{ position: "absolute", left: 700, top: 700, width: 360, textAlign: "right", fontFamily: FONT, fontSize: 28, color: C.ink3, opacity: blk }}>No Difference to Take</div>
        </AbsoluteFill>
      )}
      {f >= o("count") - 10 && (
        <>
          <div style={{ position: "absolute", left: L.left, top: L.top - 40 }}>
            <Mark size={L.size} at={o("count") - 10} />
          </div>
          <div style={{ position: "absolute", left: L.wordX, top: L.cy - 70 - 40, overflow: "hidden", paddingBottom: 16 }}>
            <div style={{ transform: `translateY(${(1 - word) * 105}%)` }}><Wordmark size={124} /></div>
          </div>
          <div style={{ position: "absolute", left: 0, width: 1920, top: L.cy + 112, textAlign: "center", fontFamily: FONT, fontWeight: 500, fontSize: 40, lineHeight: 1.4, letterSpacing: "-0.01em", color: C.ink2 }}>
            <div style={{ opacity: line1, transform: `translateY(${(1 - line1) * 12}px)` }}>It checks every count against</div>
            <div style={{ opacity: line2, transform: `translateY(${(1 - line2) * 12}px)` }}>everything the dataset has already released.</div>
          </div>
          <div style={{ position: "absolute", left: 0, width: 1920, top: L.cy + 270, textAlign: "center", opacity: tag }}>
            <div style={{ fontFamily: FONT, fontSize: 28, color: C.ink3, letterSpacing: "0.01em" }}>ICDE 2027 · Demonstration</div>
          </div>
          <div style={{ position: "absolute", left: 0, width: 1920, top: 950, textAlign: "center", opacity: cred, fontFamily: FONT, fontSize: 19, lineHeight: 1.6, color: C.ink3 }}>
            Synthetic Eunomia Data (OMOP CDM) · Narration Synthesised With Kokoro-82M<br />
            Music: “Spacial Harvest” by Kevin MacLeod (incompetech.com), CC BY 4.0
          </div>
        </>
      )}
      <Sfx at={s + 18} src="pop" volume={0.25} />
      <Sfx at={s + 34} src="block" volume={0.5} />
      <Sfx at={o("count") - 4} src="shimmer" volume={0.3} />
    </AbsoluteFill>
  );
};

export const Closing: React.FC = () => {
  const f = useCurrentFrame();
  const o = startOf("outro");
  const out = lerp(f, o - 16, o + 4, easeInOut);
  return (
    <AbsoluteFill>
      {out < 1 && <AbsoluteFill style={{ opacity: 1 - out }}><Results /></AbsoluteFill>}
      {f >= o - 4 && <Outro />}
    </AbsoluteFill>
  );
};
