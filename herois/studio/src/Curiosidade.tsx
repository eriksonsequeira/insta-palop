import React from "react";
import { AbsoluteFill } from "remotion";
import { loadFont as loadLilita } from "@remotion/google-fonts/LilitaOne";
import { loadFont as loadFredoka } from "@remotion/google-fonts/Fredoka";
import { C } from "./Heroi";

const { fontFamily: LILITA } = loadLilita();
const { fontFamily: FREDOKA } = loadFredoka("normal", { weights: ["500", "700"] });

export type CuriosidadeProps = {
  titulo: string; // gancho curto, em maiúsculas
  texto: string; // o facto (até ~55 palavras)
  emoji: string;
  pais: string; // "Moçambique", "Mali", "África" ...
  fonte: string; // nome curto da fonte principal
  numero: number;
};

// Faixas tipo tecido (kente) no topo e no fundo — sem texto, sem bandeiras
const Faixa: React.FC<{ top?: number; bottom?: number }> = ({ top, bottom }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top, bottom, height: 46, display: "flex" }}>
    {Array.from({ length: 24 }).map((_, i) => (
      <div key={i} style={{ flex: 1, background: [C.ochre, C.terra, C.gold, C.ink][i % 4] }} />
    ))}
  </div>
);

export const Curiosidade: React.FC<CuriosidadeProps> = (p) => {
  // o texto encolhe com o comprimento para nunca tocar na faixa de baixo
  const n = p.texto.length;
  const tamTexto = n > 230 ? 44 : n > 190 ? 48 : n > 150 ? 54 : 60;
  const tamTitulo = p.titulo.length > 28 ? 84 : p.titulo.length > 18 ? 100 : 120;
  const tamEmoji = n > 190 || p.titulo.length > 28 ? 120 : 170;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 30%, #34398a 0%, ${C.indigo} 55%, #15173d 100%)`,
        fontFamily: FREDOKA,
      }}
    >
      <Faixa top={150} />
      <Faixa bottom={300} />
      <div style={{ position: "absolute", top: 260, left: 80, right: 80, bottom: 400, display: "flex",
                    flexDirection: "column", alignItems: "center", textAlign: "center" }}>
        <div style={{ background: C.gold, color: C.ink, fontFamily: LILITA, fontSize: 64, letterSpacing: 3,
                      padding: "14px 44px", borderRadius: 60, transform: "rotate(-2deg)",
                      boxShadow: "0 10px 0 rgba(0,0,0,.35)" }}>
          SABIAS QUE…?
        </div>
        <div style={{ fontSize: tamEmoji, lineHeight: 1, marginTop: 40 }}>{p.emoji}</div>
        <div style={{ fontFamily: LILITA, fontSize: tamTitulo, lineHeight: 1.02, color: C.cream, marginTop: 28,
                      textShadow: "0 8px 0 rgba(0,0,0,.4)" }}>
          {p.titulo.toUpperCase()}
        </div>
        <div style={{ fontSize: tamTexto, lineHeight: 1.3, color: C.cream, fontWeight: 500, marginTop: 34 }}>
          {p.texto}
        </div>
        <div style={{ marginTop: "auto", paddingTop: 30, display: "flex", gap: 20, alignItems: "center" }}>
          <div style={{ background: C.terra, color: C.cream, fontWeight: 700, fontSize: 40, padding: "10px 30px",
                        borderRadius: 40 }}>
            📍 {p.pais}
          </div>
          <div style={{ color: "rgba(255,244,222,.65)", fontSize: 32 }}>Fonte: {p.fonte}</div>
        </div>
      </div>
      <div style={{ position: "absolute", bottom: 215, left: 0, right: 0, textAlign: "center", color: C.cream,
                    fontWeight: 700, fontSize: 40 }}>
        🎬 Um herói novo todos os dias às <span style={{ color: C.gold }}>18h</span>
      </div>
      <div style={{ position: "absolute", top: 70, left: 0, right: 0, textAlign: "center", color: C.gold,
                    fontFamily: LILITA, fontSize: 44, letterSpacing: 2 }}>
        HERÓIS DE ÁFRICA · CURIOSIDADE #{p.numero}
      </div>
    </AbsoluteFill>
  );
};
