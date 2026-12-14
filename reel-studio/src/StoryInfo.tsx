import React from 'react';
import {AbsoluteFill, Audio, Easing, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadDisplay} from '@remotion/google-fonts/SpaceGrotesk';
import {loadFont as loadBody} from '@remotion/google-fonts/Inter';
import {loadFont as loadHand} from '@remotion/google-fonts/Caveat';

const {fontFamily: DISPLAY} = loadDisplay('normal', {weights: ['700'], subsets: ['latin', 'latin-ext']});
const {fontFamily: BODY} = loadBody('normal', {weights: ['500', '600', '700', '800', '900'], subsets: ['latin', 'latin-ext']});
const {fontFamily: HAND} = loadHand('normal', {weights: ['700'], subsets: ['latin', 'latin-ext']});

export type StoryInfoProps = {
  tipo: 'noticia' | 'hype' | 'curiosidade' | 'ferramenta' | 'dado' | 'dica' | 'ideia';
  titulo: string;
  texto: string;
  destaque: string | null;
  fonte: string;
  handle: string;
  cta: string;
};

const FPS = 30;
const useT = () => useCurrentFrame() / FPS;
const OUT = Easing.bezier(0.22, 1, 0.36, 1);
const ez = (t: number, a: number, b: number, x = 0, y = 1, e: (n: number) => number = OUT) =>
  interpolate(t, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
const sp = (t: number, at: number, cfg: {damping?: number; stiffness?: number} = {}) =>
  spring({frame: Math.max(0, (t - at) * FPS), fps: FPS, config: {damping: 14, stiffness: 170, ...cfg}});
const abs = (left: number, top: number, s: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', left, top, ...s});

/** Título que entra palavra a palavra. */
const Words: React.FC<{t: number; at: number; text: string; style: React.CSSProperties; per?: number}> = ({t, at, text, style, per = 0.07}) => (
  <div style={style}>
    {text.split(' ').map((w, i) => {
      const p = sp(t, at + i * per, {damping: 15, stiffness: 220});
      return <span key={i} style={{display: 'inline-block', marginRight: '0.24em', opacity: ez(t, at + i * per, at + i * per + 0.12), transform: `translateY(${(1 - p) * 40}px)`}}>{w}</span>;
    })}
  </div>
);

const Fade: React.FC<{t: number; at: number; style: React.CSSProperties; children: React.ReactNode}> = ({t, at, style, children}) => (
  <div style={{...style, opacity: ez(t, at, at + 0.4), transform: `translateY(${(1 - ez(t, at, at + 0.5)) * 30}px)`}}>{children}</div>
);

const Foot: React.FC<{t: number; cta: string; dark?: boolean; solid?: string}> = ({t, cta, dark, solid}) => (
  <div style={abs(80, 1500, {width: 920, textAlign: 'center', padding: 30, borderRadius: 999, boxSizing: 'border-box', font: `700 36px/1.2 ${BODY}`,
    background: solid ?? (dark ? 'rgba(0,0,0,.12)' : 'rgba(255,255,255,.14)'), border: solid ? 'none' : `2px solid ${dark ? 'rgba(0,0,0,.25)' : 'rgba(255,255,255,.3)'}`,
    color: solid ? '#fff' : dark ? '#2B2410' : '#fff', opacity: ez(t, 4.4, 4.9), transform: `scale(${0.9 + 0.1 * sp(t, 4.4)})`})}>{cta}</div>
);

const Src: React.FC<{t: number; at: number; fonte: string; top: number; color?: string}> = ({t, at, fonte, top, color = 'rgba(255,255,255,.75)'}) =>
  fonte ? <div style={abs(80, top, {font: `600 30px/1 ${BODY}`, color, opacity: ez(t, at, at + 0.4)})}>Fonte: {fonte}</div> : null;

/* ---------------- 6 tipos ---------------- */

const Noticia: React.FC<{p: StoryInfoProps; t: number}> = ({p, t}) => {
  const bar = ez(t, 0.2, 0.6);
  const ticker = ((t * 160) % 1400);
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg, #0B1220 0%, #111A2E 100%)', color: '#fff'}}>
      <div style={abs(0, 330, {width: 1080 * bar, height: 120, background: '#E11D2E', overflow: 'hidden'})}>
        <div style={abs(80, 32, {font: `900 56px/1 ${BODY}`, letterSpacing: '.04em', whiteSpace: 'nowrap'})}>ÚLTIMA HORA</div>
        <div style={abs(820, 44, {font: `800 32px/1 ${BODY}`, display: 'flex', alignItems: 'center', gap: 12})}>
          <span style={{width: 22, height: 22, borderRadius: 11, background: '#fff', opacity: Math.floor(t * 2.5) % 2 ? 0.25 : 1}} />AGORA
        </div>
      </div>
      <Words t={t} at={0.8} text={p.titulo} style={abs(80, 520, {width: 920, font: `800 88px/1.06 ${DISPLAY}`, letterSpacing: '-.03em'})} />
      <Fade t={t} at={2.4} style={abs(80, 980, {width: 920, font: `500 44px/1.38 ${BODY}`, color: '#C9D3E6'})}>{p.texto}</Fade>
      <div style={abs(0, 1330, {width: 1080, height: 76, background: '#fff', color: '#0B1220', overflow: 'hidden', opacity: ez(t, 3.2, 3.5)})}>
        <div style={abs(1080 - ticker, 20, {font: `700 32px/1 ${BODY}`, whiteSpace: 'nowrap', display: 'flex', gap: 20})}>
          <b style={{background: '#E11D2E', color: '#fff', padding: '6px 14px', borderRadius: 8}}>FONTE</b>{p.fonte} · {p.titulo}
        </div>
      </div>
      <Foot t={t} cta={p.cta} />
    </AbsoluteFill>
  );
};

const Hype: React.FC<{p: StoryInfoProps; t: number}> = ({p, t}) => {
  const len = 1100;
  const draw = ez(t, 0.6, 2.0, 0, 1, Easing.inOut(Easing.cubic));
  return (
    <AbsoluteFill style={{background: 'linear-gradient(160deg, #DB2777 0%, #F97316 70%, #FDBA74 100%)', color: '#fff'}}>
      <div style={abs(80, 330, {background: '#fff', color: '#DB2777', font: `900 40px/1 ${BODY}`, padding: '20px 30px', borderRadius: 999, transform: `scale(${sp(t, 0.2, {damping: 9, stiffness: 200})})`, transformOrigin: 'left center'})}>
        🔥 EM ALTA{p.destaque ? ` · ${p.destaque}` : ''}
      </div>
      <svg width={960} height={360} viewBox="0 0 960 360" style={abs(60, 440)}>
        <polyline points="0,320 140,290 260,300 380,240 500,250 620,170 740,120 880,40" fill="none" stroke="#fff" strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} />
        <circle cx={880} cy={40} r={22 * sp(t, 2.0, {damping: 8})} fill="#fff" />
      </svg>
      <Words t={t} at={2.0} text={p.titulo} style={abs(80, 830, {width: 920, font: `800 86px/1.06 ${DISPLAY}`, letterSpacing: '-.03em'})} />
      <Fade t={t} at={3.0} style={abs(80, 1170, {width: 920, font: `500 42px/1.38 ${BODY}`})}>{p.texto}</Fade>
      <Src t={t} at={3.4} fonte={p.fonte} top={1430} />
      <Foot t={t} cta={p.cta} />
    </AbsoluteFill>
  );
};

