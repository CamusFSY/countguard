import React from "react";
import { Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import states from "../../public/ui4/states.json";
import { C } from "../theme";
import { clamp, easeInOut, easeOut, lerp } from "./ui";

type Box = { x: number; y: number; w: number; h: number };
type State = { w: number; h: number; boxes: Record<string, Box> };
const DATA = states as unknown as { viewport: { w: number; h: number }; states: Record<string, State> };
const ST = DATA.states;
const VW = DATA.viewport.w, VH = DATA.viewport.h;
const CHROME = 0; // R30: no browser bar (no address shown); the console's own top bar heads the window

export type Shot = { at: number; state: string };
/** A camera key: the whole page top (default), a box or region to fit, or an exact view rectangle (x, y, width in page px). */
export type Cam = { at: number; box?: string | string[]; region?: Box; view?: { x: number; y: number; w: number }; state?: string; pad?: number; zoomMax?: number; zoomMin?: number; dur?: number };
export type Spot = { at: number; until: number; box: string | string[]; state?: string; pad?: number };
export type Click = { at: number; box: string; state?: string; dx?: number; dy?: number };
/** An element lifted out of the page and enlarged (scale = screen px per page px), so small details are read whole. */
export type Lift = { at: number; until: number; box?: string | string[]; region?: Box; state?: string; scale: number; cx?: number; cy?: number };

const stateAt = (shots: Shot[], f: number) => [...shots].reverse().find((s) => s.at <= f) ?? shots[0];
const boxOf = (state: string, name: string | string[]): Box => {
  const names = Array.isArray(name) ? name : [name];
  const bs = names.map((n) => ST[state].boxes[n]).filter(Boolean);
  if (bs.length !== names.length) throw new Error(`missing box ${names.join(",")} in ${state}`);
  const x0 = Math.min(...bs.map((b) => b.x)), y0 = Math.min(...bs.map((b) => b.y));
  const x1 = Math.max(...bs.map((b) => b.x + b.w)), y1 = Math.max(...bs.map((b) => b.y + b.h));
  return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
};

const fit = (state: string, c: Cam) => {
  const page = ST[state];
  if (c.view) {
    const zoom = VW / c.view.w;
    return { cx: c.view.x + c.view.w / 2, cy: c.view.y + VH / zoom / 2, zoom };
  }
  if (!c.box && !c.region) return { cx: VW / 2, cy: VH / 2, zoom: 1 };
  const b = c.region ?? boxOf(state, c.box!);
  const pad = c.pad ?? 48;
  // the whole box always fits (zoom may go below 1 for a tall box); the view stays on the page where it can
  const zoom = Math.max(c.zoomMin ?? 0.6, Math.min(c.zoomMax ?? 1.9, VW / (b.w + 2 * pad), VH / (b.h + 2 * pad)));
  const vw = VW / zoom, vh = VH / zoom;
  const cx = vw >= page.w ? page.w / 2 : Math.min(Math.max(b.x + b.w / 2, vw / 2), page.w - vw / 2);
  const cy = vh >= page.h ? page.h / 2 : Math.min(Math.max(b.y + b.h / 2, vh / 2), page.h - vh / 2);
  return { cx, cy, zoom };
};

export const Console: React.FC<{
  x: number; y: number; width: number; shots: Shot[]; cams: Cam[]; spots?: Spot[]; clicks?: Click[]; lifts?: Lift[]; enter?: number; exit?: number;
}> = ({ x, y, width, shots, cams, spots = [], clicks = [], lifts = [], enter, exit }) => {
  const f = useCurrentFrame();
  const scale0 = width / VW;
  const height = width * (VH / VW);

  // camera: eased moves between keys; zoom is interpolated in log space so a move feels even
  const ci = cams.reduce((k, c, i) => (c.at <= f ? i : k), 0);
  const cur = cams[ci], prev = cams[Math.max(0, ci - 1)];
  const sCur = cur.state ?? stateAt(shots, cur.at).state, sPrev = prev.state ?? stateAt(shots, prev.at).state;
  const a = fit(sPrev, prev), b = fit(sCur, cur);
  const p = ci === 0 ? 1 : lerp(f, cur.at, cur.at + (cur.dur ?? 30), easeInOut);
  const zoom = Math.exp(Math.log(a.zoom) + (Math.log(b.zoom) - Math.log(a.zoom)) * p);
  const cam = { cx: a.cx + (b.cx - a.cx) * p, cy: a.cy + (b.cy - a.cy) * p, zoom };
  const s = cam.zoom * scale0;
  const left = cam.cx - VW / cam.zoom / 2, top = cam.cy - VH / cam.zoom / 2;
  const toScreen = (bx: Box) => ({ x: (bx.x - left) * s, y: (bx.y - top) * s, w: bx.w * s, h: bx.h * s });
  const curState = stateAt(shots, f).state;

  // page states cross-fade briefly
  const si = shots.reduce((k, sh, i) => (sh.at <= f ? i : k), 0);
  const fade = si === 0 ? 1 : lerp(f, shots[si].at, shots[si].at + 7);
  const visible = si > 0 && fade < 1 ? [shots[si - 1], shots[si]] : [shots[si]];

  // window entrance / exit
  const inP = enter === undefined ? 1 : lerp(f, enter, enter + 34);
  const outP = exit === undefined ? 0 : lerp(f, exit, exit + 24, easeInOut);
  const winStyle: React.CSSProperties = {
    position: "absolute", left: x, top: y, width, opacity: Math.min(1, inP * 1.4) * (1 - outP),
    transform: `perspective(2400px) translateY(${(1 - inP) * 90 - outP * 40}px) rotateX(${(1 - inP) * 8}deg) scale(${0.96 + 0.04 * inP - 0.03 * outP})`,
    transformOrigin: "50% 100%",
  };

  // spotlight: a light veil over everything else and a thin outline (no dark overlay)
  const spot = spots.find((sp) => f >= sp.at && f < sp.until + 14);
  let spotEl: React.ReactNode = null;
  if (spot) {
    const so = Math.min(lerp(f, spot.at, spot.at + 12), 1 - lerp(f, spot.until, spot.until + 14));
    const r = toScreen(boxOf(spot.state ?? curState, spot.box));
    const pad = (spot.pad ?? 10) * s;
    spotEl = (
      <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: so, pointerEvents: "none" }}>
        <defs>
          <mask id="hole">
            <rect width={width} height={height} fill="white" />
            <rect x={r.x - pad} y={r.y - pad} width={r.w + 2 * pad} height={r.h + 2 * pad} rx={10} fill="black" />
          </mask>
        </defs>
        <rect width={width} height={height} fill="rgba(245,247,249,0.62)" mask="url(#hole)" />
        <rect x={r.x - pad} y={r.y - pad} width={r.w + 2 * pad} height={r.h + 2 * pad} rx={10} fill="none" stroke={C.ink} strokeWidth={2} />
      </svg>
    );
  }

  // lifted details: the element grows out of the page into a card
  const lift = lifts.find((l) => f >= l.at && f < l.until + 14);
  let liftEl: React.ReactNode = null, veil = 0;
  if (lift) {
    const st = lift.state ?? curState;
    const pg = 6;
    const bx = lift.region ?? boxOf(st, lift.box!);
    const src = { x: bx.x - pg, y: bx.y - pg, w: bx.w + 2 * pg, h: bx.h + 2 * pg };
    const r0 = toScreen(src);
    r0.y += CHROME;
    const w1 = src.w * lift.scale, h1 = src.h * lift.scale;
    const m = 24;
    const cx = Math.min(Math.max(lift.cx ?? r0.x + r0.w / 2, w1 / 2 + m), width - w1 / 2 - m);
    const cy = Math.min(Math.max(lift.cy ?? r0.y + r0.h / 2, CHROME + h1 / 2 + m), CHROME + height - h1 / 2 - m);
    const lp = lerp(f, lift.at, lift.at + 18, easeOut) * (1 - lerp(f, lift.until, lift.until + 14, easeInOut));
    veil = lp;
    const R = { x: r0.x + (cx - w1 / 2 - r0.x) * lp, y: r0.y + (cy - h1 / 2 - r0.y) * lp, w: r0.w + (w1 - r0.w) * lp, h: r0.h + (h1 - r0.h) * lp };
    const k = R.w / src.w;
    liftEl = (
      <div style={{ position: "absolute", left: R.x, top: R.y, width: R.w, height: R.h, overflow: "hidden", borderRadius: 4 + 10 * lp, background: C.paper, boxShadow: `0 ${30 * lp}px ${70 * lp}px rgba(16,24,40,${0.22 * lp}), 0 0 0 1px rgba(16,24,40,${0.1 * lp})` }}>
        <Img src={staticFile(`ui4/${st}.jpg`)} style={{ position: "absolute", left: -src.x * k, top: -src.y * k, width: ST[st].w * k, height: ST[st].h * k, maxWidth: "none" }} />
      </div>
    );
  }

  // cursor: glides between click targets, presses, ripples; hidden while idle
  let cursor: React.ReactNode = null;
  if (clicks.length) {
    const ki = clicks.reduce((k, c, i) => (c.at - 20 <= f ? i : k), -1);
    const vis = ki < 0 ? 0 : Math.min(lerp(f, clicks[ki].at - 26, clicks[ki].at - 18), 1 - lerp(f, clicks[ki].at + 40, clicks[ki].at + 54));
    if (ki >= 0 && vis > 0) {
      const c = clicks[ki], pc = clicks[Math.max(0, ki - 1)];
      const pt = (ck: Click) => { const st = ck.state ?? stateAt(shots, ck.at).state; const bx = boxOf(st, ck.box); return toScreen({ x: bx.x + bx.w / 2 + (ck.dx ?? 0), y: bx.y + bx.h / 2 + (ck.dy ?? 0), w: 0, h: 0 }); };
      const B = pt(c);
      const A0 = ki === 0 ? { x: width * 0.62, y: height * 0.75 } : pt(pc);
      // start where the cursor would still be visible
      const A = { x: Math.min(Math.max(A0.x, 0), width), y: Math.min(Math.max(A0.y, 0), height) };
      const mv = lerp(f, c.at - 20, c.at - 1, easeInOut);
      const cx = A.x + (B.x - A.x) * mv, cy = A.y + (B.y - A.y) * mv;
      const press = f >= c.at && f < c.at + 6 ? 0.86 : 1;
      const rip = interpolate(f, [c.at, c.at + 16], [0, 1], clamp);
      cursor = (
        <div style={{ opacity: vis }}>
          {f >= c.at && rip < 1 && <div style={{ position: "absolute", left: cx - 24 * rip, top: cy - 24 * rip, width: 48 * rip, height: 48 * rip, borderRadius: 99, background: C.guard, opacity: 0.25 * (1 - rip) }} />}
          <svg width={28} height={28} viewBox="0 0 24 24" style={{ position: "absolute", left: cx - 3, top: cy - 2, transform: `scale(${press})`, transformOrigin: "3px 2px", filter: "drop-shadow(0 2px 3px rgba(0,0,0,0.25))" }}>
            <path d="M3 2l15 9.5-6.6 1.4 3.9 7.4-3 1.5-3.8-7.5L3 19z" fill={C.ink} stroke="#fff" strokeWidth={1.4} strokeLinejoin="round" />
          </svg>
        </div>
      );
    }
  }

  return (
    <div style={winStyle}>
      <div style={{ borderRadius: 16, overflow: "hidden", background: C.paper, boxShadow: "0 36px 80px rgba(16,24,40,0.14), 0 6px 18px rgba(16,24,40,0.06), 0 0 0 1px rgba(16,24,40,0.08)" }}>
        <div style={{ position: "relative", width, height, overflow: "hidden" }}>
          {visible.map((sh, i) => (
            <div key={sh.state + i} style={{ position: "absolute", left: 0, top: 0, transformOrigin: "0 0", transform: `translate(${-left * s}px, ${-top * s}px) scale(${s})`, opacity: i === visible.length - 1 ? fade : 1 }}>
              <Img src={staticFile(`ui4/${sh.state}.jpg`)} style={{ width: VW, height: ST[sh.state].h, display: "block" }} />
            </div>
          ))}
          {spotEl}
          {veil > 0 && <div style={{ position: "absolute", inset: 0, background: "rgba(245,247,249,0.6)", opacity: veil }} />}
          {cursor}
        </div>
      </div>
      {liftEl}
    </div>
  );
};

export const consoleHeight = (width: number) => CHROME + width * (VH / VW);
