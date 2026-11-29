import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont as loadDisplay } from "@remotion/google-fonts/SpaceGrotesk";
import { loadFont as loadBody } from "@remotion/google-fonts/Inter";

const { fontFamily: DISPLAY } = loadDisplay("normal", { weights: ["700"], subsets: ["latin", "latin-ext"] });
const { fontFamily: BODY } = loadBody("normal", { weights: ["800", "900"], subsets: ["latin", "latin-ext"] });

export type TWord = { text: string; start: number; end: number; key?: boolean };
export type Overlay =
  | { type: "hook"; start: number; end: number; text: string }
  | { type: "chips"; start: number; end: number; items: { label: string; at: number }[]; title?: string }
  | { type: "vs"; start: number; end: number; left: string; right: string; leftAt: number; rightAt: number }
  | { type: "quote"; start: number; end: number; text: string };

export type TalkProps = {
  fps: number;
  duration: number;
  speechEnd: number;
  video: string;
  music: string | null;
  accent: string;
  handle: string;
  words: TWord[];
  zooms: number[]; // instantes de corte/zoom
  overlays: Overlay[];
  cta: string;
};

const INK = "#FFFFFF";
const BG = "#07090F";

/* ---------- vídeo com zoom que alterna a cada frase (punch-in) ---------- */
const Camera: React.FC<{ src: string; zooms: number[]; speechEnd: number }> = ({ src, zooms, speechEnd }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  let idx = 0;
  for (let i = 0; i < zooms.length; i++) if (t >= zooms[i]) idx = i;
  const base = idx % 3 === 0 ? 1.0 : idx % 3 === 1 ? 1.14 : 1.07;
  const since = (t - zooms[idx]) * fps;
  const ease = interpolate(since, [0, 4], [0.97, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const drift = 1 + 0.012 * Math.sin(t / 2.5);
  const scale = base * drift / ease;
  const end = Math.round(speechEnd * fps);
  return (
    <AbsoluteFill style={{ transform: `scale(${scale})`, transformOrigin: "50% 35%" }}>
      <OffthreadVideo src={staticFile(src)} endAt={end} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

/* ---------- legendas palavra a palavra ---------- */
type Chunk = { words: TWord[]; start: number; end: number };
function chunks(words: TWord[]): Chunk[] {
  const out: Chunk[] = [];
  let cur: TWord[] = [];
  for (const w of words) {
    cur.push(w);
    if (cur.length >= 3 || /[.,!?;:]$/.test(w.text)) {
      out.push({ words: cur, start: cur[0].start, end: cur[cur.length - 1].end });
      cur = [];
    }
  }
  if (cur.length) out.push({ words: cur, start: cur[0].start, end: cur[cur.length - 1].end });
  for (let i = 0; i < out.length - 1; i++) out[i].end = Math.min(out[i + 1].start, out[i].end + 0.5);
  return out;
}

const Captions: React.FC<{ words: TWord[]; accent: string }> = ({ words, accent }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const cs = React.useMemo(() => chunks(words), [words]);
  const c = cs.find((x) => t >= x.start - 0.04 && t < x.end);
  if (!c) return null;
  const pop = spring({ frame: (t - c.start) * fps, fps, config: { damping: 13, stiffness: 240 } });
  return (
    <div
      style={{
        position: "absolute",
        left: 70,
        right: 170,
        top: 1210,
        textAlign: "center",
        fontFamily: BODY,
        fontWeight: 900,
        fontSize: 74,
        lineHeight: 1.12,
        textTransform: "uppercase",
        transform: `scale(${0.88 + 0.12 * pop})`,
      }}
    >
      {c.words.map((w, i) => {
        const active = t >= w.start - 0.02 && t < w.end + 0.06;
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              margin: "0 0.16em",
              padding: "0 0.1em",
              borderRadius: 12,
              color: active ? BG : w.key ? accent : INK,
              background: active ? accent : "transparent",
              transform: active ? "scale(1.06) rotate(-1.2deg)" : "none",
              textShadow: active ? "none" : "0 0 2px #000, 0 4px 18px rgba(0,0,0,.85), 0 0 40px rgba(0,0,0,.5)",
              WebkitTextStroke: active ? "0" : "2px rgba(0,0,0,.35)",
            }}
          >
            {w.text.replace(/[.,;:]$/, "")}
          </span>
        );
      })}
    </div>
  );
};

/* ---------- grafismos ---------- */
const Card: React.FC<{ children: React.ReactNode; accent: string; frame: number; out: number }> = ({ children, accent, frame, out }) => {
  const { fps } = useVideoConfig();
  const p = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const o = interpolate(out, [0, 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div
      style={{
        position: "absolute",
        top: 270,
        left: 70,
        right: 170,
        opacity: Math.min(p, o),
        transform: `translateY(${(1 - p) * -40}px)`,
        background: "rgba(7,9,15,.78)",
        border: `2px solid ${accent}`,
        borderRadius: 30,
        padding: "26px 32px",
        boxShadow: "0 20px 60px rgba(0,0,0,.45)",
      }}
    >
      {children}
    </div>
  );
};

const OverlayView: React.FC<{ o: Overlay; accent: string }> = ({ o, accent }) => {
  const f = useCurrentFrame(); // relativo a o.start
  const { fps } = useVideoConfig();
  const t = o.start + f / fps;
  const out = (o.end - t) * fps;
  if (o.type === "hook" || o.type === "quote") {
    return (
      <Card accent={accent} frame={f} out={out}>
        <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: o.type === "hook" ? 66 : 58, lineHeight: 1.08, color: INK, letterSpacing: "-0.02em" }}>
          {o.text}
        </div>
      </Card>
    );
  }
  if (o.type === "chips") {
    return (
      <Card accent={accent} frame={f} out={out}>
        {o.title && <div style={{ fontFamily: BODY, fontWeight: 800, fontSize: 30, letterSpacing: "0.12em", color: accent, marginBottom: 18 }}>{o.title}</div>}
        <div style={{ display: "flex", flexWrap: "wrap", gap: 16 }}>
          {o.items.map((it, i) => {
            const p = spring({ frame: (t - it.at) * fps, fps, config: { damping: 12, stiffness: 220 } });
            return (
              <div
                key={i}
                style={{
                  opacity: t >= it.at - 0.05 ? p : 0,
                  transform: `scale(${0.6 + 0.4 * p})`,
                  background: accent,
                  color: BG,
                  fontFamily: DISPLAY,
                  fontWeight: 700,
                  fontSize: 44,
                  borderRadius: 18,
                  padding: "12px 22px",
                }}
              >
                🤖 {it.label}
              </div>
            );
          })}
        </div>
      </Card>
    );
  }
  // vs
  const pl = spring({ frame: (t - o.leftAt) * fps, fps, config: { damping: 12, stiffness: 200 } });
  const pr = spring({ frame: (t - o.rightAt) * fps, fps, config: { damping: 12, stiffness: 200 } });
  const box = (txt: string, p: number, on: boolean, hi: boolean) => (
    <div
      style={{
        flex: 1,
        opacity: on ? p : 0,
        transform: `scale(${0.6 + 0.4 * p})`,
        textAlign: "center",
        background: hi ? accent : "rgba(255,255,255,.1)",
        color: hi ? BG : INK,
        borderRadius: 24,
        padding: "24px 10px",
        fontFamily: DISPLAY,
        fontWeight: 700,
        fontSize: 64,
      }}
    >
      {txt}
    </div>
  );
  return (
    <Card accent={accent} frame={f} out={out}>
      <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
        {box(o.left, pl, t >= o.leftAt - 0.05, true)}
        <div style={{ fontFamily: BODY, fontWeight: 900, fontSize: 40, color: INK, opacity: t >= o.rightAt - 0.05 ? 1 : 0 }}>vs</div>
        {box(o.right, pr, t >= o.rightAt - 0.05, false)}
      </div>
    </Card>
  );
};

