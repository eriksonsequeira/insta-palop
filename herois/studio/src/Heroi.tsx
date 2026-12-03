import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  random,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont as loadLilita } from "@remotion/google-fonts/LilitaOne";
import { loadFont as loadFredoka } from "@remotion/google-fonts/Fredoka";

const { fontFamily: LILITA } = loadLilita();
const { fontFamily: FREDOKA } = loadFredoka("normal", { weights: ["500", "700"] });

export const C = {
  ochre: "#E8A33D",
  gold: "#F7C948",
  terra: "#C4502A",
  indigo: "#262A66",
  ink: "#1A0F08",
  cream: "#FFF4DE",
};

export type Word = { w: string; s: number; e: number };
export type Cena = {
  img: string;
  ano: string | null;
  from: number; // frames
  dur: number; // frames
  voz: string;
  vozDelay: number; // frames
  words: Word[]; // segundos relativos à voz
};
export type HeroiProps = {
  heroi: string;
  datas: string;
  paises: string;
  episodio: number;
  serie: string;
  conta: string;
  proximo: string;
  abertura?: string;
  impacto?: string | null;
  cta: string | null;
  musica: string | null;
  cenas: Cena[];
};

/* ---------- padrão de tecido (faixas tipo kente / bogolan) ---------- */
const Faixa: React.FC<{ h: number; seed: string }> = ({ h, seed }) => {
  const cols = [C.ochre, C.indigo, C.terra, C.gold, C.ink];
  const blocks = Array.from({ length: 14 }, (_, i) => i);
  return (
    <div style={{ display: "flex", width: "100%", height: h }}>
      {blocks.map((i) => {
        const c = cols[Math.floor(random(seed + i) * cols.length)];
        const zig = random(seed + "z" + i) > 0.5;
        return (
          <div key={i} style={{ flex: 1, background: c, position: "relative", overflow: "hidden" }}>
            {zig ? (
              <svg width="100%" height="100%" viewBox="0 0 40 40" preserveAspectRatio="none">
                <path d="M0 30 L10 10 L20 30 L30 10 L40 30" stroke={C.cream} strokeWidth={3} fill="none" opacity={0.85} />
              </svg>
            ) : (
              <svg width="100%" height="100%" viewBox="0 0 40 40" preserveAspectRatio="none">
                <rect x="14" y="6" width="12" height="28" fill={C.cream} opacity={0.18} />
                <rect x="17" y="12" width="6" height="16" fill={C.ink} opacity={0.5} />
              </svg>
            )}
          </div>
        );
      })}
    </div>
  );
};

/* ---------- transição: faixas de tecido que varrem o ecrã ---------- */
const Transicao: React.FC<{ seed: string }> = ({ seed }) => {
  const f = useCurrentFrame();
  const n = 9;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: n }, (_, i) => {
        const d = i * 1.2;
        // entra 0..11, sai 11..22
        const x = interpolate(f - d, [0, 10, 12, 22], [-120, 0, 0, 120], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 0,
              top: `${(i * 100) / n}%`,
              width: "100%",
              height: `${100 / n + 0.5}%`,
              transform: `translateX(${i % 2 ? -x : x}%)`,
            }}
          >
            <Faixa h={1920 / n + 10} seed={seed + i} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/* ---------- imagem com movimento de câmara ---------- */
const Plano: React.FC<{ src: string; dur: number; idx: number }> = ({ src, dur, idx }) => {
  const f = useCurrentFrame();
  const p = f / Math.max(dur, 1);
  const zoomIn = idx % 3 !== 1;
  const s = zoomIn ? interpolate(p, [0, 1], [1.08, 1.22]) : interpolate(p, [0, 1], [1.24, 1.1]);
  const dir = idx % 2 ? 1 : -1;
  const tx = interpolate(p, [0, 1], [-2.2 * dir, 2.2 * dir]);
  const ty = interpolate(p, [0, 1], [1.5, -1.5]);
  const rot = Math.sin(f / 40) * 0.25;
  // 1.ª cena: entra com um "soco" de zoom e um tremor curto (prende o olhar no primeiro segundo)
  const punch = idx === 0 ? interpolate(f, [0, 10], [0.35, 0], { extrapolateRight: "clamp", easing: (x) => 1 - Math.pow(1 - x, 3) }) : 0;
  const shake = idx === 0 && f < 14 ? Math.sin(f * 2.3) * (14 - f) * 0.9 : 0;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: C.ink }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `translate(${shake}px, ${-shake * 0.6}px) scale(${s + punch}) translate(${tx}%, ${ty}%) rotate(${rot}deg)`,
        }}
      />
    </AbsoluteFill>
  );
};

