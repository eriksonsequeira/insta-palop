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
  const VH = 608; // 1080 x 608 (16:9)
  const VT = 930;
  return (
    <AbsoluteFill style={{background: '#000', fontFamily, color: '#fff'}}>
      {musica && <Audio src={staticFile(musica)} volume={(fr) => 0.9 * interpolate(fr, [0, 15, durationInFrames - 60, durationInFrames], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />}
      {/* autor */}
      <div style={{position: 'absolute', left: 40, top: 520, display: 'flex', alignItems: 'center', gap: 26, opacity: intro}}>
        <Img src={staticFile(avatar)} style={{width: 132, height: 132, borderRadius: 66, objectFit: 'cover', border: '3px solid #333'}} />
        <div>
          <div style={{fontSize: 46, fontWeight: 700, letterSpacing: '-.01em'}}>{nome}</div>
          <div style={{fontSize: 34, fontWeight: 500, color: '#A8A8A8', marginTop: 4}}>{handle}</div>
        </div>
      </div>
      {/* título */}
      <div style={{position: 'absolute', left: 40, right: 40, top: 690, fontSize: 52, fontWeight: 700, lineHeight: 1.2, letterSpacing: '-.015em', opacity: intro}}>{titulo}</div>
      {/* vídeo */}
      <div style={{position: 'absolute', left: 0, top: VT, width: 1080, height: VH, overflow: 'hidden', background: '#111'}}>
        <OffthreadVideo src={staticFile(video)} muted={!!musica} style={{width: 1080, height: VH, objectFit: 'cover'}} />
        {sub && (
          <div style={{position: 'absolute', left: 60, right: 60, bottom: 34, textAlign: 'center', fontSize: 36, fontWeight: 800, lineHeight: 1.25, color: '#FFE15A',
            textShadow: '0 2px 6px rgba(0,0,0,.95), 0 0 2px #000, 0 0 12px rgba(0,0,0,.8)'}}>{sub.t}</div>
        )}
      </div>
      {/* fonte */}
      <div style={{position: 'absolute', left: 40, top: VT + VH + 26, fontSize: 30, fontWeight: 600, color: '#A8A8A8'}}>
        🎬 Fonte: <span style={{color: '#fff'}}>{fonte}</span>
      </div>
    </AbsoluteFill>
  );
};
