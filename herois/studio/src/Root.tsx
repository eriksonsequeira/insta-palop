import React from "react";
import { Composition } from "remotion";
import { Heroi, HeroiProps } from "./Heroi";

export const Root: React.FC = () => (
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
);
