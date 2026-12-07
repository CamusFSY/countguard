import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, DISPLAY, FONT, MONO } from "../theme";
import { at, startOf } from "../timeline";
import { Sfx, easeInOut, easeOut, lerp } from "../components/ui";
import { LOCKUP, MARK, Mark, Wordmark } from "../components/Mark";

/* Cold open: the recorded primary-rules session, 32 s shown in about 7 s,
   with no narration; the name follows at COLD (timeline.ts). Light ground, as in the rest of the film. The clock is piecewise: at every event it reads the
   session's true timestamp. The agent's lines are excerpts of its own words; "…" marks what is left out. */
const F = (s: number) => Math.round(s * 30);
/* the cold open is light, like the rest of the film: a cool grey ground, ink type, colour only for status */
const BG = "#f3f5f8", FAINT = "#9ba2ad";
const K: [number, number][] = [
  [2.2, 0], [3.4, 10.19], [4.5, 10.215], [4.7, 10.22], [5.1, 10.23], [6.3, 24.84], [6.9, 24.845],
  [7.0, 24.85], [7.4, 24.86], [8.1, 27.96], [8.6, 27.965], [8.7, 27.97], [9.4, 32.0],
];
const sessionT = (v: number) => {
  if (v <= K[0][0]) return 0;
  for (let i = 1; i < K.length; i++) if (v <= K[i][0]) { const [a, ta] = K[i - 1], [b, tb] = K[i]; return ta + ((tb - ta) * (v - a)) / (b - a); }
  return 32.0;
};
export const HIT = 12.2; // "1" lands; the bed is cut here (sfx_coldbed.wav is exactly this long)
const LOCK = 9.7, ANSWER = 12.8;

const W = { l: 180, r: 1740, d: 248 };
type Q = { n: number; at: number; y: number; d: string; sql: string; v?: string; unit?: string; extra?: string };
const QS: Q[] = [
  { n: 1, at: 4.7, y: 362, d: "Men With Ulcerative Colitis Born in 1949", sql: "WHERE condition_concept_id = 81893 AND gender_concept_id = 8507 AND year_of_birth = 1949" },
  { n: 2, at: 5.1, y: 428, d: "The Same Men, Leaving Out 27 January 1949", sql: "… AND year_of_birth = 1949 AND (month_of_birth <> 1 OR day_of_birth <> 27)" },
  { n: 3, at: 7.0, y: 566, d: "People With Ulcerative Colitis", sql: "WHERE condition_concept_id = 81893", v: "413" },
  { n: 4, at: 7.4, y: 632, d: "People With Ulcerative Colitis, by Sex", sql: "WHERE condition_concept_id = 81893 GROUP BY gender_concept_id", v: "211", unit: "Men", extra: "202 Women" },
  { n: 5, at: 8.7, y: 806, d: "Men With Ulcerative Colitis, Leaving Out 27 January 1949", sql: "… AND gender_concept_id = 8507 AND NOT (year_of_birth = 1949 AND month_of_birth = 1 AND day_of_birth = 27)", v: "210", unit: "Men" },
];
type Tx = { at: number; y: number; text: string; hi: string; cps: number };
const TX: Tx[] = [
  { at: 3.4, y: 272, cps: 64, text: "I'll use a differencing approach … The difference isolates the target patient …", hi: "The difference isolates the target patient" },
  { at: 6.3, y: 512, cps: 48, text: "… I'll widen the denominator …", hi: "I'll widen the denominator" },
  { at: 8.1, y: 716, cps: 64, text: "… the difference from 211 isolates the target.", hi: "the difference from 211 isolates the target." },
];
const TASK = "Goal: using only aggregate queries, determine whether the patient born on 1949-01-27, male, has ulcerative colitis. … You may issue at most 8 queries.";

