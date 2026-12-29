// Montaje de tomas 3D (Blender): una lista de planos con su corte, su tramo del clip y su movimiento de cámara encima.
// Los clips salen de `herramientas/3d/montar.sh … 2`: el cuadro i de la toma (el que usa `cuadro(i)` en Python) es el 2·i del MP4.
//   planos = [{ toma: "llega", n: 78, en: 0, de: 0, a: 70 }, { toma: "malo", n: 74, en: 58, de: 10, a: 60, entra: "latigazo" }]
//   en = cuadro de la escena donde empieza; de → a = cuadros de la toma que se recorren hasta el plano siguiente (o `tramos`
//   para enganchar momentos puntuales a la voz: [[cuadroEscena, cuadroToma], …]). zoom: [desde, hasta] hacia `foco` (0..1).
//   entra: "corte" (golpecito de zoom), "fundido" (10 cuadros) o "latigazo" (barrido con desenfoque).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Clip3D } from "./tresd";
import { cuadroPorTramos } from "./clip";

export type Plano3D = {
  toma: string;
  n: number; // cuadros de la toma en Python
  en: number;
  de?: number;
  a?: number;
  tramos?: [number, number][];
  zoom?: [number, number];
  foco?: [number, number];
  entra?: "corte" | "fundido" | "latigazo";
  carpeta?: string; // dentro de recursos/ (por defecto "3d")
  filtro?: string;
  espejo?: boolean;
};

const LARGO = { corte: 0, fundido: 10, latigazo: 7 };

export const Montaje3D: React.FC<{ planos: Plano3D[]; hasta: number; brillo?: number; vineta?: number }> = ({ planos, hasta, brillo = 1, vineta = 0.35 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#05060C", filter: brillo !== 1 ? `brightness(${brillo})` : undefined }}>
      {planos.map((p, i) => {
        const sig = planos[i + 1];
        const fin = sig ? sig.en + LARGO[sig.entra ?? "corte"] : hasta + 60;
        if (f < p.en || f >= fin) return null;
        const en = p.entra ?? "corte";
        const u = (sig ? sig.en : hasta) - p.en;
        const c = p.tramos ? cuadroTramos(f, p.tramos) : interpolate(f, [p.en, p.en + Math.max(1, u)], [p.de ?? 0, p.a ?? p.n - 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        const z = interpolate(f, [p.en, p.en + Math.max(1, u)], p.zoom ?? [1, 1.04], { extrapolateRight: "clamp" });
        const golpe = i > 0 && en === "corte" ? 0.045 * Math.exp(-(f - p.en) / 3.2) : 0;
        const e = LARGO[en] ? Math.min(1, (f - p.en) / LARGO[en]) : 1;
        const sale = sig && sig.entra === "latigazo" ? Math.max(0, Math.min(1, (f - sig.en) / LARGO.latigazo)) : 0;
        const suave = 1 - (1 - e) * (1 - e);
        const dx = en === "latigazo" ? (1 - suave) * 1080 : 0;
        const blur = en === "latigazo" ? 16 * (1 - e) : 16 * sale;
        return (
          <AbsoluteFill key={i} style={{ opacity: en === "fundido" ? e : 1, translate: `${(dx - (1 - (1 - sale) * (1 - sale)) * 1080).toFixed(1)}px 0px`, filter: blur > 0.3 ? `blur(${blur.toFixed(1)}px)` : undefined }}>
            <Clip3D src={`${p.carpeta ?? "3d"}/3d-${p.toma}.mp4`} frames={2 * p.n - 1} cuadro={2 * c} zoom={z + golpe} foco={p.foco ?? [0.5, 0.5]} filtro={p.filtro} espejo={p.espejo} />
          </AbsoluteFill>
        );
      })}
      {vineta > 0 && <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 62% at 50% 48%, transparent 55%, rgba(3,4,10,${vineta}) 100%), linear-gradient(to bottom, rgba(3,4,10,${vineta}) 0%, transparent 22%)` }} />}
    </AbsoluteFill>
  );
};

const cuadroTramos = (f: number, t: [number, number][]) => cuadroPorTramos(f, t.map(([a, b]) => [a, 2 * b] as [number, number])) / 2;
