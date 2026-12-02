import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont} from '@remotion/google-fonts/Inter';

const {fontFamily} = loadFont('normal', {weights: ['500', '600', '700', '800'], subsets: ['latin', 'latin-ext']});

/** Reel de partilha de vídeo de terceiros (com fonte): fundo preto, autor, título, vídeo 16:9 e legendas em PT. */
export type RepostProps = {
  video: string;      // ficheiro em public/
  avatar: string;     // ficheiro em public/
  nome: string;
  handle: string;
  titulo: string;
  fonte: string;      // ex.: "Tesla · vídeo oficial"
  legendas: {s: number; e: number; t: string}[];
  musica?: string;    // ficheiro em public/: substitui o som original do vídeo
};

export const Repost: React.FC<RepostProps> = ({video, avatar, nome, handle, titulo, fonte, legendas, musica}) => {
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = f / fps;
  const sub = legendas.find((l) => t >= l.s && t < l.e);
  const intro = interpolate(f, [0, 12], [0, 1], {extrapolateRight: 'clamp'});
  // zona segura: o Instagram corta ~9% de cada lado em ecrãs altos (iPhone) e os botões ficam à direita
  const L = 115, VW = 850, VH = Math.round(VW * 9 / 16), VT = 850;
  return (
    <AbsoluteFill style={{background: '#000', fontFamily, color: '#fff'}}>
      {musica && <Audio src={staticFile(musica)} volume={(fr) => 0.9 * interpolate(fr, [0, 15, durationInFrames - 60, durationInFrames], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />}
      {/* autor */}
      <div style={{position: 'absolute', left: L, top: 470, display: 'flex', alignItems: 'center', gap: 24, opacity: intro}}>
        <Img src={staticFile(avatar)} style={{width: 120, height: 120, borderRadius: 60, objectFit: 'cover', border: '3px solid #333'}} />
        <div>
          <div style={{fontSize: 42, fontWeight: 700, letterSpacing: '-.01em'}}>{nome}</div>
          <div style={{fontSize: 31, fontWeight: 500, color: '#A8A8A8', marginTop: 4}}>{handle}</div>
        </div>
      </div>
      {/* título */}
      <div style={{position: 'absolute', left: L, width: VW - 30, top: 630, fontSize: 46, fontWeight: 700, lineHeight: 1.22, letterSpacing: '-.015em', opacity: intro}}>{titulo}</div>
      {/* vídeo */}
      <div style={{position: 'absolute', left: L, top: VT, width: VW, height: VH, overflow: 'hidden', background: '#111', borderRadius: 22}}>
        <OffthreadVideo src={staticFile(video)} muted={!!musica} style={{width: VW, height: VH, objectFit: 'cover'}} />
        {sub && (
          <div style={{position: 'absolute', left: 30, right: 30, bottom: 22, textAlign: 'center', fontSize: 31, fontWeight: 800, lineHeight: 1.25, color: '#FFE15A',
            textShadow: '0 2px 6px rgba(0,0,0,.95), 0 0 2px #000, 0 0 12px rgba(0,0,0,.8)'}}>{sub.t}</div>
        )}
      </div>
      {/* fonte */}
      <div style={{position: 'absolute', left: L, top: VT + VH + 24, fontSize: 28, fontWeight: 600, color: '#A8A8A8'}}>
        🎬 Fonte: <span style={{color: '#fff'}}>{fonte}</span>
      </div>
    </AbsoluteFill>
  );
};
