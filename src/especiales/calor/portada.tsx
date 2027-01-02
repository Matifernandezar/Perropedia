// Portada del episodio «Golpe de calor: enfriá primero, trasladá después» (1080×1920).
//   npx remotion still src/index.ts Portada-Calor producciones/<id>/portada.png --frame=20 --public-dir=producciones/<id>/recursos
// Fondo: toma `portada` de herramientas/3d/tomas_calor.py → recursos/portada-3d.jpg. Lleva el logo sin arroba: sirve aunque cambie el usuario.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Insignia } from "../../componentes/Insignia";
import { COLOR } from "../../marca/tema";
import { PortadaShort } from "../kit";

export const PortadaCalor: React.FC = () => (
  <AbsoluteFill>
    <PortadaShort
      fondo={
        <AbsoluteFill>
          <Img src={staticFile("portada-3d.jpg")} style={{ width: 1080, height: 1920, filter: "saturate(1.12) contrast(1.05) brightness(1.04)" }} />
        </AbsoluteFill>
      }
      titulo={"GOLPE DE\n*CALOR*"}
      bajada="enfriá primero"
      acento={COLOR.coral}
      tamano={196}
      top={250}
      marca={false}
      velo={0.35}
    />
    <div style={{ position: "absolute", left: 44, top: 96 }}>
      <Insignia tamano={38} />
    </div>
  </AbsoluteFill>
);
