import React from "react";
import { Composition } from "remotion";
import "./marca/fuentes";
import { VideoNutricion, calcularMetadatos } from "./video/VideoNutricion";
import { PruebaRender } from "./pruebas/PruebaRender";
import { VIDEO_DEMO } from "./demo/videoDemo";
import { PlacaDemo } from "./especiales";

export const RemotionRoot: React.FC = () => (
  <>
    {/* El motor de todos los videos (el nombre viene de la fábrica original y lo usan los scripts: no cambiarlo). */}
    <Composition id="VideoNutricion" component={VideoNutricion} width={1080} height={1920} fps={30} durationInFrames={1650} defaultProps={VIDEO_DEMO} calculateMetadata={calcularMetadatos} />
    <Composition id="PruebaRender" component={PruebaRender} width={1080} height={1920} fps={30} durationInFrames={90} />
    <Composition id="Placa-Final" component={PlacaDemo} width={1080} height={1920} fps={30} durationInFrames={150} />
  </>
);
