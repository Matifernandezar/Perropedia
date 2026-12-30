// Piezas para leer el lenguaje corporal de un perro sobre un clip 3D (px de pantalla, 1080×1920):
// - `ArcoCola`: arco en el aire por donde barre la cola. `de`/`a` en grados de una elipse vista en perspectiva (0 = a la derecha,
//   90 = hacia quien mira, 180 = a la izquierda). `punta` "fin" = flecha hacia un lado; "ambas" = barrido de lado a lado.
// - `SoloAca`: oscurece todo menos un óvalo («mirar solo la cola»); `fuerza` 0..1.
// - `ChipTachado`: píldora con una pregunta o mito que se tacha en `tacha`.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { CURVA, tramoK } from "./animacion";
import { Aparecer, Tachado } from "./efectos";
import { Pildora } from "./senales";

type P2 = [number, number];

export const ArcoCola: React.FC<{ centro: P2; rx?: number; ry?: number; de: number; a: number; desde: number; hasta?: number; dura?: number; color: string; grosor?: number; punta?: "fin" | "ambas" }> = ({ centro, rx = 410, ry = 170, de, a, desde, hasta, dura = 14, color, grosor = 20, punta = "fin" }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const sale = hasta === undefined ? 1 : 1 - tramoK(f, hasta, hasta + 8);
  if (sale <= 0.01) return null;
  const u = tramoK(f, desde, desde + dura, CURVA.entra);
  const [x0, x1] = punta === "ambas" ? [(de + a) / 2 + ((de - a) / 2) * u, (de + a) / 2 + ((a - de) / 2) * u] : [de, de + (a - de) * u];
  const p = (g: number): P2 => [centro[0] + rx * Math.cos((g * Math.PI) / 180), centro[1] + ry * Math.sin((g * Math.PI) / 180)];
  const n = 40;
  const d = Array.from({ length: n + 1 }, (_, i) => p(x0 + ((x1 - x0) * i) / n)).map(([x, y], i) => `${i ? "L" : "M"} ${x.toFixed(1)} ${y.toFixed(1)}`).join(" ");
  const flecha = (g: number, signo: number) => {
    const [x, y] = p(g);
    const [bx, by] = p(g - signo * 5);
    const t = Math.atan2(y - by, x - bx);
    const l = grosor * 2.7;
    const q = (r: number, k: number): P2 => [x + r * Math.cos(t + k), y + r * Math.sin(t + k)];
    return <path d={`M ${q(l, 0).join(" ")} L ${q(l * 0.95, 2.2).join(" ")} L ${q(l * 0.42, Math.PI).join(" ")} L ${q(l * 0.95, -2.2).join(" ")} Z`} />;
  };
  const s = Math.sign(a - de) || 1;
  const capa = (c: string, g: number, o: number) => (
    <g stroke={c} fill={c} strokeWidth={g - grosor} strokeLinejoin="round" opacity={o}>
      <path d={d} fill="none" strokeWidth={g} strokeLinecap="round" />
      {flecha(x1, s)}
      {punta === "ambas" && flecha(x0, -s)}
    </g>
  );
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: sale }}>
      {capa("#0F1822", grosor + 14, 0.55)}
      {capa(color, grosor, 1)}
      <path d={d} fill="none" stroke="#FFFFFF" strokeWidth={grosor * 0.22} strokeLinecap="round" opacity={0.75} transform={`translate(0 ${-grosor * 0.2})`} />
    </svg>
  );
};

export const SoloAca: React.FC<{ centro: P2; rx: number; ry: number; fuerza: number; color?: string }> = ({ centro, rx, ry, fuerza, color = "#F0532D" }) =>
  fuerza > 0.01 ? (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: Math.min(1, fuerza) }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse ${rx}px ${ry}px at ${centro[0]}px ${centro[1]}px, rgba(9,15,22,0) 96%, rgba(9,15,22,0.80) 104%)` }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <ellipse cx={centro[0]} cy={centro[1]} rx={rx} ry={ry} fill="none" stroke={color} strokeWidth={9} />
      </svg>
    </AbsoluteFill>
  ) : null;

export const ChipTachado: React.FC<{ texto: string; x?: number; y: number; desde: number; tacha: number; hasta?: number; color: string; tamano?: number; ancho?: number }> = ({ texto, x = 540, y, desde, tacha, hasta, color, tamano = 88, ancho = texto.length * tamano * 0.66 + tamano * 1.1 }) => {
  const f = useCurrentFrame();
  const t = tramoK(f, tacha, tacha + 8);
  return (
    <Aparecer desde={desde} hasta={hasta} x={x} y={y} tipo="pop">
      <div style={{ position: "relative" }}>
        <Pildora texto={<span style={{ opacity: 1 - 0.35 * t }}>{texto}</span>} color={t > 0.5 ? "#F0532D" : color} tamano={tamano} />
        <div style={{ position: "absolute", left: "50%", top: "50%", width: ancho, height: tamano * 1.1, translate: "-50% -50%" }}>
          <Tachado desde={tacha} ancho={ancho} alto={tamano * 1.1} color="#F0532D" grosor={tamano * 0.16} cruz={false} />
        </div>
      </div>
    </Aparecer>
  );
};