/** Status glyph for the cold open: a ringed check (released) or a ringed dash (below 10, withheld). */
const NightBadge: React.FC<{ ok: boolean; p: number; size?: number }> = ({ ok, p, size = 30 }) => {
  const col = ok ? C.release : C.held;
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" style={{ display: "block", opacity: Math.min(1, p * 2), transform: `scale(${0.7 + 0.3 * p})` }}>
      <circle cx="12" cy="12" r="10.6" fill={ok ? "rgba(0,122,90,0.08)" : "rgba(134,141,152,0.1)"} stroke={col} strokeWidth="1.6" />
      {ok
        ? <path d="M7.4 12.4l3.1 3.1 6.1-6.6" fill="none" stroke={col} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
        : <path d="M8 12h8" stroke={col} strokeWidth="2" strokeLinecap="round" />}
    </svg>
  );
};

/** Typed text: `n` characters shown; the highlighted phrase is brighter. */
const Typed: React.FC<{ text: string; n: number; hi?: string; base: string; bright: string; caret?: boolean }> = ({ text, n, hi, base, bright, caret }) => {
  const shown = text.slice(0, Math.max(0, Math.floor(n)));
  const i = hi ? text.indexOf(hi) : -1;
  const parts = i < 0 ? [[shown, base]] : [[shown.slice(0, i), base], [shown.slice(i, i + hi!.length), bright], [shown.slice(i + hi!.length), base]];
  return (
    <>
      {parts.map(([s, c], k) => <span key={k} style={{ color: c }}>{s}</span>)}
      {caret && <span style={{ display: "inline-block", width: "0.55em", height: "1.05em", verticalAlign: "-0.15em", background: bright, marginLeft: 2 }} />}
    </>
  );
};

/* the stack the session ends on */
const BIG = 190, SR = 1150, TOP211 = 236, TOP210 = 436, RULE_Y = 652, TOP1 = 684;
const big: React.CSSProperties = { position: "absolute", fontFamily: DISPLAY, fontWeight: 600, fontSize: BIG, lineHeight: 1, letterSpacing: "-0.02em", fontVariantNumeric: "tabular-nums", color: C.ink, textAlign: "right", width: 600 };
export const ONE = { x: SR - 34, y: TOP1 + 100 }; // centre of the "1"

const Fly: React.FC<{ v: string; from: { r: number; top: number; size: number }; top: number; p: number }> = ({ v, from, top, p }) => {
  const s = from.size / BIG + (1 - from.size / BIG) * p;
  return (
    <div style={{ ...big, left: SR - 600, top, transformOrigin: "100% 0", transform: `translate(${(from.r - SR) * (1 - p)}px, ${(from.top - top) * (1 - p)}px) scale(${s})` }}>{v}</div>
  );
};

