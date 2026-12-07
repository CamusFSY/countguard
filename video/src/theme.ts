import { continueRender, delayRender, staticFile } from "remotion";

/* Same identity as the console: colour only for status (Okabe-Ito); Inter for text, Inter Display for large type,
   JetBrains Mono for the agent's own words and SQL. */
export const C = {
  paper: "#ffffff",
  mist: "#f5f7f9",
  inside: "#eef3f7",     // inside the trusted research environment
  ink: "#1b1f24", ink2: "#4a5260", ink3: "#868d98", rule: "#dfe3e8",
  guard: "#0072b2",      // blocked by CountGuard
  leak: "#d55e00",       // learned by the attacker
  release: "#007a5a",    // released
  held: "#868d98",       // below 10, withheld
  // the dark cold open
  night: "#0b0f14", night2: "#141a22", nightRule: "#252d38", dim: "#8a94a3", faint: "#5b6573",
  releaseN: "#3fbf8f", heldN: "#7d8794", leakN: "#ff7a2e", guardN: "#4aa8e8",
};
export const FONT = "'Inter', 'Liberation Sans', Arial, sans-serif";
export const DISPLAY = "'Inter Display', 'Inter', 'Liberation Sans', Arial, sans-serif";
export const MONO = "'JetBrains Mono', 'DejaVu Sans Mono', monospace";

const handle = delayRender("fonts");
const face = (family: string, file: string, weight: string, style = "normal") =>
  new FontFace(family, `url(${staticFile(`fonts/${file}`)})`, { weight, style }).load();
Promise.all([
  face("Inter", "Inter-Regular.otf", "400"),
  face("Inter", "Inter-Italic.otf", "400", "italic"),
  face("Inter", "Inter-Medium.otf", "500"),
  face("Inter", "Inter-SemiBold.otf", "600"),
  face("Inter", "Inter-Bold.otf", "700"),
  face("Inter Display", "InterDisplay-SemiBold.otf", "600"),
  face("Inter Display", "InterDisplay-Bold.otf", "700"),
  face("JetBrains Mono", "JetBrainsMono-Regular.ttf", "400"),
  face("JetBrains Mono", "JetBrainsMono-Medium.ttf", "500"),
]).then((fs) => { fs.forEach((f) => document.fonts.add(f)); continueRender(handle); }).catch(() => continueRender(handle));
