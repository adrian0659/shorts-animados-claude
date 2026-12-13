import React from "react";
import { Composition } from "remotion";
import "./fuente";
import { Prueba } from "./Prueba";
import { Short, duracionTotal } from "./Short";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="SoldadoElite" component={Short} durationInFrames={duracionTotal()} fps={30} width={1080} height={1920} />
    <Composition id="Prueba" component={Prueba} durationInFrames={30} fps={30} width={1080} height={1920} />
  </>
);