const Curiosidade: React.FC<{p: StoryInfoProps; t: number}> = ({p, t}) => {
  const q = sp(t, 0.1, {damping: 11, stiffness: 90});
  const tag = '🤯 SABIAS QUE…';
  return (
    <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 70% 10%, #0E7490 0%, #083344 55%, #021820 100%)', color: '#fff'}}>
      <div style={abs(380, 150, {font: `900 900px/1 ${DISPLAY}`, color: 'transparent', WebkitTextStroke: '6px rgba(103,232,249,.35)', transform: `rotate(${(1 - q) * -40 + Math.sin(t * 1.5) * 3}deg) scale(${0.6 + 0.4 * q})`})}>?</div>
      <div style={abs(80, 350, {font: `900 46px/1 ${BODY}`, color: '#67E8F9'})}>{tag.slice(0, Math.round(ez(t, 0.5, 1.1, 0, tag.length, Easing.linear)))}</div>
      <Words t={t} at={1.2} text={p.titulo} style={abs(80, 450, {width: 800, font: `800 86px/1.06 ${DISPLAY}`, letterSpacing: '-.03em'})} />
      <Fade t={t} at={2.6} style={abs(80, 920, {width: 920, font: `500 44px/1.38 ${BODY}`, color: '#CFFAFE'})}>{p.texto}</Fade>
      <Src t={t} at={3.2} fonte={p.fonte} top={1270} />
      <Foot t={t} cta={p.cta} />
    </AbsoluteFill>
  );
};

