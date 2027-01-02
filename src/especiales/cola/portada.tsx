// Portada del episodio «Mueve la cola, pero no quiere que lo toques» (1080×1920).
//   npx remotion still src/index.ts Portada-Cola producciones/<id>/portada.png --frame=20 --public-dir=producciones/<id>/recursos
// Fondo: toma `portada` de herramientas/3d/tomas_cola.py → recursos/portada-3d.jpg. Lleva el logo sin arroba: sirve aunque cambie el usuario.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Insignia } from "../../componentes/Insignia";
import { COLOR } from "../../marca/tema";
import { PortadaShort } from "../kit";

// Rayitas de vibración a los costados de la cola.
const Vibra: React.FC<{ x: number; y: number; alto: number; rot: number; lado: 1 | -1 }> = ({ x, y, alto, rot, lado }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    {[0, 1].map((i) => {
      const d = `M ${lado * i * 34} ${-alto / 2 + i * 34} Q ${lado * (i * 34 + 26)} 0 ${lado * i * 34} ${alto / 2 - i * 34}`;
      return (
        <React.Fragment key={i}>
          <path d={d} fill="none" stroke="#0F1822" strokeWidth={26} strokeLinecap="round" opacity={0.6} />
          <path d={d} fill="none" stroke={COLOR.coral} strokeWidth={14} strokeLinecap="round" />
        </React.Fragment>
      );
    })}
  </g>
);

export const PortadaCola: React.FC = () => (
  <AbsoluteFill>
  <PortadaShort
    fondo={
      <AbsoluteFill>
        <Img src={staticFile("portada-3d.jpg")} style={{ width: 1080, height: 1920, filter: "saturate(1.12) contrast(1.05) brightness(1.04)" }} />
      </AbsoluteFill>
    }
    titulo={"NO LO\n*TOQUES*"}
    bajada="aunque mueva la cola"
    acento={COLOR.coral}
    tamano={238}
    top={250}
    marca={false}
    velo={0.35}
  >
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
      <Vibra x={84} y={1060} alto={190} rot={-8} lado={-1} />
      <Vibra x={244} y={1035} alto={190} rot={-8} lado={1} />
    </svg>
  </PortadaShort>
    <div style={{ position: "absolute", left: 44, top: 96 }}>
      <Insignia tamano={38} />
    </div>
  </AbsoluteFill>
);