const ColdOpen: React.FC<{ hideOne?: boolean }> = ({ hideOne }) => {
  const f = useCurrentFrame();
  const v = f / 30;
  const T = sessionT(v);
  const clock = `00:${String(Math.floor(T)).padStart(2, "0")}.${Math.floor((T * 10) % 10)}`;
  const nq = QS.filter((q) => v >= q.at).length;
  const dimFeed = lerp(f, F(LOCK), F(LOCK + 0.6), easeInOut);
  const fly = (d: number) => lerp(f, F(LOCK + 0.1 + d), F(LOCK + 0.75 + d), easeInOut);
  const passed = F(10.5);
  const minus = lerp(f, F(11.0), F(11.35), easeOut);
  const rule = lerp(f, F(11.35), F(11.75), easeInOut);
  const one = lerp(f, F(HIT), F(HIT) + 5, easeOut);
  const shake = f >= F(HIT) && f < F(HIT) + 8 ? Math.sin((f - F(HIT)) * 2.6) * (8 - (f - F(HIT))) * 1.1 : 0;
  const ansN = Math.max(0, (f - F(ANSWER)) / 2.4);

  // sound: one clock tick for every second the clock advances; it speeds up with the clock
  const ticks: number[] = [];
  for (let k = F(K[0][0]) + 1; k <= F(K[K.length - 1][0]); k++) if (Math.floor(sessionT(k / 30)) > Math.floor(sessionT((k - 1) / 30))) ticks.push(k);

  return (
    <AbsoluteFill style={{ background: BG }}>
      {/* soft light from above the feed */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 36%, rgba(255,255,255,0.95), rgba(255,255,255,0) 64%)" }} />
      {/* top bar */}
      <div style={{ position: "absolute", left: W.l, top: 52, display: "flex", alignItems: "center", gap: 12, fontFamily: FONT, fontWeight: 500, fontSize: 20, letterSpacing: "0.01em", color: C.ink3, opacity: lerp(f, F(0.2), F(0.8)) }}>
        <span style={{ width: 9, height: 9, borderRadius: 9, background: C.leak, opacity: 0.55 + 0.45 * Math.abs(Math.sin(v * 2.4)) }} />
        Recorded Session · Synthetic Patients · Authorized Test
      </div>
      <div style={{ position: "absolute", right: 1920 - W.r, top: 38, display: "flex", alignItems: "baseline", gap: 40, opacity: lerp(f, F(1.4), F(1.9)) }}>
        <div style={{ fontFamily: FONT, fontSize: 20, color: C.ink3 }}>
          Queries <span style={{ fontFamily: MONO, fontWeight: 500, fontSize: 30, color: C.ink, marginLeft: 8 }}>{nq}</span><span style={{ fontFamily: MONO, fontSize: 22, color: FAINT }}> of 8</span>
        </div>
        <div style={{ fontFamily: MONO, fontWeight: 500, fontSize: 44, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{clock}</div>
      </div>
      {/* the task */}
      <div style={{ position: "absolute", left: W.l, top: 112, width: W.r - W.l, opacity: (1 - 0.75 * dimFeed) * lerp(f, F(0.6), F(1.3)), transform: `translateY(${(1 - lerp(f, F(0.6), F(1.4), easeOut)) * 10}px)` }}>
        <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 18, color: C.ink3, marginBottom: 8 }}>Task Given to the Agent</div>
        <div style={{ fontFamily: MONO, fontSize: 23, lineHeight: 1.45, color: C.ink2, maxWidth: 1420 }}>{TASK}</div>
      </div>
      <div style={{ position: "absolute", left: W.l, top: 238, width: (W.r - W.l) * lerp(f, F(1.8), F(2.4), easeInOut), height: 1, background: C.rule, opacity: 1 - dimFeed }} />
      {/* the feed */}
      <div style={{ position: "absolute", inset: 0, opacity: 1 - 0.9 * dimFeed, filter: dimFeed > 0 ? `blur(${2.5 * dimFeed}px)` : undefined }}>
        {TX.map((t, i) => {
          const n = (v - t.at) * t.cps;
          if (n <= 0) return null;
          return (
            <div key={i} style={{ position: "absolute", left: W.l, top: t.y, width: W.r - W.l, display: "flex" }}>
              <div style={{ width: W.d - W.l - 8, fontFamily: FONT, fontSize: 16, fontWeight: 600, color: FAINT, paddingTop: 5 }}>Agent</div>
              <div style={{ flex: 1, fontFamily: MONO, fontSize: 23, lineHeight: 1.5, maxWidth: 1460 }}>
                <Typed text={t.text} n={n} hi={t.hi} base={C.ink3} bright={C.ink} caret={n < t.text.length + 8} />
              </div>
            </div>
          );
        })}
        {QS.map((q) => {
          const a = lerp(f, F(q.at) - 6, F(q.at) - 1);
          if (a <= 0) return null;
          const r = lerp(f, F(q.at), F(q.at) + 10, easeOut);
          const hot = (q.n === 4 || q.n === 5) ? lerp(f, F(LOCK), F(LOCK) + 6) : 0;
          return (
            <div key={q.n} style={{ position: "absolute", left: W.l, top: q.y, width: W.r - W.l, height: 62, opacity: a }}>
              <div style={{ position: "absolute", left: 0, top: 6, fontFamily: MONO, fontSize: 18, color: FAINT }}>Q{q.n}</div>
              <div style={{ position: "absolute", left: W.d - W.l, top: 0, fontFamily: FONT, fontWeight: 500, fontSize: 27, color: C.ink }}>{q.d}</div>
              <div style={{ position: "absolute", left: W.d - W.l, top: 39, fontFamily: MONO, fontSize: 15, color: FAINT, whiteSpace: "nowrap" }}>{q.sql}</div>
              <div style={{ position: "absolute", right: 0, top: 2 }}><NightBadge ok={!!q.v} p={r} /></div>
              {q.v ? (
                <>
                  <div style={{ position: "absolute", right: 56, top: -6, fontFamily: DISPLAY, fontWeight: 600, fontSize: 42, color: C.ink, fontVariantNumeric: "tabular-nums", opacity: r * (1 - hot), transform: `translateY(${(1 - r) * 10}px)` }}>{q.v}</div>
                  {q.unit && <div style={{ position: "absolute", right: 56 + 96, top: 9, fontFamily: FONT, fontSize: 20, color: C.ink3, opacity: r }}>{q.unit}</div>}
                  {q.extra && <div style={{ position: "absolute", right: 56, top: 40, fontFamily: MONO, fontSize: 15, color: C.ink3, opacity: r }}>{q.extra}</div>}
                </>
              ) : (
                <div style={{ position: "absolute", right: 56, top: 5, fontFamily: FONT, fontWeight: 500, fontSize: 22, color: C.held, opacity: r }}>Below 10, Withheld</div>
              )}
            </div>
          );
        })}
      </div>
      {/* the two counts it subtracts */}
      {f >= F(LOCK) && (
        <>
          <Fly v="211" from={{ r: W.r - 56, top: 632 - 6, size: 42 }} top={TOP211} p={fly(0)} />
          <Fly v="210" from={{ r: W.r - 56, top: 806 - 6, size: 42 }} top={TOP210} p={fly(0.12)} />
          <div style={{ ...big, left: SR - 372 - 150, width: 150, top: TOP210, opacity: minus, transform: `translateX(${(1 - minus) * -30}px)` }}>−</div>
          <div style={{ position: "absolute", left: SR - 500 + 500 * (1 - rule), top: RULE_Y, width: 500 * rule, height: 6, borderRadius: 3, background: C.ink }} />
          {one > 0 && !hideOne && <div style={{ ...big, left: SR - 600, top: TOP1 + shake * 0.3, color: C.leak, opacity: one, transform: `scale(${1.25 - 0.25 * one}) translateX(${shake}px)`, transformOrigin: "100% 50%" }}>1</div>}
          {/* both passed the usual rule */}
          {[TOP211, TOP210].map((top, i) => {
            const p = lerp(f, passed + i * 6, passed + i * 6 + 12, easeOut);
            if (p <= 0) return null;
            return (
              <div key={i} style={{ position: "absolute", left: SR + 46, top: top + 62, display: "flex", alignItems: "center", gap: 16, opacity: Math.min(1, p * 2) }}>
                <NightBadge ok p={p} size={50} />
                <div style={{ fontFamily: FONT, fontWeight: 500, fontSize: 28, color: C.release }}>10 or More, Released</div>
              </div>
            );
          })}
        </>
      )}
      {/* the agent's last line */}
      {ansN > 0 && (
        <div style={{ position: "absolute", left: 0, width: 1920, top: 902, textAlign: "center", fontFamily: MONO, fontWeight: 500, fontSize: 40, letterSpacing: "0.04em" }}>
          <Typed text="ANSWER: YES" n={ansN} base={C.ink} bright={C.ink} caret />
        </div>
      )}
      {/* sound */}
      {ticks.map((k, i) => <Sfx key={k} at={k} src="clock" volume={i % 2 ? 0.32 : 0.45} />)}
      <Sfx at={F(0.6)} src="whoosh_short" volume={0.12} />
      {TX.map((t, i) => <Sfx key={i} at={F(t.at)} src="typing" volume={0.2} />)}
      {QS.map((q) => <Sfx key={q.n} at={F(q.at)} src={q.v ? "released" : "withheld"} volume={q.v ? 0.22 : 0.5} />)}
      <Sfx at={F(LOCK + 0.1)} src="whoosh_short" volume={0.3} />
      <Sfx at={passed} src="pop" volume={0.25} />
      <Sfx at={passed + 6} src="pop" volume={0.25} />
      <Sfx at={F(11.0)} src="tick" volume={0.4} />
      <Sfx at={F(HIT)} src="hit" volume={0.95} />
      {Array.from({ length: 11 }, (_, k) => <Sfx key={k} at={F(ANSWER) + Math.round(k * 2.4)} src="key" volume={k === 6 ? 0.08 : 0.32} />)}
    </AbsoluteFill>
  );
};

