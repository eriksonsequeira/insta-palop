import React from "react";
import { Composition } from "remotion";
import { Reel, ReelProps } from "./Reel";
import { Talk, TalkProps } from "./Talk";
import { StoryInfo, StoryInfoProps } from "./StoryInfo";
import { StoryProx, StoryProxProps } from "./StoryProx";
import { SerieCapa, SerieCapaProps } from "./SerieCapa";
import { SerieCapaFuturo } from "./SerieCapaFuturo";
import { Repost, RepostProps } from "./Repost";

const defaults: ReelProps = {
  fps: 30,
  duration: 10,
  audio: null,
  music: null,
  accent: "#A78BFA",
  label: "Inteligência Artificial",
  handle: "@erikson_sequeira",
  sentences: [],
};

const talkDefaults: TalkProps = {
  fps: 30, duration: 10, speechEnd: 8, video: "talk.mp4", music: null, accent: "#A78BFA",
  handle: "@erikson_sequeira", words: [], zooms: [0], overlays: [], cta: "",
};

const storyDefaults: StoryInfoProps = {
  tipo: "dado", titulo: "das pequenas empresas já usam IA", texto: "Exemplo", destaque: "66%", fonte: "Exemplo",
  handle: "@erikson_sequeira", cta: "Segue @erikson_sequeira para mais",
};

export const Root: React.FC = () => (
  <>
  <Composition id="SerieCapa" component={SerieCapa} width={1080} height={1920} fps={30} durationInFrames={1}
    defaultProps={{ep: 1, titulo: "Assistente virtual", destaque: "para restaurantes", emoji: "🍽️", carimbo: "SEM EMPRESA", foto: ""} as SerieCapaProps} />
  <Composition id="SerieCapaFuturo" component={SerieCapaFuturo} width={1080} height={1920} fps={30} durationInFrames={1}
    defaultProps={{ep: 2, titulo: "Lojas online", destaque: "para o teu bairro", emoji: "🏪", carimbo: "SEM STOCK", foto: ""} as SerieCapaProps} />
  <Composition id="Repost" component={Repost} width={1080} height={1920} fps={30} durationInFrames={30 * 68}
    calculateMetadata={({props}) => ({durationInFrames: Math.round(30 * ((props as RepostProps & {dur?: number}).dur ?? 68))})}
    defaultProps={{video: "", avatar: "", nome: "", handle: "", titulo: "", fonte: "", legendas: []} as RepostProps} />
  <Composition id="StoryProx" component={StoryProx} width={1080} height={1920} fps={30} durationInFrames={210}
    defaultProps={{tipo: "pergunta", titulo: "Exemplo?", texto: "Exemplo", avatar: "", frame: "", nome: "Erikson Sequeira"} as StoryProxProps} />
  <Composition id="StoryInfo" component={StoryInfo} width={1080} height={1920} fps={30} durationInFrames={210} defaultProps={storyDefaults} />
  <Composition
    id="Talk"
    component={Talk}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={talkDefaults}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.ceil(props.duration * props.fps), fps: props.fps })}
  />
  <Composition
    id="Reel"
    component={Reel}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={defaults}
    calculateMetadata={({ props }) => ({
      durationInFrames: Math.ceil(props.duration * props.fps),
      fps: props.fps,
    })}
  />
</>
);
