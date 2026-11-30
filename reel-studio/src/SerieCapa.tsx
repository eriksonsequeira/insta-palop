import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {loadFont as loadSerif} from '@remotion/google-fonts/DMSerifDisplay';
import {loadFont as loadMono} from '@remotion/google-fonts/SpaceMono';
import {loadFont as loadBody} from '@remotion/google-fonts/Inter';

const {fontFamily: SERIF} = loadSerif('normal', {weights: ['400'], subsets: ['latin', 'latin-ext']});
const {fontFamily: MONO} = loadMono('normal', {weights: ['400', '700'], subsets: ['latin', 'latin-ext']});
const {fontFamily: BODY} = loadBody('normal', {weights: ['600', '700', '800'], subsets: ['latin', 'latin-ext']});

/** Capa da série "Ideias de negócio com IA" (1080x1920). O essencial fica no centro 3:4 (y 240–1680) para a grelha do perfil. */
export type SerieCapaProps = {
  ep: number;
  titulo: string;     // ex.: "Assistente virtual"
  destaque: string;   // ex.: "para restaurantes" (itálico vermelho)
  emoji: string;      // ex.: "🍽️"
  carimbo: string;    // ex.: "SEM EMPRESA"
  foto: string;       // ficheiro em public/ ('' = monograma)
};

const RED = '#E63B2E';
const INK = '#1A1410';

export const SerieCapa: React.FC<SerieCapaProps> = ({ep, titulo, destaque, emoji, carimbo, foto}) => {
  const n = String(ep).padStart(2, '0');
  const teeth = `polygon(${Array.from({length: 41}, (_, i) => `${(i / 40) * 100}% ${i % 2 ? 100 : 98}%`).join(',')}, 100% 0, 0 0)`;
  return (
    <AbsoluteFill style={{background: '#F3EBDD', fontFamily: BODY, color: INK}}>
      <div style={{position: 'absolute', inset: 0, opacity: 0.5, backgroundImage: 'repeating-linear-gradient(0deg, rgba(120,90,50,.05) 0 2px, transparent 2px 7px)'}} />
      <div style={{position: 'absolute', left: 40, right: 40, top: 40, bottom: 40, border: '3px solid rgba(26,20,16,.18)', borderRadius: 8}} />
      <div style={{position: 'absolute', left: 54, right: 54, top: 54, bottom: 54, border: '1.5px solid rgba(26,20,16,.12)', borderRadius: 6}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 22, background: RED}} />

      {/* série */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 290, textAlign: 'center', fontFamily: MONO, fontWeight: 700, fontSize: 31, letterSpacing: '.2em', color: RED}}>
        SÉRIE · IDEIAS DE NEGÓCIO COM IA
      </div>

      {/* bilhete com o número */}
      <div style={{position: 'absolute', left: 130, width: 820, top: 380, transform: 'rotate(-2deg)', filter: 'drop-shadow(0 30px 50px rgba(60,40,20,.28))'}}>
        <div style={{background: '#FFFDF8', clipPath: teeth, padding: '50px 60px 90px', fontFamily: MONO, textAlign: 'center'}}>
          <div style={{fontSize: 40, fontWeight: 700, letterSpacing: '.14em'}}>IDEIA DE NEGÓCIO</div>
          <div style={{borderTop: '4px dashed rgba(26,20,16,.35)', margin: '26px 0 6px'}} />
          <div style={{fontFamily: SERIF, fontSize: 330, lineHeight: 1, color: INK}}>#{n}</div>
          <div style={{borderTop: '4px dashed rgba(26,20,16,.35)', margin: '6px 0 24px'}} />
          <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 34}}><span>COM IA</span><span>✓</span></div>
          <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 34, marginTop: 10}}><span>PARA COMEÇAR JÁ</span><span>✓</span></div>
        </div>
      </div>

      {/* título */}
      <div style={{position: 'absolute', left: 70, right: 70, top: 1140, textAlign: 'center', fontFamily: SERIF, fontSize: 90, lineHeight: 1.02}}>
        <div>{emoji} {titulo}</div>
        <div style={{color: RED, fontStyle: 'italic'}}>{destaque}</div>
      </div>

      {/* carimbo */}
      <div style={{position: 'absolute', right: 90, top: 905, transform: 'rotate(-9deg)', border: `9px solid ${RED}`, borderRadius: 18, padding: '12px 26px', color: RED,
        fontFamily: MONO, fontWeight: 700, fontSize: 48, letterSpacing: '.04em', mixBlendMode: 'multiply', background: 'rgba(243,235,221,.4)'}}>{carimbo}</div>

      {/* autor */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1560, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22}}>
        <div style={{width: 96, height: 96, borderRadius: 48, overflow: 'hidden', background: RED, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SERIF, fontSize: 60, border: `4px solid ${INK}`}}>
          {foto ? <Img src={staticFile(foto)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : 'E'}
        </div>
        <div style={{fontSize: 40, fontWeight: 800}}>@erikson_sequeira</div>
        <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 30, padding: '10px 18px', background: INK, color: '#F3EBDD', borderRadius: 10}}>EP. {n}</div>
      </div>
    </AbsoluteFill>
  );
};
