import durs from "./narration_durations.json";
import words from "./words.json";
import captions from "./captions.json";

export const FPS = 30;
export const OVERLAP = 15; // frames of cross-transition between scenes
export type Seg = keyof typeof durs;
type Part = { gap: number } | { seg: Seg };
type SceneDef = { id: string; parts: Part[]; tail: number };

/* R30: the cold open is the recorded session alone, with no narration, and the name comes at COLD seconds; what the
   viewer saw is explained after the title. Gaps between narration clips are longer than in R29, for a calmer pace. */
export const COLD = 14.6;
const DEFS: SceneDef[] = [
  { id: "cold", parts: [{ gap: COLD }], tail: 0 },
  { id: "title", parts: [{ gap: 1.6 }, { seg: "v02_title" }], tail: 1.6 },
  { id: "problem", parts: [{ gap: 0.8 }, { seg: "v03_problem" }], tail: 1.4 },
  { id: "mech", parts: [{ gap: 0.8 }, { seg: "v04_ledger" }, { gap: 1.5 }, { seg: "v05_block" }, { gap: 1.4 }, { seg: "v06_public" }], tail: 1.8 },
  { id: "demo", parts: [{ gap: 2.2 }, { seg: "v07_agent" }, { gap: 1.5 }, { seg: "v08_replay" }, { gap: 2.0 }, { seg: "v09_tour" }], tail: 2.0 },
  { id: "results", parts: [{ gap: 1.2 }, { seg: "v10_results" }], tail: 2.6 },
  { id: "outro", parts: [{ gap: 2.8 }, { seg: "v11_outro" }], tail: 6.0 },
];

export type Scene = { id: string; start: number; dur: number; narr: { seg: Seg; from: number; dur: number }[] };
const f = (s: number) => Math.round(s * FPS);

export const SCENES: Scene[] = (() => {
  let t = 0;
  return DEFS.map((d) => {
    let local = 0;
    const narr: Scene["narr"] = [];
    for (const p of d.parts) {
      if ("gap" in p) local += f(p.gap);
      else {
        const n = f(durs[p.seg]);
        narr.push({ seg: p.seg, from: local, dur: n });
        local += n;
      }
    }
    const dur = local + f(d.tail);
    const s = { id: d.id, start: t, dur, narr };
    t += dur;
    return s;
  });
})();

export const TOTAL = SCENES[SCENES.length - 1].start + SCENES[SCENES.length - 1].dur;
export const scene = (id: string) => SCENES.find((s) => s.id === id)!;

const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9']/g, "");

/** Frame (relative to the scene start) at which `word` is spoken in narration `seg` (nth occurrence). */
export const beat = (sceneId: string, seg: Seg, word: string, nth = 0, end = false): number => {
  const sc = scene(sceneId);
  const n = sc.narr.find((x) => x.seg === seg)!;
  const list = (words as Record<string, { w: string; s: number; e: number }[]>)[seg];
  const hits = list.filter((x) => norm(x.w).startsWith(norm(word)));
  const h = hits[Math.min(nth, hits.length - 1)];
  if (!h) throw new Error(`word ${word} not in ${seg}`);
  return n.from + f(end ? h.e : h.s);
};

/** Frame (relative to the scene start) where narration `seg` begins. */
export const narrStart = (sceneId: string, seg: Seg) => scene(sceneId).narr.find((x) => x.seg === seg)!.from;

// the closing line is set in type on screen, so it gets no caption bar
export const CAPTIONS = SCENES.flatMap((sc) =>
  sc.narr.filter((n) => n.seg !== "v11_outro").flatMap((n) =>
    (captions as Record<string, { text: string; s: number; e: number }[]>)[n.seg].map((c) => ({
      text: c.text,
      from: sc.start + n.from + f(c.s),
      to: sc.start + n.from + f(c.e) + 6,
    })),
  ),
);

export const NARRATION = SCENES.flatMap((sc) => sc.narr.map((n) => ({ seg: n.seg, from: sc.start + n.from, dur: n.dur })));

/** Absolute frame at which `word` is spoken (nth occurrence) in narration `seg` of scene `sceneId`. */
export const at = (sceneId: string, seg: Seg, word: string, nth = 0, end = false) => scene(sceneId).start + beat(sceneId, seg, word, nth, end);
export const startOf = (id: string) => scene(id).start;
export const endOf = (id: string) => scene(id).start + scene(id).dur;