/* ---------- cartão final ---------- */
const EndCard: React.FC<{ accent: string; handle: string; cta: string }> = ({ accent, handle, cta }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f, fps, config: { damping: 14, stiffness: 160 } });
  const pulse = 1 + 0.035 * Math.sin(f / 4);
  return (
    <AbsoluteFill style={{ background: `rgba(7,9,15,${0.82 * p})`, justifyContent: "center", alignItems: "center", padding: "0 170px 200px 70px" }}>
      <div style={{ transform: `scale(${0.8 + 0.2 * p})`, opacity: p, textAlign: "center" }}>
        <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 72, lineHeight: 1.1, color: INK, letterSpacing: "-0.02em" }}>{cta}</div>
        <div
          style={{
            marginTop: 48,
            display: "inline-block",
            background: accent,
            color: BG,
            fontFamily: DISPLAY,
            fontWeight: 700,
            fontSize: 54,
            borderRadius: 26,
            padding: "22px 40px",
            transform: `scale(${pulse})`,
          }}
        >
          Segue {handle}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const Talk: React.FC<TalkProps> = (p) => {
  const { fps, durationInFrames } = useVideoConfig();
  const endFrom = Math.round(p.speechEnd * fps);
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: BG }}>
      <Camera src={p.video} zooms={p.zooms} speechEnd={p.speechEnd} />
      {/* escurecer levemente o fundo da zona das legendas para ler melhor */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, transparent 55%, rgba(0,0,0,.35) 75%, transparent 92%)" }} />
      {p.overlays.map((o, i) => (
        <Sequence key={i} from={Math.round(o.start * fps)} durationInFrames={Math.max(1, Math.round((o.end - o.start) * fps))}>
          <OverlayView o={o} accent={p.accent} />
        </Sequence>
      ))}
      <Captions words={p.words} accent={p.accent} />
      <div style={{ position: "absolute", top: 0, left: 0, height: 10, width: `${(f / durationInFrames) * 100}%`, background: p.accent }} />
      <Sequence from={endFrom}>
        <EndCard accent={p.accent} handle={p.handle} cta={p.cta} />
      </Sequence>
      {p.music && (
        <Audio
          src={staticFile(p.music)}
          volume={(fr) => 0.09 * interpolate(fr, [0, 15, durationInFrames - 30, durationInFrames], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
        />
      )}
    </AbsoluteFill>
  );
};