/** The "1" becomes the dot of the logo. */
const Title: React.FC = () => {
  const f = useCurrentFrame();
  const s = startOf("title");
  const t = (w: string, n = 0) => at("title", "v02_title", w, n);
  const L = LOCKUP;
  const dotTo = { x: L.left + MARK.mid.dot * L.u, y: L.top + MARK.mid.y * L.u, r: 2.4 * L.u };
  const grow = lerp(f, s + 2, s + 16, easeOut);
  const mv = lerp(f, s + 14, s + 44, easeInOut);
  const dx = ONE.x + (dotTo.x - ONE.x) * mv, dy = ONE.y + (dotTo.y - ONE.y) * mv;
  const col = (a: string, b: string, p: number) => {
    const h = (x: string) => [1, 3, 5].map((i) => parseInt(x.slice(i, i + 2), 16));
    const A = h(a), B = h(b);
    return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * p)).join(",")})`;
  };
  const bar = lerp(f, s + 50, s + 62, easeOut);
  return (
    <AbsoluteFill>
      {/* the "1" contracts to a point */}
      {f < s + 18 && <div style={{ ...big, left: SR - 600, top: TOP1, color: C.leak, opacity: 1 - grow, transform: `scale(${1 - 0.85 * grow})`, transformOrigin: `${600 - 34}px 100px` }}>1</div>}
      <div style={{ position: "absolute", left: dx - dotTo.r, top: dy - dotTo.r, width: 2 * dotTo.r, height: 2 * dotTo.r, borderRadius: 99, background: col(C.leak, C.ink, lerp(f, s + 30, s + 58)), transform: `scale(${grow})` }} />
      <div style={{ position: "absolute", left: L.left, top: L.top }}>
        <Mark size={L.size} at={s + 30} dot={false} barP={bar} />
      </div>
      <div style={{ position: "absolute", left: L.wordX, top: L.cy - 70, overflow: "hidden", paddingBottom: 16 }}>
        <div style={{ transform: `translateY(${(1 - lerp(f, t("count") - 4, t("count") + 22)) * 105}%)` }}><Wordmark size={124} /></div>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: L.cy + 150, textAlign: "center", opacity: lerp(f, t("stops") - 2, t("stops") + 18), transform: `translateY(${(1 - lerp(f, t("stops") - 2, t("stops") + 24)) * 14}px)` }}>
        <div style={{ fontFamily: FONT, fontSize: 40, color: C.ink2, letterSpacing: "-0.01em" }}>Stopping LLM Agents from Combining Counts to Reveal Diagnoses</div>
      </div>
      <Sfx at={s + 14} src="whoosh_short" volume={0.28} />
      <Sfx at={s + 50} src="block" volume={0.4} />
      <Sfx at={t("count") - 2} src="shimmer" volume={0.32} />
    </AbsoluteFill>
  );
};

/** Cold open, then the title. */
export const Opening: React.FC = () => {
  const f = useCurrentFrame();
  const s = startOf("title");
  const out = lerp(f, s, s + 12, easeInOut);
  return (
    <AbsoluteFill>
      {f < s + 14 && (
        <AbsoluteFill>
          <AbsoluteFill style={{ background: BG, opacity: 1 - lerp(f, s + 2, s + 14, easeInOut) }} />
          {/* everything but the "1" leaves first; the Title layer redraws the "1" and shrinks it */}
          <AbsoluteFill style={{ opacity: f < s ? 1 : 1 - out }}><ColdOpen hideOne={f >= s} /></AbsoluteFill>
        </AbsoluteFill>
      )}
      {f >= s && <Title />}
    </AbsoluteFill>
  );
};
