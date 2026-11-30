import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadDisplay} from '@remotion/google-fonts/SpaceGrotesk';
import {loadFont as loadBody} from '@remotion/google-fonts/Inter';
import {loadFont as loadHand} from '@remotion/google-fonts/Caveat';

const {fontFamily: DISPLAY} = loadDisplay('normal', {weights: ['700'], subsets: ['latin', 'latin-ext']});
const {fontFamily: BODY} = loadBody('normal', {weights: ['500', '600', '700', '800', '900'], subsets: ['latin', 'latin-ext']});
const {fontFamily: HAND} = loadHand('normal', {weights: ['700'], subsets: ['latin', 'latin-ext']});

export type StoryProxProps = {
  tipo: 'pergunta' | 'dica' | 'bastidores' | 'reflexao' | 'lembrete';
  titulo: string;
  texto: string;
  avatar: string; // ficheiro em public/ ('' = inicial)
  frame: string;  // imagem do último Reel em public/ ('' = usa avatar)
  nome: string;
};

const FPS = 30;
const OUT = Easing.bezier(0.22, 1, 0.36, 1);
const ez = (t: number, a: number, b: number, x = 0, y = 1, e: (n: number) => number = OUT) =>
  interpolate(t, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
const sp = (t: number, at: number, cfg: {damping?: number; stiffness?: number} = {}) =>
  spring({frame: Math.max(0, (t - at) * FPS), fps: FPS, config: {damping: 14, stiffness: 170, ...cfg}});
const abs = (left: number, top: number, s: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', left, top, ...s});

const Words: React.FC<{t: number; at: number; text: string; style: React.CSSProperties; per?: number}> = ({t, at, text, style, per = 0.07}) => (
  <div style={style}>
    {text.split(' ').map((w, i) => {
      const p = sp(t, at + i * per, {damping: 15, stiffness: 220});
      return <span key={i} style={{display: 'inline-block', marginRight: '0.24em', opacity: ez(t, at + i * per, at + i * per + 0.12), transform: `translateY(${(1 - p) * 40}px)`}}>{w}</span>;
    })}
  </div>
);

const Who: React.FC<{t: number; p: StoryProxProps; label: string; dark?: boolean}> = ({t, p, label, dark}) => {
  const k = sp(t, 0.15, {damping: 11, stiffness: 200});
  const col = dark ? '#2A2418' : '#fff';
  return (
    <div style={abs(80, 250, {display: 'flex', alignItems: 'center', gap: 22, opacity: ez(t, 0.1, 0.3)})}>
      <div style={{width: 110, height: 110, borderRadius: 55, overflow: 'hidden', border: `4px solid ${dark ? '#2A2418' : 'rgba(255,255,255,.9)'}`, transform: `scale(${k})`, background: '#222', display: 'flex', alignItems: 'center', justifyContent: 'center', font: `800 48px/1 ${BODY}`, color: '#fff'}}>
        {p.avatar ? <Img src={staticFile(p.avatar)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : 'E'}
      </div>
      <div style={{transform: `translateX(${(1 - ez(t, 0.25, 0.6)) * -30}px)`}}>
        <div style={{font: `800 40px/1.1 ${BODY}`, color: col}}>{p.nome}</div>
        <div style={{font: `600 28px/1.2 ${BODY}`, color: col, opacity: 0.85, marginTop: 4}}>{label}</div>
      </div>
    </div>
  );
};

const Reply: React.FC<{t: number; dark?: boolean}> = ({t, dark}) => (
  <div style={abs(80, 1500, {width: 920, textAlign: 'center', padding: 30, borderRadius: 999, boxSizing: 'border-box', font: `700 38px/1 ${BODY}`,
    background: dark ? 'rgba(0,0,0,.08)' : 'rgba(255,255,255,.14)', border: `2px solid ${dark ? 'rgba(0,0,0,.25)' : 'rgba(255,255,255,.35)'}`, color: dark ? '#2A2418' : '#fff',
    opacity: ez(t, 4.3, 4.8), transform: `scale(${(0.9 + 0.1 * sp(t, 4.3)) * (t > 5 ? 1 + 0.02 * Math.sin((t - 5) * 6) : 1)})`})}>💬 Responde a este story</div>
);

const Pergunta: React.FC<{p: StoryProxProps; t: number}> = ({p, t}) => {
  const drop = sp(t, 0.5, {damping: 12, stiffness: 120});
  const typed = p.titulo.slice(0, Math.round(ez(t, 1.1, 2.4, 0, p.titulo.length, Easing.linear)));
  return (
    <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 20% 10%, #8B5CF6 0%, #6D28D9 40%, #1E0B4B 100%)'}}>
      <Who t={t} p={p} label="Pergunta para ti" />
      <div style={abs(110, 560 - (1 - drop) * 500, {width: 860, background: '#fff', borderRadius: 44, overflow: 'hidden', boxShadow: '0 40px 90px rgba(0,0,0,.45)', transform: `rotate(${-2 - (1 - drop) * 12}deg)`, opacity: ez(t, 0.5, 0.7)})}>
        <div style={{background: 'linear-gradient(90deg, #F58529, #DD2A7B, #8134AF)', padding: '26px 40px', font: `800 34px/1 ${BODY}`, color: '#fff', letterSpacing: '.06em'}}>UMA PERGUNTA PARA TI</div>
        <div style={{color: '#111', padding: '40px 44px 20px', font: `800 66px/1.12 ${DISPLAY}`, letterSpacing: '-.02em', minHeight: 230}}>{typed}<span style={{opacity: t < 2.5 && t % 0.6 < 0.3 ? 1 : 0}}>|</span></div>
        <div style={{margin: '10px 44px 44px', padding: '28px 30px', borderRadius: 22, background: '#F1F1F4', color: '#8E8E93', font: `500 34px/1 ${BODY}`}}>Escreve a tua resposta…<span style={{color: '#8134AF', opacity: t > 2.6 && t % 0.8 < 0.4 ? 1 : 0}}>|</span></div>
      </div>
      <div style={abs(110, 1150, {width: 860, font: `500 40px/1.35 ${BODY}`, color: '#fff', opacity: ez(t, 2.7, 3.2), transform: `translateY(${(1 - ez(t, 2.7, 3.2)) * 30}px)`})}>{p.texto}</div>
      <Reply t={t} />
    </AbsoluteFill>
  );
};

const Dica: React.FC<{p: StoryProxProps; t: number}> = ({p, t}) => {
  const per = 2 * (920 + 360);
  return (
    <AbsoluteFill style={{background: '#0A1020'}}>
      <div style={{position: 'absolute', inset: 0, opacity: ez(t, 0, 0.6), backgroundImage: 'radial-gradient(rgba(140,180,255,.22) 1.6px, transparent 1.6px)', backgroundSize: '36px 36px', transform: `translateY(${t * 6}px)`}} />
      <Who t={t} p={p} label="Dica extra" />
      <div style={abs(80, 470, {background: '#C8FF4D', color: '#0A1020', font: `900 44px/1 ${BODY}`, padding: '18px 30px', borderRadius: 16, letterSpacing: '.04em', transform: `translateX(${(1 - ez(t, 0.5, 0.9)) * -400}px)`})}>💡 DICA</div>
      <Words t={t} at={0.9} text={p.titulo} style={abs(80, 580, {width: 920, font: `800 88px/1.05 ${DISPLAY}`, letterSpacing: '-.03em', color: '#fff'})} />
      <svg width={920} height={360} style={abs(80, 940)}>
        <rect x={2} y={2} width={916} height={356} rx={30} fill="rgba(200,255,77,.06)" stroke="#C8FF4D" strokeWidth={3} strokeDasharray={per} strokeDashoffset={per * (1 - ez(t, 2.0, 2.8))} />
      </svg>
      <div style={abs(124, 980, {width: 830, font: `500 44px/1.4 ${BODY}`, color: '#fff', opacity: ez(t, 2.6, 3.1)})}>{p.texto}</div>
      <Reply t={t} />
    </AbsoluteFill>
  );
};

const Bastidores: React.FC<{p: StoryProxProps; t: number}> = ({p, t}) => {
  const drop = sp(t, 0.4, {damping: 13, stiffness: 110});
  const develop = ez(t, 1.0, 2.4);
  const note = `${p.titulo} — ${p.texto}`;
  const chars = Math.round(ez(t, 2.2, 4.2, 0, note.length, Easing.linear));
  const img = p.frame || p.avatar;
  return (
    <AbsoluteFill style={{background: '#EFE7DA'}}>
      <Who t={t} p={p} label="Bastidores" dark />
      <div style={abs(190, 410 - (1 - drop) * 300, {width: 740, padding: '30px 30px 120px', boxSizing: 'border-box', background: '#fff', boxShadow: '0 30px 70px rgba(0,0,0,.25)', transform: `rotate(${-4 + (1 - drop) * 14}deg) scale(${1.15 - 0.15 * drop})`, opacity: ez(t, 0.4, 0.6)})}>
        <div style={{width: '100%', height: 600, background: '#EEE', overflow: 'hidden', position: 'relative'}}>
          {img ? <Img src={staticFile(img)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: `brightness(${2 - develop}) saturate(${develop}) blur(${(1 - develop) * 6}px)`}} /> : null}
        </div>
        <div style={abs(40, 640, {font: `700 54px/1 ${HAND}`, color: '#2A2418', opacity: ez(t, 1.6, 1.9)})}>bastidores ✍️</div>
      </div>
      <div style={abs(110, 1190, {width: 860, font: `700 50px/1.15 ${HAND}`, color: '#2A2418'})}>{note.slice(0, chars)}</div>
      <Reply t={t} dark />
    </AbsoluteFill>
  );
};

const Reflexao: React.FC<{p: StoryProxProps; t: number}> = ({p, t}) => {
  const q = sp(t, 0.3, {damping: 9, stiffness: 120});
  const sig = '— Erikson';
  return (
    <AbsoluteFill style={{background: 'linear-gradient(160deg, #F59E0B 0%, #EA580C 55%, #7C2D12 100%)'}}>
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at ${30 + 40 * t / 7}% 30%, rgba(255,255,255,.18), transparent 45%)`}} />
      <Who t={t} p={p} label="O que penso" />
      <div style={abs(60, 340, {font: `900 420px/1 Georgia, serif`, color: '#fff', opacity: 0.25 * q, transform: `scale(${0.4 + 0.6 * q})`, transformOrigin: 'left top'})}>“</div>
      <Words t={t} at={0.9} text={p.titulo} per={0.09} style={abs(90, 580, {width: 900, font: `800 92px/1.08 ${DISPLAY}`, letterSpacing: '-.03em', color: '#fff'})} />
      <div style={abs(90, 1000, {width: 900, font: `500 44px/1.35 ${BODY}`, color: '#fff', opacity: ez(t, 2.4, 2.9)})}>
        {p.texto}
        <div style={{marginTop: 28, font: `700 54px/1 ${HAND}`}}>{sig.slice(0, Math.round(ez(t, 3.2, 3.8, 0, sig.length, Easing.linear)))}</div>
      </div>
      <Reply t={t} />
    </AbsoluteFill>
  );
};

const Lembrete: React.FC<{p: StoryProxProps; t: number}> = ({p, t}) => {
  const up = sp(t, 0.6, {damping: 15, stiffness: 110});
  const pulse = 1 + 0.08 * Math.max(0, Math.sin((t - 2) * 5));
  const img = p.frame || p.avatar;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 80% 0%, #DB2777 0%, #7E22CE 45%, #120826 100%)'}}>
      <Who t={t} p={p} label="Vídeo novo" />
      <Words t={t} at={0.4} text={p.titulo} style={abs(80, 410, {width: 920, font: `800 58px/1.12 ${DISPLAY}`, color: '#fff'})} />
      <div style={abs(280, 620 + (1 - up) * 900, {width: 520, height: 860, borderRadius: 70, background: '#000', padding: 16, boxSizing: 'border-box', boxShadow: '0 40px 100px rgba(0,0,0,.5)'})}>
        <div style={{width: '100%', height: '100%', borderRadius: 56, overflow: 'hidden', background: '#111'}}>
          {img ? <Img src={staticFile(img)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.05 + 0.05 * t / 7})`, filter: 'brightness(.85)'}} /> : null}
        </div>
        <div style={abs(40, 40, {background: '#fff', color: '#111', font: `800 30px/1 ${BODY}`, padding: '14px 24px', borderRadius: 999, opacity: ez(t, 1.4, 1.7)})}>
          <span style={{color: '#E11D48', opacity: t % 1 < 0.5 ? 1 : 0.3}}>●</span> NOVO REEL
        </div>
        <div style={abs(190, 360, {width: 140, height: 140, borderRadius: 70, background: 'rgba(255,255,255,.92)', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${sp(t, 1.6, {damping: 8}) * pulse})`})}>
          <div style={{borderLeft: '52px solid #111', borderTop: '32px solid transparent', borderBottom: '32px solid transparent', marginLeft: 14}} />
        </div>
      </div>
      <Reply t={t} />
    </AbsoluteFill>
  );
};

const SFX: Record<StoryProxProps['tipo'], [string, number, number][]> = {
  pergunta: [['pop', 0.15, 0.6], ['whoosh', 0.5, 0.6], ['pop', 0.8, 0.6], ['type', 1.2, 0.35], ['type', 1.5, 0.35], ['type', 1.8, 0.35], ['type', 2.1, 0.35], ['pop', 4.3, 0.7]],
  dica: [['pop', 0.15, 0.6], ['whoosh', 0.5, 0.6], ['pop', 0.9, 0.5], ['riser', 1.9, 0.4], ['chime', 2.7, 0.5], ['pop', 4.3, 0.7]],
  bastidores: [['pop', 0.15, 0.6], ['whoosh', 0.4, 0.6], ['flip', 0.8, 0.8], ['spot', 1.0, 0.4], ['type', 2.3, 0.3], ['type', 2.9, 0.3], ['type', 3.5, 0.3], ['pop', 4.3, 0.7]],
  reflexao: [['pop', 0.15, 0.6], ['impacto', 0.3, 0.6], ['whoosh', 0.9, 0.4], ['type', 3.2, 0.35], ['type', 3.5, 0.35], ['pop', 4.3, 0.7]],
  lembrete: [['pop', 0.15, 0.6], ['whoosh', 0.6, 0.7], ['pop', 1.4, 0.5], ['pop', 1.6, 0.8], ['chime', 1.7, 0.5], ['pop', 4.3, 0.7]],
};

export const StoryProx: React.FC<StoryProxProps> = (p) => {
  const t = useCurrentFrame() / FPS;
  const {durationInFrames} = useVideoConfig();
  const V = {pergunta: Pergunta, dica: Dica, bastidores: Bastidores, reflexao: Reflexao, lembrete: Lembrete}[p.tipo];
  return (
    <AbsoluteFill style={{fontFamily: BODY}}>
      <V p={p} t={t} />
      <Audio src={staticFile('sfx/bed.mp3')} volume={(f) => 0.16 * interpolate(f, [0, 10, durationInFrames - 20, durationInFrames], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
      {SFX[p.tipo].map(([n, at, v], i) => (
        <Sequence key={i} from={Math.round(at * FPS)} durationInFrames={45}>
          <Audio src={staticFile(`sfx/${n}.wav`)} volume={v} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
