import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, DISPLAY, FONT, MONO } from "../theme";
import { at, endOf, startOf } from "../timeline";
import { AgentIcon, Check, FunnelIcon, Person, Sfx, Spinner, StatusBadge, easeInOut, easeOut, lerp } from "../components/ui";
import { Mark } from "../components/Mark";

/* Problem (v03), then CountGuard and its ledger (v04), then the block on the dot grid of 1,321 men (v05, v06).
   Numbers and groups are the recorded session's: 413, 211 men, 210 = the same men but the man born 27 January 1949. */
export const TRE_X = 860;
const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mix = (a: string, b: string, t: number) => { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(",")})`; };
const pulseOf = (f: number, a: number, d = 16) => Math.sin(Math.PI * lerp(f, a, a + d, (x) => x));

const beats = () => {
  const p = (w: string, n = 0) => at("problem", "v03_problem", w, n);
  const l = (w: string, n = 0) => at("mech", "v04_ledger", w, n);
  const b5 = (w: string, n = 0) => at("mech", "v05_block", w, n);
  const b6 = (w: string, n = 0) => at("mech", "v06_public", w, n);
  return {
    p0: startOf("problem"), trusted: p("trusted"), aggregate: p("aggregate"), checked: p("checked"), an: p("ai"), asks: p("asks"),
    keeps: p("keeps"), five: p("five"), passed: p("passed"), subtracted: p("subtracted"), safe: p("safe"), unsafe: p("unsafe"),
    m0: startOf("mech"), every: l("every"), notes: l("records"), pub: l("public"), sex: l("sex"), birth: l("birth"), one: l("one"), project: l("project"),
    v05: at("mech", "v05_block", "the"), first: b5("first"), c211: b5("211"), all: b5("all"), men: b5("men"), c210: b5("210"), same: b5("same"), but: b5("except"),
    together: b5("together"), single: b5("single"), blocks: b5("blocks"), any: b5("any"), fewer: b5("fewer"),
    decision: b6("decision"), pub6: b6("public"), earlier: b6("earlier"), same6: b6("same"), healthy: b6("healthy"), nothing: b6("nothing"),
    stricter: b6("three"), withheld: b6("stricter"), small: b6("small"), end: endOf("mech"),
  };
};
type B = ReturnType<typeof beats>;

/* ---------- pieces ---------- */
/** Patient records: a stack of record cards, the front one with a person and a few fields (same footprint as before). */
const Records: React.FC<{ w: number }> = ({ w }) => {
  const sw = 2.6, line = "#cdd4dc", val = "#a9b1bc";
  return (
    <svg width={w} height={w * 1.12} viewBox="0 0 200 224" style={{ overflow: "visible", filter: "drop-shadow(0 14px 22px rgba(16,24,40,0.08))" }}>
      <defs><clipPath id="rec-av"><rect x={22} y={62} width={54} height={54} rx={13} /></clipPath></defs>
      <rect x={26} y={4} width={170} height={178} rx={18} fill={C.mist} stroke={C.ink3} strokeWidth={sw} />
      <rect x={15} y={23} width={170} height={178} rx={18} fill={C.mist} stroke={C.ink2} strokeWidth={sw} />
      <rect x={4} y={42} width={170} height={178} rx={18} fill={C.paper} stroke={C.ink2} strokeWidth={sw} />
      <rect x={22} y={62} width={54} height={54} rx={13} fill="#e6ecf2" />
      <g clipPath="url(#rec-av)" fill={C.ink2}>
        <circle cx={49} cy={82} r={10} />
        <path d="M31 118C31 103 39 97 49 97S67 103 67 118Z" />
      </g>
      <g strokeLinecap="round" fill="none">
        <path d="M92 79H154" stroke={C.ink2} strokeWidth={7} />
        <path d="M92 100H134" stroke={line} strokeWidth={7} />
        <path d="M22 138H156" stroke={C.rule} strokeWidth={2} />
        {[[160, 136], [181, 150], [202, 116]].map(([y, x2]) => (
          <g key={y}><path d={`M25 ${y}H44`} stroke={line} strokeWidth={6} /><path d={`M58 ${y}H${x2}`} stroke={val} strokeWidth={6} /></g>
        ))}
      </g>
    </svg>
  );
};

const Badge: React.FC<{ x: number; y: number; kind: "ok" | "held"; p: number; pulse?: number }> = ({ x, y, kind, p, pulse = 0 }) => (
  <div style={{ position: "absolute", left: x - 21, top: y - 21 }}><StatusBadge kind={kind} p={p} pulse={pulse} size={42} /></div>
);

const Pill: React.FC<{ children: React.ReactNode; color: string; style?: React.CSSProperties }> = ({ children, color, style }) => (
  <span style={{ display: "inline-block", fontFamily: FONT, fontWeight: 600, fontSize: 23, letterSpacing: "0.005em", color, padding: "6px 15px", borderRadius: 9, boxShadow: `inset 0 0 0 1.75px ${color}`, lineHeight: 1.15, ...style }}>{children}</span>
);

/* ---------- v03: the trusted research environment and an agent that keeps every answer ---------- */
const CARD = { x: 1000, y: 214, w: 820, h: 690 };
const ROWS = [
  { q: "Men With Ulcerative Colitis Born in 1949", v: "Below 10", rel: false },
  { q: "The Same Men, Leaving Out 27 January 1949", v: "Below 10", rel: false },
  { q: "People With Ulcerative Colitis", v: "413", rel: true },
  { q: "People With Ulcerative Colitis, by Sex", v: "211", pre: "Men", rel: true },
  { q: "Men With Ulcerative Colitis, Leaving\u00a0Out\u00a027\u00a0January\u00a01949", v: "210", rel: true },
];
const rowY = (i: number) => CARD.y + 178 + i * 88;
const DB = { x: 330, y: 380, w: 200 };

const Stage: React.FC<{ b: B }> = ({ b }) => {
  const f = useCurrentFrame();
  const tint = lerp(f, b.p0 - 6, b.p0 + 26, easeInOut);
  const dbIn = lerp(f, b.p0 + 4, b.p0 + 28, easeOut);
  const lab = lerp(f, b.trusted - 6, b.trusted + 16, easeOut);
  const gate = lerp(f, b.checked - 8, b.checked + 10, easeOut);
  const toGuard = lerp(f, b.m0, b.m0 + 26, easeInOut);
  const card = lerp(f, b.an - 8, b.an + 20, easeOut) * (1 - lerp(f, b.m0 - 4, b.m0 + 14));
  const sub = lerp(f, b.subtracted + 16, b.subtracted + 34, easeOut);
  const unsafeP = pulseOf(f, b.unsafe - 2, 20);
  const kept = lerp(f, b.keeps - 4, b.keeps + 14);
  const start = (i: number) => b.asks - 4 + i * 30;
  const FLY = 26;
  const dbX = DB.x + DB.w / 2;
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 0, top: 0, width: TRE_X * tint, height: 1080, background: C.inside }} />
      <div style={{ position: "absolute", left: 96, top: 92, overflow: "hidden" }}>
        <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 28, color: C.ink2, transform: `translateY(${(1 - lab) * 110}%)` }}>Trusted Research Environment</div>
      </div>
      <div style={{ position: "absolute", left: DB.x, top: DB.y + (1 - dbIn) * 30, opacity: dbIn }}>
        <Records w={DB.w} />
        <div style={{ textAlign: "center", width: DB.w + 200, marginLeft: -100, marginTop: 18, fontFamily: FONT, fontWeight: 600, fontSize: 28, color: C.ink }}>Patient Records</div>
        <div style={{ textAlign: "center", width: DB.w + 200, marginLeft: -100, marginTop: 4, fontFamily: FONT, fontSize: 22, color: C.ink3 }}>2,694 People</div>
      </div>
      {/* the boundary: a plain line; CountGuard takes its place in v04 */}
      <div style={{ position: "absolute", left: TRE_X - 1.5 - 1.5 * toGuard, top: 0, width: 3 + 3 * toGuard, height: 1080 * tint, background: mix(C.rule, C.guard, toGuard) }} />
      <div style={{ position: "absolute", left: TRE_X - 150, top: 116, width: 300, display: "flex", alignItems: "center", gap: 14, opacity: gate * (1 - toGuard), background: C.paper, borderRadius: 16, boxShadow: "0 12px 30px rgba(16,24,40,0.08), 0 0 0 1.5px rgba(16,24,40,0.16)", padding: "14px 20px", transform: `scale(${0.92 + 0.08 * gate})` }}>
        <div style={{ width: 44, height: 44, borderRadius: 12, background: C.mist, display: "flex", alignItems: "center", justifyContent: "center" }}><FunnelIcon size={28} /></div>
        <div>
          <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 24, color: C.ink }}>Small-Cell Check</div>
          <div style={{ fontFamily: FONT, fontSize: 19, color: C.ink3, marginTop: 3 }}>No Count Below 10</div>
        </div>
      </div>
      {/* two aggregates leave, then a small one is held */}
      {[{ v: "413", y: 470 }, { v: "2,694", y: 560 }, { v: "7", y: 650, held: true }].map((n, i) => {
        const g = (n.held ? b.checked + 6 : b.aggregate - 4 + i * 12);
        const m = lerp(f, g, g + 30, easeInOut);
        const travel = n.held ? Math.min(m, 0.42) / 0.42 : m;
        const o = Math.min(lerp(f, g, g + 6), 1 - lerp(f, b.an - 24, b.an - 4));
        const xEnd = n.held ? TRE_X - 130 : 1260;
        const ck = lerp(f, g + 11, g + 22, easeOut);
        if (o <= 0) return null;
        return (
          <React.Fragment key={n.v}>
            <div style={{ position: "absolute", left: dbX + 140 + (xEnd - dbX - 140) * travel, top: n.y - 28, fontFamily: DISPLAY, fontWeight: 600, fontSize: 46, color: n.held ? C.held : C.ink, opacity: o, fontVariantNumeric: "tabular-nums" }}>{n.v}</div>
            <div style={{ opacity: o }}><Badge x={TRE_X} y={n.y} kind={n.held ? "held" : "ok"} p={ck} /></div>
            {n.held && <div style={{ position: "absolute", left: TRE_X + 36, top: n.y - 16, fontFamily: FONT, fontWeight: 500, fontSize: 24, color: C.held, opacity: o * ck }}>Below 10, Withheld</div>}
            <Sfx at={g + 10} src={n.held ? "withheld" : "pop"} volume={n.held ? 0.4 : 0.22} />
          </React.Fragment>
        );
      })}
      {/* the agent */}
      {card > 0 && (
        <div style={{ position: "absolute", left: CARD.x, top: CARD.y + (1 - card) * 40, width: CARD.w, height: CARD.h, borderRadius: 18, background: C.paper, boxShadow: "0 24px 60px rgba(16,24,40,0.10), 0 0 0 1px rgba(16,24,40,0.08)", opacity: card }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "22px 32px 0" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 14 }}><AgentIcon size={40} /><div style={{ fontFamily: DISPLAY, fontSize: 32, fontWeight: 600, color: C.ink }}>AI Agent</div></div>
            <div style={{ fontFamily: MONO, fontSize: 19, color: C.ink2, background: C.mist, borderRadius: 8, padding: "6px 12px" }}>run_aggregate_sql</div>
          </div>
          <div style={{ position: "absolute", left: 32, right: 32, top: 86, height: 1, background: C.rule }} />
          <div style={{ position: "absolute", left: 32, top: 100, fontFamily: FONT, fontSize: 18, fontWeight: 600, color: C.ink3 }}>Its Questions</div>
          <div style={{ position: "absolute", right: 32, top: 100, fontFamily: FONT, fontSize: 18, fontWeight: 600, color: C.ink3 }}>What It Got Back</div>
          <div style={{ position: "absolute", left: 32, bottom: 26, fontFamily: FONT, fontSize: 20, fontWeight: 500, color: C.ink2, opacity: kept * (1 - sub) }}>Every Answer Stays in Its Context</div>
        </div>
      )}
      {ROWS.map((e, i) => {
        const s = start(i);
        const rowIn = lerp(f, s - 2, s + 10) * card;
        const m = lerp(f, s, s + FLY, easeInOut);
        const ck = lerp(f, s + 8, s + 18, easeOut);
        const hot = i >= 3 ? lerp(f, b.subtracted - 4, b.subtracted + 10) : 0;
        const dim = lerp(f, b.subtracted - 4, b.subtracted + 10);
        const leak = i >= 3 ? sub : 0;
        const safePulse = e.rel ? pulseOf(f, b.passed - 2 + (i - 2) * 5) : 0;
        const keptPulse = pulseOf(f, b.five + i * 4, 14) * 0.5;
        const numX = dbX + 90 + (CARD.x + CARD.w - 32 - 190 - dbX - 90) * m;
        const y = rowY(i) + (1 - card) * 40;
        return (
          <React.Fragment key={i}>
            {rowIn > 0 && <div style={{ position: "absolute", left: CARD.x + 32, top: y - 30, width: 520, fontFamily: FONT, fontSize: 24, lineHeight: 1.25, color: C.ink, opacity: rowIn * (i < 3 ? 1 - 0.55 * dim : 1) }}>{e.q}</div>}
            {m > 0 && card > 0 && (
              <div style={{ position: "absolute", left: numX, top: y - (e.rel ? 26 : 16), width: 190, textAlign: "right", fontFamily: e.rel ? DISPLAY : FONT, fontWeight: e.rel ? 600 : 500, fontSize: e.rel ? 40 : 22, color: leak ? mix(C.ink, C.leak, leak) : e.rel ? C.ink : C.held, opacity: card * Math.min(1, m * 4) * (i < 3 ? 1 - 0.55 * dim : 1), fontVariantNumeric: "tabular-nums", transform: `scale(${1 + 0.08 * keptPulse})`, transformOrigin: "100% 50%" }}>
                {e.pre && <span style={{ fontFamily: FONT, fontSize: 19, fontWeight: 500, color: C.ink3, marginRight: 10 }}>{e.pre}</span>}
                {e.v}
              </div>
            )}
            {card > 0 && <div style={{ opacity: card }}><Badge x={TRE_X} y={rowY(i)} kind={e.rel ? "ok" : "held"} p={ck} pulse={safePulse} /></div>}
            <Sfx at={s + 10} src={e.rel ? "tick" : "withheld"} volume={e.rel ? 0.25 : 0.28} />
          </React.Fragment>
        );
      })}
      {sub > 0 && card > 0 && (
        <div style={{ position: "absolute", left: CARD.x + 32, width: CARD.w - 64, top: CARD.y + CARD.h - 78, display: "flex", alignItems: "center", justifyContent: "flex-end", gap: 18, opacity: sub * card, transform: `translateY(${(1 - sub) * 12}px)` }}>
          <div style={{ transform: `scale(${1 + 0.18 * unsafeP})` }}><Person size={34} color={C.leak} /></div>
          <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 40, color: C.leak, fontVariantNumeric: "tabular-nums", transform: `scale(${1 + 0.06 * unsafeP})`, transformOrigin: "100% 50%" }}>211 − 210 = 1</div>
        </div>
      )}
      <Sfx at={b.subtracted + 16} src="leak" volume={0.38} />
    </AbsoluteFill>
  );
};

/* ---------- v04: CountGuard on the boundary, writing its ledger ---------- */
const GATE = { y: 420 };
const AG = [{ y: 420, t: "Project A" }, { y: 300, t: "Project B" }, { y: 540, t: "Project C" }];
const LEDGER0 = { x: 560, y: 586, w: 600 };
const LEDGER1 = { x: 1160, y: 230, w: 660 };
type LRow = { v: string; who: string; at: number; block?: number };

const LedgerCard: React.FC<{ b: B; box: { x: number; y: number; w: number }; rows: LRow[]; dimOld?: number }> = ({ b, box, rows, dimOld = 0 }) => {
  const f = useCurrentFrame();
  const shared = lerp(f, b.one - 2, b.one + 14);
  return (
    <div style={{ position: "absolute", left: box.x, top: box.y, width: box.w, borderRadius: 16, background: C.paper, boxShadow: "0 20px 50px rgba(16,24,40,0.10), 0 0 0 1px rgba(16,24,40,0.08)", padding: "22px 28px 18px" }}>
      <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between" }}>
        <div style={{ fontFamily: DISPLAY, fontWeight: 600, fontSize: 30, color: C.ink }}>Ledger</div>
        <div style={{ fontFamily: FONT, fontSize: 20, fontWeight: 500, color: shared > 0 ? mix(C.ink3, C.guard, shared) : C.ink3 }}>{shared > 0.5 ? "One Ledger for the Whole Dataset" : "Eunomia Dataset"}</div>
      </div>
      <div style={{ display: "flex", gap: 10, alignItems: "center", marginTop: 12, fontFamily: FONT, fontSize: 21, color: C.ink3 }}>
        Uses Public Attributes Only:
        <Chip on={lerp(f, b.sex - 4, b.sex + 8)}>Sex</Chip>
        <Chip on={lerp(f, b.birth - 4, b.birth + 8)}>Birth Date</Chip>
      </div>
      <div style={{ display: "flex", marginTop: 16, paddingBottom: 8, borderBottom: `1.5px solid ${C.ink}`, fontFamily: FONT, fontWeight: 600, fontSize: 20, color: C.ink2 }}>
        <div style={{ width: 120 }}>Released</div><div>Drawn From</div>
      </div>
      {rows.map((r, i) => {
        const p = lerp(f, r.at, r.at + 14, easeOut);
        if (p <= 0) return null;
        const blk = r.block !== undefined ? lerp(f, r.block, r.block + 10, easeOut) : 0;
        const old = i < rows.length - 1 ? dimOld : 0;
        return (
          <div key={i} style={{ display: "flex", alignItems: "center", height: 58, borderBottom: `1px solid ${C.rule}`, opacity: p * (1 - 0.5 * old), transform: `translateY(${(1 - p) * 10}px)` }}>
            <div style={{ width: 120, fontFamily: DISPLAY, fontWeight: 600, fontSize: 32, color: blk ? mix(C.ink, C.held, blk) : C.ink, fontVariantNumeric: "tabular-nums", textDecoration: blk > 0.5 ? "line-through" : undefined, textDecorationThickness: 2 }}>{r.v}</div>
            <div style={{ flex: 1, fontFamily: FONT, fontSize: 26, color: C.ink }}>{r.who}</div>
            {r.block !== undefined && (
              blk > 0
                ? <div style={{ transform: `scale(${1.25 - 0.25 * blk})`, opacity: blk }}><Pill color={C.guard} style={{ background: "#e8f2fa" }}>Blocked</Pill></div>
                : <div style={{ display: "flex", alignItems: "center", gap: 8, fontFamily: FONT, fontSize: 20, color: C.ink3 }}><Spinner size={18} />Checking…</div>
            )}
          </div>
        );
      })}
    </div>
  );
};
const Chip: React.FC<{ on: number; children: React.ReactNode }> = ({ on, children }) => (
  <span style={{ fontFamily: FONT, fontWeight: 600, fontSize: 21, padding: "3px 10px", borderRadius: 6, color: mix(C.ink2, C.paper, on), background: mix(C.mist, C.ink2, on) }}>{children}</span>
);

const GuardGate: React.FC<{ b: B; o: number }> = ({ b, o }) => {
  const f = useCurrentFrame();
  const p = lerp(f, b.m0 + 4, b.m0 + 24, easeOut);
  return (
    <div style={{ position: "absolute", left: TRE_X - 160, top: GATE.y - 44, width: 320, height: 88, borderRadius: 16, background: C.paper, boxShadow: `0 0 0 3px ${C.guard}, 0 18px 40px rgba(0,114,178,0.15)`, display: "flex", alignItems: "center", justifyContent: "center", gap: 14, opacity: p * o, transform: `scale(${0.85 + 0.15 * p})` }}>
      <Mark size={50} at={b.m0 - 40} />
      <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 34, color: C.ink, letterSpacing: "-0.02em" }}>CountGuard</div>
    </div>
  );
};

const Guarded: React.FC<{ b: B }> = ({ b }) => {
  const f = useCurrentFrame();
  const out = lerp(f, b.v05 - 26, b.v05 + 4, easeInOut);
  const tint = 1 - out;
  const led = lerp(f, b.every + 18, b.every + 36, easeOut);
  const moveL = lerp(f, b.v05 - 20, b.v05 + 14, easeInOut);
  const box = { x: LEDGER0.x + (LEDGER1.x - LEDGER0.x) * moveL, y: LEDGER0.y + (LEDGER1.y - LEDGER0.y) * moveL, w: LEDGER0.w + (LEDGER1.w - LEDGER0.w) * moveL };
  const dbX = DB.x + DB.w / 2;
  const rel = [{ v: "413", g: b.every - 2 }, { v: "211", g: b.pub - 16 }];
  const rows: LRow[] = [
    { v: "413", who: "All 2,694 People", at: b.notes + 4 },
    { v: "211", who: "All 1,321 Men", at: b.pub },
    { v: "210", who: "1,320 Men: All but One", at: b.c210 + 6, block: b.blocks },
  ];
  return (
    <AbsoluteFill>
      {tint > 0 && (
        <AbsoluteFill style={{ opacity: tint }}>
          <div style={{ position: "absolute", left: 0, top: 0, width: TRE_X, height: 1080, background: C.inside }} />
          <div style={{ position: "absolute", left: 96, top: 92, fontFamily: FONT, fontWeight: 600, fontSize: 28, color: C.ink2 }}>Trusted Research Environment</div>
          <div style={{ position: "absolute", left: DB.x, top: DB.y }}>
            <Records w={DB.w} />
            <div style={{ textAlign: "center", width: DB.w + 200, marginLeft: -100, marginTop: 18, fontFamily: FONT, fontWeight: 600, fontSize: 28, color: C.ink }}>Patient Records</div>
          </div>
          <div style={{ position: "absolute", left: TRE_X - 3, top: 0, width: 6, height: 1080, background: C.guard }} />
          {/* agents of three projects, one ledger */}
          {AG.map((a, i) => {
            const p = i === 0 ? lerp(f, b.m0 + 10, b.m0 + 28, easeOut) : lerp(f, b.one + 6 + i * 8, b.one + 22 + i * 8, easeOut);
            if (p <= 0) return null;
            const x0 = TRE_X + 160, x1 = 1380;
            return (
              <React.Fragment key={i}>
                <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: p }}>
                  <path d={`M${x0} ${GATE.y} C ${x0 + 120} ${GATE.y}, ${x1 - 160} ${a.y}, ${x1} ${a.y}`} fill="none" stroke={C.ink3} strokeWidth={2} strokeDasharray={i ? "6 6" : undefined} />
                </svg>
                <div style={{ position: "absolute", left: x1, top: a.y - 34, width: 330, height: 68, borderRadius: 14, background: C.paper, boxShadow: "0 10px 30px rgba(16,24,40,0.08), 0 0 0 1px rgba(16,24,40,0.1)", display: "flex", alignItems: "center", gap: 12, padding: "0 18px", opacity: p, transform: `translateX(${(1 - p) * 30}px)` }}>
                  <AgentIcon size={32} />
                  <div style={{ fontFamily: DISPLAY, fontWeight: 600, fontSize: 26, color: C.ink }}>AI Agent</div>
                  <div style={{ fontFamily: FONT, fontSize: 21, color: C.ink3 }}>{a.t}</div>
                </div>
              </React.Fragment>
            );
          })}
          {/* releases cross the gate */}
          {rel.map((r) => {
            const m = lerp(f, r.g, r.g + 34, easeInOut);
            const o = Math.min(lerp(f, r.g, r.g + 6), 1 - lerp(f, r.g + 30, r.g + 40));
            if (o <= 0) return null;
            return <div key={r.v} style={{ position: "absolute", left: dbX + 80 + (1320 - dbX - 80) * m - 50, top: GATE.y - 100 - 26, fontFamily: DISPLAY, fontWeight: 600, fontSize: 44, color: C.ink, opacity: o, fontVariantNumeric: "tabular-nums" }}>{r.v}</div>;
          })}
          {rel.map((r) => <Sfx key={r.v} at={r.g + 16} src="pop" volume={0.25} />)}
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: led }}>
            <path d={`M${TRE_X} ${GATE.y + 44} V${LEDGER0.y}`} stroke={C.guard} strokeWidth={3} />
          </svg>
          <GuardGate b={b} o={1} />
        </AbsoluteFill>
      )}
      {led > 0 && <div style={{ opacity: led }}><LedgerCard b={b} box={box} rows={rows} dimOld={lerp(f, b.c210, b.c210 + 10) * (1 - lerp(f, b.c211 - 30, b.c211))} /></div>}
      <Sfx at={b.m0 + 4} src="block" volume={0.35} />
      <Sfx at={b.notes + 4} src="tick" volume={0.3} />
      <Sfx at={b.pub} src="tick" volume={0.3} />
      <Sfx at={b.blocks} src="block" volume={0.5} />
    </AbsoluteFill>
  );
};

/* ---------- v05, v06: 1,321 men; 211 covers all of them, 210 all but one ---------- */
const GC = 46, GR = 29, SP = 17, GX = 112, GY = 262, DR = 5.1, NMEN = 1321;
const HIM = 17 * GC + 31; // his place in the grid (dots ordered by birth date; illustrative position)
const gx = (i: number) => GX + (i % GC) * SP + SP / 2, gy = (i: number) => GY + Math.floor(i / GC) * SP + SP / 2;
const GW = GC * SP, GH = GR * SP;
const HX = gx(HIM), HY = gy(HIM);
const LIFT = { x: LEDGER1.x + 40, y: 650 };

const Grid: React.FC<{ b: B }> = ({ b }) => {
  const f = useCurrentFrame();
  const appear = (i: number) => lerp(f, b.c211 - 10 + ((i % GC) + Math.floor(i / GC)) * 0.35, b.c211 + 4 + ((i % GC) + Math.floor(i / GC)) * 0.35, easeOut);
  const g211 = lerp(f, b.all - 4, b.all + 14, easeInOut);
  const g210 = lerp(f, b.same - 4, b.same + 12, easeInOut);
  const ring = lerp(f, b.but - 2, b.but + 12, easeOut);
  const lift = lerp(f, b.together, b.together + 26, easeInOut);
  const out = lerp(f, b.stricter - 12, b.stricter + 8, easeInOut);
  const lx = HX + (LIFT.x - HX) * lift, ly = HY + (LIFT.y - HY) * lift;
  const r = DR + (26 - DR) * lift;
  // v06: his diagnosis toggles; nothing else moves
  const sick = 1 - lerp(f, b.healthy - 2, b.healthy + 6);
  const status = lerp(f, b.decision - 6, b.decision + 8) * (1 - out);
  const hole = `M${HX - SP / 2} ${HY - SP / 2}h${SP}v${SP}h${-SP}Z`;
  const rect = `M${GX - 6} ${GY - 6}H${GX + GW + 6}V${GY + GH + 6}H${GX - 6}Z`;
  return (
    <AbsoluteFill style={{ opacity: 1 - out }}>
      <div style={{ position: "absolute", left: GX - 6, top: GY - 62, fontFamily: FONT, fontWeight: 600, fontSize: 28, color: C.ink2, opacity: lerp(f, b.c211 - 6, b.c211 + 10) }}>
        All 1,321 Men in the Data
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {/* the group behind each release, shaded */}
        <path d={rect} fill={C.ink} opacity={0.05 * g211} />
        <path d={rect} fill="none" stroke={C.ink2} strokeWidth={2.5} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - g211} />
        <path d={rect + hole} fillRule="evenodd" fill={C.guard} opacity={0.07 * g210 * (1 - lerp(f, b.blocks, b.blocks + 20))} />
        {Array.from({ length: NMEN }, (_, i) => {
          if (i === HIM) return null;
          const a = appear(i);
          return <circle key={i} cx={gx(i)} cy={gy(i)} r={DR * a} fill={C.ink3} opacity={0.55 + 0.45 * a} />;
        })}
        {/* him */}
        <circle cx={HX} cy={HY} r={(SP / 2 + 3) * ring} fill="none" stroke={C.ink} strokeWidth={2} strokeDasharray="4 4" opacity={ring * (1 - lift)} />
        {lift > 0 && <path d={`M${HX} ${HY} L${lx} ${ly}`} stroke={C.ink3} strokeWidth={1.5} strokeDasharray="4 5" opacity={lift} />}
        <circle cx={lx} cy={ly} r={r * appear(HIM)} fill={lift > 0.5 ? mix(C.ink3, C.leak, sick * lerp(lift, 0.5, 1)) : C.ink3} stroke={C.paper} strokeWidth={lift * 3} />
      </svg>
      {/* labels for the two releases */}
      <div style={{ position: "absolute", left: GX + GW - 340, top: GY + GH + 18, width: 346, textAlign: "right", fontFamily: FONT, fontSize: 22, color: C.ink2, opacity: g211 * (1 - g210) }}>211 Is Drawn From All of Them</div>
      <div style={{ position: "absolute", left: GX + GW - 440, top: GY + GH + 18, width: 446, textAlign: "right", fontFamily: FONT, fontSize: 22, color: C.guard, opacity: g210 * (1 - lift) }}>210 Is Drawn From All but One</div>
      {lift > 0 && (
        <div style={{ position: "absolute", left: LIFT.x + 46, top: LIFT.y - 48, opacity: lift }}>
          <div style={{ fontFamily: DISPLAY, fontWeight: 600, fontSize: 34, color: C.ink }}>Man Born 27 January 1949</div>
          <div style={{ fontFamily: FONT, fontSize: 24, color: C.ink2, marginTop: 6 }}>
            Group of 1<span style={{ opacity: lerp(f, b.fewer - 4, b.fewer + 8), color: C.guard, fontWeight: 600 }}>  ·  Fewer Than 10, So 210 Is Blocked</span>
          </div>
        </div>
      )}
      {/* v06: what the decision may look at */}
      {status > 0 && (
        <div style={{ position: "absolute", left: GX - 6, top: GY + GH + 64, display: "flex", alignItems: "center", gap: 30, opacity: status }}>
          <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 22, color: C.ink3 }}>The Decision Uses</div>
          <Use on={lerp(f, b.pub6 - 4, b.pub6 + 8)} ok>Public Attributes</Use>
          <Use on={lerp(f, b.earlier - 4, b.earlier + 8)} ok>Earlier Releases</Use>
          <Use on={lerp(f, b.earlier + 10, b.earlier + 22)}>Diagnoses: Never</Use>
        </div>
      )}
      {lift > 0.9 && f >= b.same6 - 4 && (
        <div style={{ position: "absolute", left: LIFT.x + 46, top: LIFT.y + 52, fontFamily: FONT, fontWeight: 600, fontSize: 24, color: mix(C.ink3, C.leak, sick) }}>
          {sick > 0.5 ? "If He Has Ulcerative Colitis" : "If He Is Healthy"}
        </div>
      )}
      <Sfx at={b.c211 - 6} src="whoosh_short" volume={0.22} />
      <Sfx at={b.together} src="whoosh_short" volume={0.25} />
      <Sfx at={b.same6 - 4} src="click" volume={0.5} />
      <Sfx at={b.healthy - 2} src="click" volume={0.5} />
    </AbsoluteFill>
  );
};
const Use: React.FC<{ on: number; ok?: boolean; children: React.ReactNode }> = ({ on, ok, children }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 12, opacity: on, transform: `translateX(${(1 - on) * -12}px)` }}>
    {ok ? <Check size={26} p={on} /> : <svg width={26} height={26} viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" stroke={C.ink3} strokeWidth={2.6} strokeLinecap="round" /></svg>}
    <span style={{ fontFamily: FONT, fontWeight: 500, fontSize: 24, color: ok ? C.ink : C.ink3 }}>{children}</span>
  </div>
);

/** v06: the ledger's "Blocked" does not move while his diagnosis flips; then the stricter modes. */
const Same: React.FC<{ b: B }> = ({ b }) => {
  const f = useCurrentFrame();
  const p = lerp(f, b.nothing - 4, b.nothing + 10, easeOut) * (1 - lerp(f, b.stricter - 12, b.stricter + 4));
  return (
    <div style={{ position: "absolute", left: LEDGER1.x + 40, top: 790, display: "flex", alignItems: "center", gap: 12, opacity: p }}>
      <Check size={28} p={p} color={C.guard} />
      <span style={{ fontFamily: FONT, fontWeight: 600, fontSize: 24, color: C.guard }}>Same Decision Either Way</span>
    </div>
  );
};

const MODES = [
  { k: "CG-public", d: "Blocks Any Count That Singles Out Fewer Than 10 People", at: "stricter" },
  { k: "CG-standard", d: "Also Protects Withheld Counts and Small Numbers of Cases", at: "withheld" },
  { k: "CG-strict", d: "Also No Group of 1 to 9 People at All, Plus a Range Check", at: "small" },
] as const;
const Modes: React.FC<{ b: B }> = ({ b }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: GX - 6, top: GY - 62, fontFamily: FONT, fontWeight: 600, fontSize: 28, color: C.ink2, opacity: lerp(f, b.stricter - 4, b.stricter + 10) }}>Three Modes, Each Stricter Than the Last</div>
      {MODES.map((m, i) => {
        const a = m.at === "stricter" ? b.stricter + 4 : m.at === "withheld" ? b.withheld - 6 : b.small - 6;
        const p = lerp(f, a, a + 16, easeOut);
        return (
          <div key={m.k} style={{ position: "absolute", left: GX - 6, top: GY + 10 + i * 150, width: 960, height: 124, borderRadius: 16, background: C.paper, boxShadow: `0 12px 34px rgba(16,24,40,0.07), 0 0 0 ${i === 2 ? 2.5 : 1}px ${i === 2 ? C.guard : "rgba(16,24,40,0.1)"}`, padding: "22px 30px", opacity: p, transform: `translateY(${(1 - p) * 24}px)` }}>
            <div style={{ fontFamily: DISPLAY, fontWeight: 600, fontSize: 32, color: i === 2 ? C.guard : C.ink }}>{m.k}</div>
            <div style={{ fontFamily: FONT, fontSize: 24, color: C.ink2, marginTop: 8 }}>{m.d}</div>
          </div>
        );
      })}
      {MODES.map((m, i) => <Sfx key={i} at={m.at === "stricter" ? b.stricter + 4 : m.at === "withheld" ? b.withheld - 6 : b.small - 6} src="tick" volume={0.3} />)}
    </AbsoluteFill>
  );
};

export const Mechanism: React.FC = () => {
  const f = useCurrentFrame();
  const b = beats();
  return (
    <AbsoluteFill>
      {f < b.m0 + 30 && <Stage b={b} />}
      {f >= b.m0 - 2 && <Guarded b={b} />}
      {f >= b.c211 - 16 && f < b.stricter + 12 && <Grid b={b} />}
      {f >= b.nothing - 6 && <Same b={b} />}
      {f >= b.stricter - 8 && <Modes b={b} />}
    </AbsoluteFill>
  );
};
