// Clips 3D hechos con Blender (scripts/blender/*.py) dentro de una escena de Remotion.
// El archivo va en `producciones/<id>/recursos/3d/`. Se controla cuadro a cuadro (como `ClipReal`): `cuadro` fija qué cuadro
// del clip se ve (con `cuadroPorTramos` se engancha a las palabras de la voz) o `bucle` lo repite sin costura.
//   transparente = WebM con alfa (candado, casa, cráneos). mezcla "screen" = clip sobre negro que se suma a la escena (ADN, vía aérea).
//   tinte "r,g,b" pinta un clip gris (la hélice de ADN en plata) del color que haga falta.
import React, { useId } from "react";
import { AbsoluteFill, Freeze, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";
import { ClipReal } from "./clip";

export type PropsClip3D = {
  src: string; // dentro de recursos/ (p. ej. "3d/vaso.mp4")
  frames: number; // cuadros del clip
  cuadro?: number;
  bucle?: boolean;
  velocidad?: number;
  desfase?: number;
  x?: number; // centro en pantalla
  y?: number;
  ancho?: number; // px en pantalla (el alto sale de `proporcion`)
  proporcion?: number; // alto / ancho del clip (1920/1080 por defecto)
  zoom?: number; // acercamiento alrededor de `foco`
  foco?: [number, number]; // 0..1 dentro del clip
  rot?: number;
  espejo?: boolean;
  transparente?: boolean;
  mezcla?: React.CSSProperties["mixBlendMode"];
  tinte?: string;
  filtro?: string;
  sinNegro?: boolean; // el negro del clip pasa a transparente (sirve aunque esté dentro de una cámara, donde "screen" no se mezcla)
  mascara?: string; // maskImage CSS (p. ej. degradé para fundir bordes)
  radio?: number;
  o?: number;
};

export const Clip3D: React.FC<PropsClip3D> = ({ src, frames, cuadro, bucle = false, velocidad = 1, desfase = 0, x = 540, y = 960, ancho = 1080, proporcion = 1920 / 1080, zoom = 1, foco = [0.5, 0.5], rot = 0, espejo = false, transparente = false, mezcla, tinte, filtro, sinNegro = false, mascara, radio = 0, o = 1 }) => {
  const f = useCurrentFrame();
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  if (o <= 0.003) return null;
  const libre = f * velocidad + desfase;
  const c = cuadro !== undefined ? Math.max(0, Math.min(frames - 1, Math.round(cuadro))) : bucle ? ((Math.floor(libre) % frames) + frames) % frames : Math.max(0, Math.min(frames - 1, Math.floor(libre)));
  const alto = ancho * proporcion;
  return (
    <AbsoluteFill style={{ mixBlendMode: mezcla, opacity: o, pointerEvents: "none" }}>
      {sinNegro && (
        <svg width={0} height={0} style={{ position: "absolute" }}>
          <filter id={id} x="0" y="0" width="1" height="1" colorInterpolationFilters="sRGB">
            <feColorMatrix values="1.25 0 0 0 0  0 1.25 0 0 0  0 0 1.25 0 0  0.95 0.95 0.95 0 -0.12" />
          </filter>
        </svg>
      )}
      <div style={{ filter: sinNegro ? `url(#${id})` : undefined, position: "absolute", left: x - ancho / 2, top: y - alto / 2, width: ancho, height: alto, overflow: "hidden", borderRadius: radio, rotate: `${rot}deg`, maskImage: mascara, WebkitMaskImage: mascara, isolation: tinte ? "isolate" : undefined }}>
        <div style={{ position: "absolute", inset: 0, transformOrigin: `${foco[0] * 100}% ${foco[1] * 100}%`, transform: `scale(${espejo ? -zoom : zoom}, ${zoom})`, filter: filtro }}>
          <Freeze frame={c}>
            <OffthreadVideo src={staticFile(src)} muted transparent={transparente} style={{ width: "100%", height: "100%", objectFit: "fill" }} />
          </Freeze>
        </div>
        {tinte && <div style={{ position: "absolute", inset: 3, background: `rgb(${tinte})`, mixBlendMode: "multiply" }} />}
      </div>
    </AbsoluteFill>
  );
};

// Hélice de ADN 3D del color que se pida (clip `adn`, 540×1440, bucle de 75 cuadros), sumada a la escena. `largo` = alto en px;
// `rot` la acuesta; `revela` 0..1 la hace aparecer de abajo hacia arriba.
export const HeliceTresD: React.FC<{ x: number; y: number; largo?: number; rot?: number; color?: string; o?: number; velocidad?: number; desfase?: number; revela?: number; src?: string }> = ({ x, y, largo = 900, rot = 0, color = "255,197,61", o = 1, velocidad = 1, desfase = 0, revela = 1, src = "3d/adn.mp4" }) => {
  const r = Math.max(0, Math.min(1, revela));
  const borde = `linear-gradient(to top, #000 0%, #000 ${r * 92}%, transparent ${r * 100}%)`;
  return <Clip3D src={src} frames={75} bucle velocidad={velocidad} desfase={desfase} x={x} y={y} ancho={(largo * 540) / 1440} proporcion={1440 / 540} rot={rot} sinNegro tinte={color} filtro="brightness(1.02) contrast(1.12)" mascara={r < 1 ? borde : "linear-gradient(to top, transparent 0%, #000 9%, #000 91%, transparent 100%)"} o={o} />;
};

// ---------- tomas 3D por índice de cuadro RENDERIZADO (herramientas/3d) ----------
// `n` = cuadros renderizados (índices 0..n−1), `k` = cuadros del clip por cada uno (lo que se le pasó a montar.sh). `c` puede ser
// fraccionario: con `recorrerToma(f, [[cuadroDeEscena, índice], …])` se engancha a las palabras de la voz.
export type FichaToma = { src: string; n: number; k: number };
export const Toma3D: React.FC<{ toma: FichaToma; c: number; zoom?: number; foco?: [number, number]; desplazar?: [number, number]; filtro?: string; opacidad?: number }> = ({ toma, c, ...resto }) => {
  const frames = (toma.n - 1) * toma.k + 1;
  return <ClipReal src={toma.src} ancho={1080} alto={1920} frames={frames} cuadro={Math.round(Math.min(frames - 1, Math.max(0, c * toma.k)))} {...resto} />;
};
// La velocidad cambia de a poco entre un tramo y el siguiente (sin tirones) y nunca va para atrás si los índices crecen.
export const recorrerToma = (f: number, puntos: [number, number][]): number => {
  const p: [number, number][] = [];
  for (const q of puntos) if (!p.length || q[0] > p[p.length - 1][0]) p.push(q); // si dos palabras caen juntas, manda la primera
  const u = p.length - 1;
  if (f <= p[0][0] || u === 0) return p[0][1];
  if (f >= p[u][0]) return p[u][1];
  const v = p.slice(1).map((q, i) => (q[1] - p[i][1]) / (q[0] - p[i][0]));
  const pend = (i: number) => (i === 0 ? v[0] : i === u ? v[u - 1] : v[i - 1] * v[i] <= 0 ? 0 : (2 * v[i - 1] * v[i]) / (v[i - 1] + v[i]));
  const n = p.findIndex((q, i) => i < u && f < p[i + 1][0] && f >= q[0]);
  const h = p[n + 1][0] - p[n][0];
  const t = (f - p[n][0]) / h;
  return (2 * t ** 3 - 3 * t ** 2 + 1) * p[n][1] + (t ** 3 - 2 * t ** 2 + t) * h * pend(n) + (3 * t ** 2 - 2 * t ** 3) * p[n + 1][1] + (t ** 3 - t ** 2) * h * pend(n + 1);
};
// Dónde está en pantalla un punto 3D exportado en puntos.json (interpolado entre cuadros).
export const puntoToma = (lista: Record<string, number[]>[], nombre: string, c: number): [number, number] => {
  const i = Math.min(lista.length - 1, Math.max(0, Math.floor(c)));
  const j = Math.min(lista.length - 1, i + 1);
  const u = Math.min(1, Math.max(0, c - i));
  const [a, b] = [lista[i][nombre], lista[j][nombre]];
  return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u];
};
