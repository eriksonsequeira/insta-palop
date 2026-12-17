import React from "react";
import { Composition } from "remotion";
import { Heroi, HeroiProps } from "./Heroi";
import { Curiosidade, CuriosidadeProps } from "./Curiosidade";

export const Root: React.FC = () => (
  <>
  <Composition
    id="Heroi"
    component={Heroi}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={{ heroi: "", datas: "", paises: "", episodio: 1, serie: "Heróis de África", conta: "@herois_africanos", proximo: "", cta: null, musica: null, cenas: [] } as HeroiProps}
    calculateMetadata={({ props }) => {
      const u = props.cenas[props.cenas.length - 1];
      return { durationInFrames: u ? u.from + u.dur : 300 };
    }}
  />
  <Composition
    id="Curiosidade"
    component={Curiosidade}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={1}
    defaultProps={{ titulo: "O deserto que já foi verde", texto: "Há cerca de 6 mil anos, o Saara tinha lagos, rios e savanas cheias de hipopótamos e girafas. As pinturas nas rochas do Tassili n'Ajjer, na Argélia, ainda mostram esses animais.", emoji: "🦒", pais: "Argélia", fonte: "UNESCO", numero: 1 } as CuriosidadeProps}
  />
  </>
);