/* ---------- grão de papel + vinheta + partículas ---------- */
const Atmosfera: React.FC = () => {
  const f = useCurrentFrame();
  const seed = Math.floor(f / 2) % 8;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 50% 42%, rgba(0,0,0,0) 45%, rgba(20,8,0,0.55) 100%)," +
            "linear-gradient(180deg, rgba(20,8,0,0.35) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 52%, rgba(20,8,0,0.62) 100%)",
        }}
      />
      {Array.from({ length: 26 }, (_, i) => {
        const x = random("x" + i) * 1080;
        const sp = 0.4 + random("s" + i) * 0.9;
        const y = ((random("y" + i) * 1920 - f * sp * 2.2) % 1920 + 1920) % 1920;
        const r = 2 + random("r" + i) * 5;
        const o = 0.25 + 0.35 * Math.sin(f / 18 + i);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x + Math.sin(f / 30 + i) * 18,
              top: y,
              width: r,
              height: r,
              borderRadius: "50%",
              background: C.gold,
              opacity: o,
              filter: "blur(1px)",
              boxShadow: `0 0 ${r * 3}px ${C.gold}`,
            }}
          />
        );
      })}
      <svg width="1080" height="1920" style={{ position: "absolute", opacity: 0.16, mixBlendMode: "overlay" }}>
        <filter id={`g${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={seed} />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

/* ---------- legendas palavra a palavra ---------- */
function blocos(words: Word[]): Word[][] {
  const out: Word[][] = [];
  let cur: Word[] = [];
  for (const w of words) {
    cur.push(w);
    const fim = /[.,:;!?]$/.test(w.w);
    if (cur.length >= 3 || fim) {
      out.push(cur);
      cur = [];
    }
  }
  if (cur.length) out.push(cur);
  return out;
}

const Legenda: React.FC<{ words: Word[]; delay: number }> = ({ words, delay }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (f - delay) / fps;
  if (t < 0 || !words.length || t > words[words.length - 1].e + 0.35) return null;
  const bs = blocos(words);
  let bi = bs.findIndex((b, i) => t < (bs[i + 1]?.[0].s ?? Infinity));
  if (bi < 0) bi = bs.length - 1;
  const b = bs[bi];
  const ini = b[0].s;
  const pop = spring({ frame: Math.round((t - ini) * fps), fps, config: { damping: 12, stiffness: 220 } });
  return (
    <div
      style={{
        position: "absolute",
        top: 1180,
        left: 70,
        right: 70,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        gap: "0 22px",
        transform: `scale(${0.85 + 0.15 * pop}) translateY(${(1 - pop) * 30}px)`,
      }}
    >
      {b.map((w, i) => {
        const ativo = t >= w.s && t < (b[i + 1]?.s ?? w.e + 0.4);
        const dito = t >= w.s;
        return (
          <span
            key={i}
            style={{
              fontFamily: LILITA,
              fontSize: 104,
              lineHeight: 1.12,
              color: ativo ? C.gold : C.cream,
              opacity: dito ? 1 : 0.8,
              WebkitTextStroke: `14px ${C.ink}`,
              paintOrder: "stroke fill",
              textShadow: `0 8px 0 ${C.ink}, 0 14px 26px rgba(0,0,0,0.6)`,
              transform: ativo ? "translateY(-6px) rotate(-1.5deg)" : "none",
              display: "inline-block",
            }}
          >
            {w.w.toUpperCase()}
          </span>
        );
      })}
    </div>
  );
};

/* ---------- abertura: frase de choque enorme nos primeiros segundos ---------- */
const Abertura: React.FC<{ texto: string; ate: number }> = ({ texto, ate }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const flash = interpolate(f, [0, 5], [0.85, 0], { extrapolateRight: "clamp" });
  const sai = interpolate(f, [ate - 10, ate], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const palavras = texto.split(" ");
  const tam = texto.length > 26 ? 112 : texto.length > 16 ? 132 : 150;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: C.cream, opacity: flash }} />
      <div style={{ position: "absolute", top: 760, left: 0, right: 0, height: 420, opacity: sai * 0.75,
        background: "linear-gradient(180deg, rgba(26,15,8,0) 0%, rgba(26,15,8,0.85) 30%, rgba(26,15,8,0.85) 70%, rgba(26,15,8,0) 100%)" }} />
      <div style={{ position: "absolute", top: 820, left: 50, right: 50, height: 300, display: "flex", flexWrap: "wrap",
        alignContent: "center", justifyContent: "center", gap: "0 26px", opacity: sai, transform: `translateY(${(1 - sai) * 40}px)` }}>
        {palavras.map((w, i) => {
          const k = spring({ frame: f - 2 - i * 4, fps, config: { damping: 10, stiffness: 240 } });
          const ouro = i === palavras.length - 1 || /\d/.test(w);
          return (
            <span key={i} style={{ fontFamily: LILITA, fontSize: tam, lineHeight: 1.02, display: "inline-block",
              color: ouro ? C.gold : C.cream, WebkitTextStroke: `20px ${C.ink}`, paintOrder: "stroke fill",
              textShadow: `0 14px 0 ${C.ink}, 0 22px 40px rgba(0,0,0,0.7)`,
              opacity: k > 0.02 ? 1 : 0,
              transform: `scale(${interpolate(k, [0, 1], [2.6, 1])}) rotate(${i % 2 ? 2 : -2}deg)` }}>
              {w}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- carimbo do ano ---------- */
const Ano: React.FC<{ ano: string }> = ({ ano }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 8, fps, config: { damping: 9, stiffness: 160 } });
  if (f < 8) return null;
  return (
    <div
      style={{
        position: "absolute",
        top: 225,
        right: 48,
        transform: `scale(${interpolate(s, [0, 1], [2.4, 1])}) rotate(-7deg)`,
        opacity: interpolate(s, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
        background: C.terra,
        border: `8px solid ${C.cream}`,
        outline: `6px solid ${C.ink}`,
        borderRadius: 26,
        padding: "8px 34px 2px",
        boxShadow: `10px 12px 0 ${C.ink}`,
      }}
    >
      <div style={{ fontFamily: LILITA, fontSize: 92, color: C.cream, letterSpacing: 4 }}>{ano}</div>
    </div>
  );
};

/* ---------- selo da série (topo) ---------- */
const Selo: React.FC<{ serie: string; ep: number }> = ({ serie, ep }) => (
  <div
    style={{
      position: "absolute",
      top: 110,
      left: 0,
      right: 0,
      display: "flex",
      justifyContent: "center",
    }}
  >
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 16,
        background: C.ink,
        borderRadius: 60,
        padding: "12px 30px",
        border: `4px solid ${C.gold}`,
      }}
    >
      <svg width="38" height="44" viewBox="0 0 38 44">
        <path d="M19 2 L35 9 V22 C35 32 28 39 19 42 C10 39 3 32 3 22 V9 Z" fill={C.terra} stroke={C.gold} strokeWidth="3" />
        <path d="M19 12 L22 19 L29 19 L23.5 24 L25.5 31 L19 27 L12.5 31 L14.5 24 L9 19 L16 19 Z" fill={C.gold} />
      </svg>
      <span style={{ fontFamily: FREDOKA, fontWeight: 700, fontSize: 34, color: C.cream, letterSpacing: 3 }}>
        {serie.toUpperCase()} · EP. {String(ep).padStart(2, "0")}
      </span>
    </div>
  </div>
);

/* ---------- cartão do herói (quando é apresentado) ---------- */
const CartaoNome: React.FC<{ nome: string; datas: string; paises: string }> = ({ nome, datas, paises }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f, fps, config: { damping: 14 } });
  return (
    <div
      style={{
        position: "absolute",
        top: 270,
        left: 60,
        transform: `translateX(${(1 - s) * -700}px) rotate(-2deg)`,
        background: C.cream,
        border: `6px solid ${C.ink}`,
        borderRadius: 22,
        boxShadow: `12px 12px 0 ${C.ink}`,
        overflow: "hidden",
        width: 620,
      }}
    >
      <Faixa h={26} seed="nome" />
      <div style={{ padding: "16px 28px 20px" }}>
        <div style={{ fontFamily: LILITA, fontSize: 70, color: C.ink, lineHeight: 1 }}>{nome.toUpperCase()}</div>
        <div style={{ fontFamily: FREDOKA, fontWeight: 700, fontSize: 34, color: C.terra, marginTop: 8 }}>
          {datas}
        </div>
        <div style={{ fontFamily: FREDOKA, fontWeight: 500, fontSize: 32, color: C.ink, opacity: 0.8 }}>{paises}</div>
      </div>
    </div>
  );
};

/* ---------- final: raios, nome letra a letra, gancho do próximo episódio, botão seguir, fecho em tecido ---------- */
const Raios: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg width="1600" height="1600" viewBox="-800 -800 1600 1600"
      style={{ position: "absolute", left: -260, top: -60, transform: `rotate(${f * 0.35}deg)`, opacity: 0.32, mixBlendMode: "screen" }}>
      {Array.from({ length: 24 }, (_, i) => (
        <path key={i} d="M0 0 L-60 -800 L60 -800 Z" fill={i % 2 ? C.gold : C.ochre} opacity={i % 2 ? 0.55 : 0.3}
          transform={`rotate(${i * 15})`} />
      ))}
    </svg>
  );
};

const Final: React.FC<{ nome: string; datas: string; paises: string; conta: string; proximo: string; teaserAt: number; seguirAt: number; fecho: number; cta: string | null; titulo: string }> =
  ({ nome, datas, paises, conta, proximo, teaserAt, seguirAt, fecho, cta, titulo }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fundo = interpolate(f, [0, 15], [0, 1], { extrapolateRight: "clamp" });
  const letras = nome.toUpperCase().split("");
  const fita = spring({ frame: f - letras.length * 2 - 4, fps, config: { damping: 11 } });
  const sobe = spring({ frame: f - teaserAt, fps, config: { damping: 16 } }); // nome sobe para dar lugar ao gancho
  const teaser = spring({ frame: f - teaserAt - 4, fps, config: { damping: 12 } });
  const seguir = spring({ frame: f - seguirAt, fps, config: { damping: 9, stiffness: 180 } });
  const cartao = spring({ frame: f - seguirAt - 8, fps, config: { damping: 13 } });
  const toque = f - seguirAt - 75; // o dedo "carrega" no botão depois da frase falada
  const carregado = toque > 6;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{
        background: `radial-gradient(ellipse at 50% 38%, rgba(26,15,8,0) 0%, rgba(26,15,8,0) 25%, rgba(26,15,8,${0.7 * fundo}) 75%)`,
      }} />
      <AbsoluteFill style={{ opacity: fundo * 0.9, overflow: "hidden" }}><Raios /></AbsoluteFill>
      <div style={{ position: "absolute", top: 215, left: 0, right: 0, textAlign: "center",
        transform: `scale(${1 - 0.12 * sobe})`, transformOrigin: "50% 0%" }}>
        <div style={{ fontFamily: LILITA, fontSize: 128, lineHeight: 0.95, color: C.gold }}>
          {nome.toUpperCase().split(" ").map((pal, wi, arr) => {
            const off = arr.slice(0, wi).join(" ").length + (wi ? 1 : 0);
            return (
              <div key={wi}>
                {pal.split("").map((ch, ci) => {
                  const k = spring({ frame: f - (off + ci) * 2, fps, config: { damping: 8, stiffness: 200 } });
                  return (
                    <span key={ci} style={{ display: "inline-block", transform: `translateY(${(1 - k) * -140}px) scale(${k})`,
                      opacity: k > 0.05 ? 1 : 0, WebkitTextStroke: `18px ${C.ink}`, paintOrder: "stroke fill",
                      textShadow: `0 12px 0 ${C.ink}` }}>{ch}</span>
                  );
                })}
              </div>
            );
          })}
        </div>
        <div style={{ display: "inline-block", marginTop: 22, transform: `scaleX(${fita}) rotate(-2deg)`,
          background: C.terra, border: `6px solid ${C.cream}`, outline: `5px solid ${C.ink}`, padding: "6px 40px 0",
          fontFamily: LILITA, fontSize: 64, color: C.cream, letterSpacing: 4, boxShadow: `8px 10px 0 ${C.ink}` }}>
          {titulo}
        </div>
        <div style={{ opacity: fita, marginTop: 16, display: "inline-block", background: "rgba(26,15,8,0.82)", borderRadius: 40,
          padding: "6px 26px", fontFamily: FREDOKA, fontWeight: 700, fontSize: 40, color: C.cream }}>
          {datas} · {paises}
        </div>
      </div>
      {f >= teaserAt ? (
        <div style={{ position: "absolute", top: 1060, left: 90, right: 90, transform: `translateY(${(1 - teaser) * 500 - 90 * seguir}px) scale(${1 - 0.08 * seguir}) rotate(1.5deg)`,
          background: C.indigo, border: `6px solid ${C.gold}`, borderRadius: 28, overflow: "hidden", boxShadow: `12px 14px 0 ${C.ink}` }}>
          <Faixa h={24} seed="prox" />
          <div style={{ padding: "18px 34px 26px", textAlign: "center" }}>
            <div style={{ fontFamily: FREDOKA, fontWeight: 700, fontSize: 34, color: C.gold, letterSpacing: 4 }}>NO PRÓXIMO EPISÓDIO</div>
            <div style={{ fontFamily: LILITA, fontSize: 70, color: C.cream, lineHeight: 1.05, marginTop: 8 }}>{proximo.split("|")[0]}</div>
            {proximo.includes("|") ? (
              <div style={{ fontFamily: FREDOKA, fontWeight: 500, fontSize: 36, color: C.cream, opacity: 0.85, marginTop: 6 }}>{proximo.split("|")[1]}</div>
            ) : null}
          </div>
        </div>
      ) : null}
      {f >= seguirAt ? (
        <div style={{ position: "absolute", top: 1330, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center" }}>
          <div style={{ fontFamily: LILITA, fontSize: 104, color: C.gold, WebkitTextStroke: `16px ${C.ink}`, paintOrder: "stroke fill",
            textShadow: `0 10px 0 ${C.ink}`, transform: `scale(${seguir * (1 + 0.035 * Math.sin((f - seguirAt) / 4))}) rotate(-2deg)` }}>
            SEGUE A PÁGINA!
          </div>
          <div style={{ marginTop: 14, display: "flex", alignItems: "center", gap: 22, background: C.cream, borderRadius: 80,
            padding: "14px 16px 14px 18px", border: `6px solid ${C.ink}`, boxShadow: `10px 12px 0 ${C.ink}`,
            transform: `translateY(${(1 - cartao) * 400}px)` }}>
            <div style={{ width: 92, height: 92, borderRadius: "50%", background: C.ink, border: `5px solid ${C.gold}`,
              display: "flex", alignItems: "center", justifyContent: "center" }}>
              <svg width="50" height="58" viewBox="0 0 38 44">
                <path d="M19 2 L35 9 V22 C35 32 28 39 19 42 C10 39 3 32 3 22 V9 Z" fill={C.terra} stroke={C.gold} strokeWidth="3" />
                <path d="M19 12 L22 19 L29 19 L23.5 24 L25.5 31 L19 27 L12.5 31 L14.5 24 L9 19 L16 19 Z" fill={C.gold} />
              </svg>
            </div>
            <div style={{ fontFamily: FREDOKA, fontWeight: 700, fontSize: 46, color: C.ink }}>{conta}</div>
            <div style={{ position: "relative", background: carregado ? C.ink : C.terra, color: C.cream, borderRadius: 50,
              padding: "14px 34px 8px", fontFamily: LILITA, fontSize: 50,
              transform: `scale(${toque > 0 && toque < 6 ? 0.9 : 1})` }}>
              {carregado ? "✓ A SEGUIR" : "SEGUIR"}
              {toque > 0 ? (
                <div style={{ position: "absolute", left: "55%", top: "50%", width: 40 + toque * 10, height: 40 + toque * 10,
                  marginLeft: -(20 + toque * 5), marginTop: -(20 + toque * 5), borderRadius: "50%",
                  border: `6px solid ${C.gold}`, opacity: Math.max(0, 1 - toque / 18) }} />
              ) : null}
              <div style={{ position: "absolute", left: "45%", top: "45%", fontSize: 110,
                transform: `translate(${toque < 0 ? 80 + toque * -4 : 0}px, ${toque < 0 ? 60 : toque < 6 ? 8 : 0}px)`,
                opacity: interpolate(toque, [-20, -10, 24, 34], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>👆</div>
            </div>
          </div>
        </div>
      ) : null}
      {cta ? <Sequence from={seguirAt}><Audio src={staticFile(cta)} /></Sequence> : null}
      <Sequence from={fecho}><Transicao seed="fecho" /></Sequence>
    </AbsoluteFill>
  );
};

/* ---------- barra de progresso em tecido ---------- */
const Progresso: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <div style={{ position: "absolute", bottom: 0, left: 0, height: 14, width: `${(f / durationInFrames) * 100}%`, overflow: "hidden" }}>
      <div style={{ width: 1080 }}>
        <Faixa h={14} seed="prog" />
      </div>
    </div>
  );
};

export const Heroi: React.FC<HeroiProps> = (p) => {
  const { fps, durationInFrames } = useVideoConfig();
  const ultima = p.cenas[p.cenas.length - 1];
  const finalFrom = ultima.from + Math.round((ultima.words[0]?.s ?? 0) * fps) + ultima.vozDelay;
  const vozFim = ultima.from + ultima.vozDelay + Math.round((ultima.words[ultima.words.length - 1]?.e ?? 2) * fps);
  const teaserAt = vozFim - finalFrom + 12;
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      {p.cenas.map((c, i) => (
        <Sequence key={i} from={c.from} durationInFrames={c.dur + (i < p.cenas.length - 1 ? 12 : 0)}>
          <Plano src={c.img} dur={c.dur} idx={i} />
          <Atmosfera />
          {i === 0 && p.abertura ? <Abertura texto={p.abertura} ate={Math.min(c.dur, Math.round(4.2 * fps))} /> : null}
          {c.ano && !(i === 0 && p.abertura) ? <Ano ano={c.ano} /> : null}
          {i === 1 ? (
            <Sequence from={Math.round((c.words[1]?.s ?? 0.5) * fps) + c.vozDelay}>
              <CartaoNome nome={p.heroi} datas={p.datas} paises={p.paises} />
            </Sequence>
          ) : null}
          {i < p.cenas.length - 1 ? <Legenda words={c.words} delay={c.vozDelay} /> : null}
          <Sequence from={c.vozDelay}>
            <Audio src={staticFile(c.voz)} />
          </Sequence>
        </Sequence>
      ))}
      {p.cenas.slice(1).map((c, i) => (
        <Sequence key={"t" + i} from={c.from - 11} durationInFrames={23}>
          <Transicao seed={"t" + i} />
        </Sequence>
      ))}
      <Sequence from={finalFrom}>
        <Final nome={p.heroi} datas={p.datas} paises={p.paises} conta={p.conta} proximo={p.proximo} teaserAt={teaserAt} seguirAt={teaserAt + 40} cta={p.cta} titulo={/hero[ií]na/i.test(ultima.words.map((w) => w.w).join(" ")) ? "HEROÍNA DE ÁFRICA" : "HERÓI DE ÁFRICA"} fecho={durationInFrames - finalFrom - 12} />
      </Sequence>
      {p.impacto ? <Audio src={staticFile(p.impacto)} volume={0.9} /> : null}
      <Selo serie={p.serie} ep={p.episodio} />
      <Progresso />
      {p.musica ? (
        <Audio
          src={staticFile(p.musica)}
          volume={(f) =>
            interpolate(f, [0, 3, vozFim, vozFim + 20, durationInFrames - 40, durationInFrames], [0, 0.32, 0.32, 0.6, 0.6, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          }
        />
      ) : null}
    </AbsoluteFill>
  );
};