const Ferramenta: React.FC<{p: StoryInfoProps; t: number}> = ({p, t}) => {
  const card = sp(t, 0.3, {damping: 16, stiffness: 120});
  const ico = sp(t, 0.9, {damping: 8, stiffness: 200});
  const stars = Math.min(5, Math.max(0, Math.floor((t - 1.5) / 0.15) + 1));
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg, #EEF2FF 0%, #E0E7FF 100%)', color: '#111827'}}>
      <div style={abs(80, 320, {font: `800 36px/1 ${BODY}`, color: '#4F46E5', letterSpacing: '.06em', opacity: ez(t, 0.1, 0.4)})}>🛠️ FERRAMENTA DO DIA</div>
      <div style={abs(80, 400 + (1 - card) * 600, {width: 920, background: '#fff', borderRadius: 48, padding: 50, boxSizing: 'border-box', boxShadow: '0 30px 80px rgba(79,70,229,.18)'})}>
        <div style={{display: 'flex', alignItems: 'center', gap: 34}}>
          <div style={{position: 'relative', width: 190, height: 190, borderRadius: 46, background: 'linear-gradient(135deg, #6366F1, #EC4899)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 110, transform: `scale(${ico}) rotate(${(1 - ico) * -20}deg)`}}>
            ✨
            {[0, 1, 2, 3].map((k) => {
              const a = (k / 4) * Math.PI * 2 + 0.6, d = ez(t, 1.0, 1.6, 0, 150);
              return <div key={k} style={abs(85 + Math.cos(a) * d, 85 + Math.sin(a) * d, {fontSize: 34, opacity: ez(t, 1.0, 1.2) * (1 - ez(t, 1.5, 1.9))})}>✦</div>;
            })}
          </div>
          <div>
            <div style={{font: `800 64px/1.05 ${DISPLAY}`, letterSpacing: '-.02em'}}>{p.destaque || p.titulo}</div>
            <div style={{marginTop: 12, font: `700 36px/1 ${BODY}`, color: '#F59E0B'}}>{'★'.repeat(stars)}<span style={{color: '#E5E7EB'}}>{'★'.repeat(5 - stars)}</span></div>
            <div style={{marginTop: 18, display: 'inline-block', background: '#4F46E5', color: '#fff', font: `800 32px/1 ${BODY}`, padding: '16px 34px', borderRadius: 999, transform: `scale(${t > 2.6 ? 1 + 0.05 * Math.sin((t - 2.6) * 8) : 1})`, opacity: ez(t, 2.2, 2.5)}}>Experimenta</div>
          </div>
        </div>
        <div style={{marginTop: 44, font: `500 42px/1.38 ${BODY}`, color: '#374151', opacity: ez(t, 2.6, 3.0)}}>{p.texto}</div>
      </div>
      <Src t={t} at={3.2} fonte={p.fonte} top={1280} color="#4B5563" />
      <Foot t={t} cta={p.cta} solid="#4F46E5" />
    </AbsoluteFill>
  );
};

const Dado: React.FC<{p: StoryInfoProps; t: number}> = ({p, t}) => {
  const raw = p.destaque || '';
  const m = raw.match(/^(\D*?)(\d+(?:[.,]\d+)?)(.*)$/);
  let shown = raw;
  if (m) {
    const dec = /[.,]/.test(m[2]) ? m[2].split(/[.,]/)[1].length : 0;
    let v = (parseFloat(m[2].replace(',', '.')) * ez(t, 0.5, 1.9, 0, 1, Easing.out(Easing.cubic))).toFixed(dec);
    if (m[2].includes(',')) v = v.replace('.', ',');
    shown = `${m[1]}${v}${m[3]}`;
  }
  const pct = m ? Math.min(1, parseFloat(m[2].replace(',', '.')) / 100) : 0.7;
  return (
    <AbsoluteFill style={{background: '#050505', color: '#fff'}}>
      <div style={abs(80, 330, {font: `800 36px/1 ${BODY}`, color: '#A3E635', letterSpacing: '.08em', opacity: ez(t, 0.1, 0.4)})}>📊 DADO DO DIA</div>
      <div style={abs(70, 400, {width: 960, font: `900 ${raw.length > 6 ? 180 : 260}px/1 ${DISPLAY}`, letterSpacing: '-.05em', color: '#A3E635', textShadow: '0 0 60px rgba(163,230,53,.45)', transform: `scale(${0.85 + 0.15 * sp(t, 0.4)})`, transformOrigin: 'left center'})}>{shown}</div>
      <div style={abs(80, 720, {width: 920, height: 26, borderRadius: 13, background: '#1F1F1F', overflow: 'hidden'})}>
        <div style={{height: '100%', width: `${pct * 100 * ez(t, 0.5, 1.9, 0, 1, Easing.out(Easing.cubic))}%`, background: '#A3E635', boxShadow: '0 0 20px #A3E635'}} />
      </div>
      <Words t={t} at={2.0} text={p.titulo} style={abs(80, 800, {width: 920, font: `800 70px/1.08 ${DISPLAY}`, letterSpacing: '-.03em'})} />
      <Fade t={t} at={3.0} style={abs(80, 1080, {width: 920, font: `500 44px/1.38 ${BODY}`, color: '#D4D4D4'})}>{p.texto}</Fade>
      <Src t={t} at={3.4} fonte={p.fonte} top={1360} />
      <Foot t={t} cta={p.cta} />
    </AbsoluteFill>
  );
};

const Dica: React.FC<{p: StoryInfoProps; t: number}> = ({p, t}) => {
  const lines = ez(t, 0, 0.8);
  const chars = Math.round(ez(t, 1.6, 3.8, 0, p.texto.length, Easing.linear));
  const check = ez(t, 3.9, 4.3);
  return (
    <AbsoluteFill style={{background: '#FFF7CC', color: '#2B2410'}}>
      {Array.from({length: 26}, (_, i) => <div key={i} style={abs(0, 90 + i * 70, {width: 1080 * lines, height: 2, background: 'rgba(59,130,246,.25)'})} />)}
      <div style={abs(150, 0, {width: 4, height: 1920 * lines, background: 'rgba(239,68,68,.45)'})} />
      <div style={abs(190, 320, {font: `700 66px/1 ${HAND}`, color: '#DC2626', opacity: ez(t, 0.4, 0.7), transform: `rotate(-3deg) scale(${0.8 + 0.2 * sp(t, 0.4)})`})}>dica rápida ✓</div>
      <Words t={t} at={0.8} text={p.titulo} style={abs(190, 420, {width: 820, font: `800 80px/1.06 ${DISPLAY}`, letterSpacing: '-.03em', color: '#1F2937'})} />
      <div style={abs(190, 840, {width: 820, font: `700 60px/1.2 ${HAND}`, color: '#1E3A8A'})}>{p.texto.slice(0, chars)}</div>
      <svg width={140} height={140} viewBox="0 0 40 40" style={abs(840, 1210)}>
        <path d="M6 21 L16 31 L35 9" stroke="#16A34A" strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={50} strokeDashoffset={50 * (1 - check)} />
      </svg>
      <Foot t={t} cta={p.cta} solid="#2B2410" />
    </AbsoluteFill>
  );
};

const Ideia: React.FC<{p: StoryInfoProps; t: number}> = ({p, t}) => {
  const on = ez(t, 0.5, 0.9);
  const bulb = sp(t, 0.2, {damping: 10, stiffness: 160});
  const glow = on * (0.85 + 0.15 * Math.sin(t * 4));
  return (
    <AbsoluteFill style={{background: `radial-gradient(70% 45% at 50% 22%, rgba(250,204,21,${0.55 * glow}) 0%, rgba(250,204,21,0) 70%), linear-gradient(180deg, #111827 0%, #0B1020 100%)`, color: '#fff'}}>
      {Array.from({length: 12}, (_, k) => {
        const a = (k / 12) * Math.PI * 2, r0 = 170, r1 = 170 + 70 * ez(t, 0.7, 1.1);
        return <div key={k} style={abs(540 + Math.cos(a) * r0, 400 + Math.sin(a) * r0, {width: r1 - r0, height: 8, borderRadius: 4, background: '#FACC15', opacity: on, transform: `rotate(${a}rad)`, transformOrigin: '0 50%'})} />;
      })}
      <div style={abs(390, 250, {width: 300, height: 300, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 230, transform: `scale(${bulb})`, filter: `grayscale(${1 - on})`})}>💡</div>
      <div style={abs(80, 660, {font: `900 44px/1 ${BODY}`, color: '#FACC15', letterSpacing: '.06em', opacity: ez(t, 0.9, 1.2)})}>IDEIA DE NEGÓCIO</div>
      <Words t={t} at={1.2} text={p.titulo} style={abs(80, 740, {width: 920, font: `800 84px/1.06 ${DISPLAY}`, letterSpacing: '-.03em'})} />
      <Fade t={t} at={2.4} style={abs(80, 1080, {width: 920, font: `500 42px/1.38 ${BODY}`, color: '#E5E7EB'})}>{p.texto}</Fade>
      {p.destaque ? (
        <div style={abs(80, 1330, {background: '#FACC15', color: '#111827', font: `800 38px/1 ${BODY}`, padding: '18px 30px', borderRadius: 999, transform: `scale(${sp(t, 3.0, {damping: 9})})`, transformOrigin: 'left center'})}>
          {p.destaque}
        </div>
      ) : null}
      <Src t={t} at={3.3} fonte={p.fonte} top={1430} />
      <Foot t={t} cta={p.cta} />
    </AbsoluteFill>
  );
};

const SFX: Record<StoryInfoProps['tipo'], [string, number, number][]> = {
  noticia: [['whoosh', 0.15, 0.8], ['glitch', 0.6, 0.35], ['type', 0.8, 0.4], ['type', 1.0, 0.4], ['type', 1.2, 0.4], ['pop', 2.4, 0.6], ['clique', 3.2, 0.6], ['pop', 4.4, 0.7]],
  hype: [['pop', 0.2, 0.8], ['riser', 0.6, 0.6], ['chime', 2.0, 0.6], ['whoosh', 2.0, 0.5], ['pop', 4.4, 0.7]],
  curiosidade: [['whoosh', 0.1, 0.7], ['type', 0.55, 0.4], ['type', 0.75, 0.4], ['type', 0.95, 0.4], ['pop', 1.2, 0.5], ['chime', 2.6, 0.5], ['pop', 4.4, 0.7]],
  ferramenta: [['whoosh', 0.3, 0.6], ['pop', 0.9, 0.9], ['confetti', 1.0, 0.5], ['clique', 1.5, 0.5], ['clique', 1.65, 0.5], ['clique', 1.8, 0.5], ['clique', 1.95, 0.5], ['clique', 2.1, 0.5], ['pop', 2.2, 0.6], ['pop', 4.4, 0.7]],
  dado: [['riser', 0.4, 0.5], ['clique', 0.6, 0.3], ['clique', 0.8, 0.3], ['clique', 1.0, 0.3], ['clique', 1.2, 0.3], ['clique', 1.4, 0.3], ['impacto', 1.9, 0.8], ['pop', 2.0, 0.5], ['pop', 4.4, 0.7]],
  ideia: [['clique', 0.4, 0.7], ['chime', 0.6, 0.6], ['whoosh', 1.2, 0.5], ['pop', 3.0, 0.7], ['pop', 4.4, 0.7]],
  dica: [['flip', 0.0, 0.7], ['pop', 0.4, 0.6], ['type', 1.6, 0.3], ['type', 2.2, 0.3], ['type', 2.8, 0.3], ['type', 3.4, 0.3], ['check', 3.9, 0.8], ['pop', 4.4, 0.7]],
};

export const StoryInfo: React.FC<StoryInfoProps> = (p) => {
  const t = useT();
  const {durationInFrames} = useVideoConfig();
  const V = {noticia: Noticia, hype: Hype, curiosidade: Curiosidade, ferramenta: Ferramenta, dado: Dado, dica: Dica, ideia: Ideia}[p.tipo];
  return (
    <AbsoluteFill style={{fontFamily: BODY}}>
      <V p={p} t={t} />
      <Audio src={staticFile('sfx/bed.mp3')} volume={(f) => 0.18 * interpolate(f, [0, 10, durationInFrames - 20, durationInFrames], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
      {SFX[p.tipo].map(([n, at, v], i) => (
        <Sequence key={i} from={Math.round(at * FPS)} durationInFrames={45}>
          <Audio src={staticFile(`sfx/${n}.wav`)} volume={v} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
