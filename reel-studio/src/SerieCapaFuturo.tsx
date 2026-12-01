import React from 'react';
import {AbsoluteFill} from 'remotion';
import {loadFont as loadDisp} from '@remotion/google-fonts/SpaceGrotesk';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';
import type {SerieCapaProps} from './SerieCapa';

const {fontFamily: DISP} = loadDisp('normal', {weights: ['500', '700'], subsets: ['latin', 'latin-ext']});
const {fontFamily: MONO} = loadMono('normal', {weights: ['400', '700'], subsets: ['latin', 'latin-ext']});

const CY = '#3DF2FF';
const VIO = '#B78CFF';
const INK = '#EAF2FF';

/** Capa da série em versão futurista (HUD). O essencial fica no centro 3:4 (y 240–1680). */
export const SerieCapaFuturo: React.FC<SerieCapaProps> = ({ep, titulo, destaque, emoji, carimbo}) => {
  const n = String(ep).padStart(2, '0');
  const bracket = (x: number, y: number, dx: number, dy: number, c = CY, l = 60) => <path d={`M${x} ${y + dy * l} V${y} H${x + dx * l}`} stroke={c} strokeWidth={5} fill="none" />;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(120% 70% at 50% 0%, #10183A 0%, #05060B 60%)', fontFamily: DISP, color: INK, overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: -700, right: -700, bottom: -40, height: 900, transformOrigin: 'bottom', transform: 'perspective(500px) rotateX(62deg)',
        backgroundImage: 'linear-gradient(rgba(61,242,255,.4) 2px, transparent 2px), linear-gradient(90deg, rgba(61,242,255,.4) 2px, transparent 2px)', backgroundSize: '90px 90px',
        WebkitMaskImage: 'linear-gradient(0deg, #000 30%, transparent 95%)'}} />
      {Array.from({length: 30}, (_, i) => (
        <div key={i} style={{position: 'absolute', left: (i * 397) % 1080, top: (i * 263) % 1920, width: 4, height: 4, borderRadius: 4, background: i % 3 ? CY : VIO, boxShadow: `0 0 10px ${CY}`, opacity: 0.7}} />
      ))}
      <div style={{position: 'absolute', inset: 0, backgroundImage: 'repeating-linear-gradient(0deg, rgba(255,255,255,.025) 0 1px, transparent 1px 4px)'}} />
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
        {bracket(40, 40, 1, 1)}{bracket(1040, 40, -1, 1)}{bracket(40, 1880, 1, -1)}{bracket(1040, 1880, -1, -1)}
      </svg>

      <div style={{position: 'absolute', left: 0, right: 0, top: 300, textAlign: 'center', fontFamily: MONO, fontWeight: 700, fontSize: 30, letterSpacing: '.22em', color: VIO, textShadow: `0 0 16px ${VIO}`}}>
        // SÉRIE · IDEIAS DE NEGÓCIO COM IA
      </div>

      {/* painel HUD com o número */}
      <div style={{position: 'absolute', left: 140, width: 800, top: 390, height: 640, borderRadius: 30, background: 'linear-gradient(160deg, rgba(30,42,78,.75), rgba(10,14,30,.85))',
        border: `2px solid ${CY}88`, boxShadow: `0 0 60px ${CY}33, inset 0 0 40px ${CY}14`, textAlign: 'center'}}>
        <div style={{marginTop: 46, fontFamily: MONO, fontWeight: 700, fontSize: 36, letterSpacing: '.18em', color: CY, textShadow: `0 0 14px ${CY}`}}>IDEIA DE NEGÓCIO</div>
        <div style={{fontWeight: 700, fontSize: 360, lineHeight: 1.05, letterSpacing: '-.04em', marginTop: 10, color: INK,
          textShadow: `-6px 0 ${VIO}aa, 6px 0 ${CY}aa, 0 0 50px ${CY}66`}}>#{n}</div>
        <div style={{height: 2, margin: '0 60px', background: `linear-gradient(90deg, transparent, ${CY}, transparent)`}} />
        <div style={{marginTop: 26, fontFamily: MONO, fontSize: 30, color: '#7E8AA8', letterSpacing: '.1em'}}>COM IA ✓ · PARA COMEÇAR JÁ ✓</div>
        <svg width={800} height={640} style={{position: 'absolute', left: 0, top: 0}}>
          {bracket(0, 0, 1, 1, CY, 40)}{bracket(800, 0, -1, 1, CY, 40)}{bracket(0, 640, 1, -1, CY, 40)}{bracket(800, 640, -1, -1, CY, 40)}
        </svg>
      </div>

      <div style={{position: 'absolute', right: 110, top: 960, transform: 'rotate(-4deg)', border: `3px solid ${VIO}`, borderRadius: 14, padding: '12px 26px', color: VIO, background: 'rgba(5,6,11,.75)',
        fontFamily: MONO, fontWeight: 700, fontSize: 46, letterSpacing: '.06em', textShadow: `0 0 18px ${VIO}`, boxShadow: `0 0 30px ${VIO}66`}}>{carimbo}</div>

      <div style={{position: 'absolute', left: 60, right: 60, top: 1150, textAlign: 'center', fontWeight: 700, fontSize: 92, lineHeight: 1.04, letterSpacing: '-.03em'}}>
        <div>{emoji} {titulo}</div>
        <div style={{background: `linear-gradient(90deg, ${CY}, ${VIO})`, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'}}>{destaque}</div>
      </div>

      <div style={{position: 'absolute', left: 0, right: 0, top: 1540, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22}}>
        <div style={{width: 92, height: 92, borderRadius: 46, border: `3px solid ${CY}`, boxShadow: `0 0 24px ${CY}88`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 52, color: CY}}>E</div>
        <div style={{fontSize: 40, fontWeight: 700}}>@erikson_sequeira</div>
        <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 28, padding: '10px 18px', border: `2px solid ${CY}`, color: CY, borderRadius: 10}}>EP.{n}</div>
      </div>
    </AbsoluteFill>
  );
};
