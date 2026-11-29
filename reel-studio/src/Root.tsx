import React from "react";
import { Composition } from "remotion";
import { Reel, ReelProps } from "./Reel";
import { Talk, TalkProps } from "./Talk";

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

export const Root: React.FC = () => (
  <>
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
