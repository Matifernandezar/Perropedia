// Kit «prado luminoso» (estética LUMINOSA de día, pastel-dorada): cielo cálido con sol y nubes, rayos de sol, arcoíris
// translúcido, colinas en capas para parallax, pasto y flores que se mecen, motas doradas que flotan, puente de arcoíris
// iridiscente (con `puntoPuente` para hacer caminar a alguien por encima), sendero dorado al horizonte (`puntoSendero`),
// mariposa dorada, pétalos que saltan de un punto que se mueve y árbol con una rama para trepar (`ramaArbol`).
// Todo en px de pantalla (1080×1920) o de un «mundo» más ancho; todo por frame.
import React, { useId } from "react";
import { random, useCurrentFrame } from "remotion";
import { ruido } from "./animacion";

type P2 = [number, number];
const uid = () => useId().replace(/[^a-zA-Z0-9]/g, "");
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const clamp01 = (u: number) => Math.min(1, Math.max(0, u));

const Lienzo: React.FC<{ children: React.ReactNode; x0?: number; ancho?: number; alto?: number; estilo?: React.CSSProperties }> = ({ children, x0 = 0, ancho = 1080, alto = 1920, estilo }) => (
  <svg width={ancho} height={alto} viewBox={`${x0} 0 ${ancho} ${alto}`} style={{ position: "absolute", left: x0, top: 0, overflow: "visible", pointerEvents: "none", ...estilo }}>
    {children}
  </svg>
);

// ---------- cielo ----------
// Cielo de día cálido: celeste arriba → crema solar en el `horizonte`; sol con halo grande y nubes que derivan.
// `calidez` 0..1 lleva el cielo hacia el dorado (atardecer suave); `x0`/`ancho` para mundos más anchos que la pantalla.
export const CieloLuminoso: React.FC<{ sol?: P2; horizonte?: number; x0?: number; ancho?: number; nubes?: number; calidez?: number; brilloSol?: number; radioSol?: number }> = ({
  sol = [540, 620],
  horizonte = 1150,
  x0 = 0,
  ancho = 1080,
  nubes = 5,
  calidez = 0.4,
  brilloSol = 1,
  radioSol = 74,
}) => {
  const f = useCurrentFrame();
  const id = uid();
  const h = horizonte / 1920;
  const arriba = calidez > 0.5 ? "#A9CFE6" : "#8EC8EA";
  return (
    <Lienzo x0={x0} ancho={ancho}>
      <defs>
        <linearGradient id={`${id}c`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={arriba} />
          <stop offset={h * 0.45} stopColor="#BFE2F2" />
          <stop offset={h * 0.8} stopColor={calidez > 0.5 ? "#FFE7BD" : "#F4F0D8"} />
          <stop offset={h} stopColor="#FFEBC2" />
          <stop offset="1" stopColor="#FFE3A8" />
        </linearGradient>
        <radialGradient id={`${id}h`}>
          <stop offset="0" stopColor="#FFFDF2" stopOpacity="1" />
          <stop offset="0.18" stopColor="#FFF4CF" stopOpacity="0.9" />
          <stop offset="0.5" stopColor="#FFDFA0" stopOpacity="0.35" />
          <stop offset="1" stopColor="#FFD28A" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect x={x0} y={0} width={ancho} height={1920} fill={`url(#${id}c)`} />
      {calidez > 0.01 && <rect x={x0} y={0} width={ancho} height={1920} fill="#FFC77A" opacity={0.16 * calidez} />}
      <circle cx={sol[0]} cy={sol[1]} r={560 * (0.96 + 0.04 * Math.sin(f / 23))} fill={`url(#${id}h)`} opacity={0.9 * brilloSol} />
      <circle cx={sol[0]} cy={sol[1]} r={radioSol} fill="#FFFDF4" opacity={0.95 * brilloSol} style={{ filter: "blur(3px)" }} />
      {Array.from({ length: nubes }, (_, i) => {
        const r = (k: number) => random(`nube${i}-${k}`);
        const w = 180 + r(1) * 220;
        const cx = x0 + ((r(2) * (ancho + 600) + f * (0.12 + r(3) * 0.18)) % (ancho + 600)) - 300;
        const cy = 220 + r(4) * (horizonte - 520);
        return (
          <g key={i} transform={`translate(${cx} ${cy})`} opacity={0.55 + r(5) * 0.3}>
            <ellipse cx={0} cy={0} rx={w * 0.5} ry={w * 0.16} fill="#FFFFFF" />
            <ellipse cx={-w * 0.18} cy={-w * 0.1} rx={w * 0.24} ry={w * 0.16} fill="#FFFFFF" />
            <ellipse cx={w * 0.12} cy={-w * 0.14} rx={w * 0.2} ry={w * 0.17} fill="#FFFFFF" />
            <ellipse cx={0} cy={w * 0.07} rx={w * 0.46} ry={w * 0.08} fill="#FFE2B8" opacity={0.6} />
          </g>
        );
      })}
    </Lienzo>
  );
};

// ---------- rayos de sol ----------
// Haces de luz que salen de `origen` hacia `angulo` (grados; 90 = hacia abajo) abiertos en `abertura`; titilan suave.
export const RayosSol: React.FC<{ origen: P2; cantidad?: number; largo?: number; fuerza?: number; color?: string; abertura?: number; angulo?: number; semilla?: string }> = ({
  origen,
  cantidad = 9,
  largo = 1500,
  fuerza = 0.35,
  color = "255,236,180",
  abertura = 120,
  angulo = 90,
  semilla = "rayos",
}) => {
  const f = useCurrentFrame();
  const id = uid();
  return (
    <Lienzo estilo={{ mixBlendMode: "screen" }}>
      <defs>
        <radialGradient id={`${id}r`} cx={origen[0]} cy={origen[1]} r={largo} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={`rgb(${color})`} stopOpacity="1" />
          <stop offset="0.55" stopColor={`rgb(${color})`} stopOpacity="0.45" />
          <stop offset="1" stopColor={`rgb(${color})`} stopOpacity="0" />
        </radialGradient>
      </defs>
      {Array.from({ length: cantidad }, (_, i) => {
        const r = (k: number) => random(`${semilla}${i}-${k}`);
        const a0 = angulo - abertura / 2 + (abertura * (i + 0.5)) / cantidad + (r(1) - 0.5) * (abertura / cantidad) * 0.6 + Math.sin(f / 70 + i) * 1.2;
        const ancho = 2.5 + r(2) * 5;
        const op = fuerza * (0.45 + 0.55 * r(3)) * (0.75 + 0.25 * Math.sin(f / (18 + r(4) * 14) + i * 2));
        const p = (a: number): P2 => [origen[0] + Math.cos((a * Math.PI) / 180) * largo, origen[1] + Math.sin((a * Math.PI) / 180) * largo];
        const A = p(a0 - ancho / 2);
        const B = p(a0 + ancho / 2);
        return <path key={i} d={`M ${origen[0]} ${origen[1]} L ${A[0]} ${A[1]} L ${B[0]} ${B[1]} Z`} fill={`url(#${id}r)`} opacity={op} />;
      })}
    </Lienzo>
  );
};

// ---------- arcoíris ----------
const COLORES_ARCOIRIS = ["#FF8A8A", "#FFB36B", "#FFE07A", "#9EE08A", "#7FD6F0", "#8FA8F5", "#C79BF2"];
// Arcoíris translúcido (arco sobre `cy`, centro `cx`, radio exterior `r`); `aparece` 0..1 lo dibuja de izquierda a derecha.
export const ArcoirisTenue: React.FC<{ cx: number; cy: number; r: number; grosor?: number; opacidad?: number; aparece?: number; desenfoque?: number }> = ({ cx, cy, r, grosor = 120, opacidad = 0.45, aparece = 1, desenfoque = 6 }) => {
  if (aparece <= 0.001) return null;
  const g = grosor / COLORES_ARCOIRIS.length;
  return (
    <Lienzo estilo={{ filter: `blur(${desenfoque}px)`, opacity: opacidad }}>
      {COLORES_ARCOIRIS.map((c, i) => {
        const ri = r - g * (i + 0.5);
        return <path key={c} d={`M ${cx - ri} ${cy} A ${ri} ${ri} 0 0 1 ${cx + ri} ${cy}`} stroke={c} strokeWidth={g + 1.5} fill="none" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - aparece} />;
      })}
    </Lienzo>
  );
};

// ---------- colinas ----------
// Borde superior de una colina en x (para apoyar gatos o personas sobre ella).
export const bordeColina = (x: number, y: number, amplitud = 60, semilla = 1, ondas = 1.4, ancho = 1080) =>
  y - amplitud * (0.55 + 0.3 * Math.sin((x / ancho) * Math.PI * 2 * ondas + semilla) + 0.15 * Math.sin((x / ancho) * Math.PI * 2 * ondas * 2.3 + semilla * 1.7));

// Colina (capa de paisaje): borde suave con `amplitud`, degradé `colorLuz` (cresta al sol) → `color`; matas de `pasto`
// en la cresta y `flores` sueltas. `x0`/`ancho` = tramo horizontal que cubre; `hasta` = y de abajo.
export const Colina: React.FC<{ y: number; color: string; colorLuz?: string; amplitud?: number; semilla?: number; ondas?: number; x0?: number; ancho?: number; hasta?: number; pasto?: number; flores?: number; colorFlores?: string[] }> = ({
  y,
  color,
  colorLuz = "#D9F2A6",
  amplitud = 60,
  semilla = 1,
  ondas = 1.4,
  x0 = -200,
  ancho = 1480,
  hasta = 1920,
  pasto = 0,
  flores = 0,
  colorFlores = ["#FFFFFF", "#FFE07A", "#FFB3C7", "#C9B6FF"],
}) => {
  const f = useCurrentFrame();
  const id = uid();
  const borde = (x: number) => bordeColina(x, y, amplitud, semilla, ondas);
  const pasos = 48;
  let d = `M ${x0} ${hasta}`;
  for (let i = 0; i <= pasos; i++) {
    const x = x0 + (ancho * i) / pasos;
    d += ` L ${x.toFixed(1)} ${borde(x).toFixed(1)}`;
  }
  d += ` L ${x0 + ancho} ${hasta} Z`;
  return (
    <Lienzo x0={x0} ancho={ancho}>
      <defs>
        <linearGradient id={`${id}g`} x1="0" y1={y - amplitud} x2="0" y2={Math.min(hasta, y + 420)} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={colorLuz} />
          <stop offset="1" stopColor={color} />
        </linearGradient>
      </defs>
      <path d={d} fill={`url(#${id}g)`} />
      {pasto > 0 && (
        <g stroke={color} strokeWidth={3} strokeLinecap="round" fill="none" opacity={0.75}>
          {Array.from({ length: pasto }, (_, i) => {
            const x = x0 + ((i + random(`p${semilla}${i}`)) / pasto) * ancho;
            const b = borde(x) + 4;
            const l = 14 + random(`l${semilla}${i}`) * 16;
            const m = Math.sin(f / 22 + x / 90) * 4;
            return <path key={i} d={`M ${x} ${b} q ${m * 0.5} ${-l * 0.6} ${m - 3} ${-l} M ${x + 5} ${b} q ${m * 0.5} ${-l * 0.5} ${m + 5} ${-l * 0.8}`} />;
          })}
        </g>
      )}
      {flores > 0 &&
        Array.from({ length: flores }, (_, i) => {
          const r = (k: number) => random(`fl${semilla}${i}-${k}`);
          const x = x0 + r(1) * ancho;
          const yy = borde(x) + 18 + r(2) * Math.min(260, hasta - borde(x) - 20);
          const t = 3 + r(3) * 4 * (0.6 + (yy - y) / 600);
          const c = colorFlores[Math.floor(r(4) * colorFlores.length)];
          const m = Math.sin(f / 20 + i) * 2;
          return (
            <g key={i} transform={`translate(${x + m} ${yy})`}>
              {[0, 72, 144, 216, 288].map((a) => (
                <ellipse key={a} cx={Math.cos((a * Math.PI) / 180) * t * 0.8} cy={Math.sin((a * Math.PI) / 180) * t * 0.8} rx={t * 0.62} ry={t * 0.5} fill={c} transform={`rotate(${a} ${Math.cos((a * Math.PI) / 180) * t * 0.8} ${Math.sin((a * Math.PI) / 180) * t * 0.8})`} />
              ))}
              <circle r={t * 0.4} fill="#F2B33D" />
            </g>
          );
        })}
    </Lienzo>
  );
};

// ---------- pasto de primer plano ----------
// Franja de hojas de pasto que se mecen (adelante de todo, para profundidad). `y` = base; `alto` = largo de las hojas.
export const PastoCerca: React.FC<{ y: number; alto?: number; cantidad?: number; color?: string; colorLuz?: string; x0?: number; ancho?: number; desenfoque?: number; viento?: number; semilla?: string }> = ({
  y,
  alto = 130,
  cantidad = 70,
  color = "#5E9E4A",
  colorLuz = "#B9E37E",
  x0 = -60,
  ancho = 1200,
  desenfoque = 0,
  viento = 1,
  semilla = "pasto",
}) => {
  const f = useCurrentFrame();
  return (
    <Lienzo x0={x0} ancho={ancho} estilo={desenfoque > 0 ? { filter: `blur(${desenfoque}px)` } : undefined}>
      <rect x={x0} y={y} width={ancho} height={1920 - y + 40} fill={color} />
      {Array.from({ length: cantidad }, (_, i) => {
        const r = (k: number) => random(`${semilla}${i}-${k}`);
        const x = x0 + r(1) * ancho;
        const l = alto * (0.45 + r(2) * 0.7);
        const w = 9 + r(3) * 9;
        const m = (Math.sin(f / (16 + r(4) * 8) + x / 70) * 10 + 6) * viento;
        const c = r(5) > 0.55 ? colorLuz : color;
        return <path key={i} d={`M ${x - w / 2} ${y + 8} Q ${x + m * 0.4} ${y - l * 0.55} ${x + m} ${y - l} Q ${x + m * 0.3 + 2} ${y - l * 0.5} ${x + w / 2} ${y + 8} Z`} fill={c} />;
      })}
    </Lienzo>
  );
};

// ---------- motas doradas ----------
// Motas de luz que flotan y titilan (bokeh dorado de día) en `zona` [x, y, ancho, alto].
export const MotasDoradas: React.FC<{ zona?: [number, number, number, number]; cantidad?: number; semilla?: string; tam?: number; color?: string; opacidad?: number; sube?: number }> = ({
  zona = [0, 200, 1080, 1300],
  cantidad = 30,
  semilla = "motas",
  tam = 1,
  color = "255,226,140",
  opacidad = 0.8,
  sube = 0.6,
}) => {
  const f = useCurrentFrame();
  const id = uid();
  const [zx, zy, zw, zh] = zona;
  return (
    <Lienzo>
      <defs>
        <radialGradient id={`${id}m`}>
          <stop offset="0" stopColor="#FFFFFF" stopOpacity="1" />
          <stop offset="0.35" stopColor={`rgb(${color})`} stopOpacity="0.85" />
          <stop offset="1" stopColor={`rgb(${color})`} stopOpacity="0" />
        </radialGradient>
      </defs>
      {Array.from({ length: cantidad }, (_, i) => {
        const r = (k: number) => random(`${semilla}${i}-${k}`);
        const x = zx + r(1) * zw + Math.sin(f / (40 + r(2) * 30) + i) * 24;
        const y = zy + ((((r(3) * zh - f * sube * (0.4 + r(4))) % zh) + zh) % zh);
        const t = (6 + r(5) * 16) * tam;
        const op = opacidad * (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(f / (10 + r(6) * 14) + i * 1.7)));
        return <circle key={i} cx={x} cy={y} r={t} fill={`url(#${id}m)`} opacity={op} />;
      })}
    </Lienzo>
  );
};

// ---------- cintas (puente y sendero) ----------
export type GeoCinta = { desde: P2; hasta: P2; control?: P2; altura?: number; ancho0: number; ancho1: number };
const controlCinta = (g: GeoCinta): P2 => g.control ?? [(g.desde[0] + g.hasta[0]) / 2, (g.desde[1] + g.hasta[1]) / 2 - (g.altura ?? 0)];
// Punto del eje de la cinta en u 0..1, con su ancho y su ángulo (grados).
export const puntoCinta = (g: GeoCinta, u: number): { p: P2; ancho: number; ang: number } => {
  const c = controlCinta(g);
  const v = 1 - u;
  const p: P2 = [v * v * g.desde[0] + 2 * v * u * c[0] + u * u * g.hasta[0], v * v * g.desde[1] + 2 * v * u * c[1] + u * u * g.hasta[1]];
  const d: P2 = [2 * v * (c[0] - g.desde[0]) + 2 * u * (g.hasta[0] - c[0]), 2 * v * (c[1] - g.desde[1]) + 2 * u * (g.hasta[1] - c[1])];
  return { p, ancho: lerp(g.ancho0, g.ancho1, u), ang: (Math.atan2(d[1], d[0]) * 180) / Math.PI };
};
// Franja de la cinta entre u0..u1 y entre los desplazamientos laterales o0..o1 (−0.5 … 0.5 del ancho).
const franja = (g: GeoCinta, u0: number, u1: number, o0: number, o1: number, pasos = 40) => {
  const ida: string[] = [];
  const vuelta: string[] = [];
  for (let i = 0; i <= pasos; i++) {
    const u = lerp(u0, u1, i / pasos);
    const { p, ancho, ang } = puntoCinta(g, u);
    const n: P2 = [-Math.sin((ang * Math.PI) / 180), Math.cos((ang * Math.PI) / 180)];
    ida.push(`${(p[0] + n[0] * ancho * o0).toFixed(1)} ${(p[1] + n[1] * ancho * o0).toFixed(1)}`);
    vuelta.unshift(`${(p[0] + n[0] * ancho * o1).toFixed(1)} ${(p[1] + n[1] * ancho * o1).toFixed(1)}`);
  }
  return `M ${ida.join(" L ")} L ${vuelta.join(" L ")} Z`;
};

// Puente de arcoíris iridiscente: cinta curva de `desde` (cerca, ancha) a `hasta` (lejos, angosta) con las bandas de
// colores a lo largo, borde de luz, pilares de luz y un brillo que la recorre. `aparece` 0..1 lo tiende desde `desde`.
// Para caminar por encima: `puntoPuente(geo, u)` (eje del tablero, ancho y ángulo).
export const puntoPuente = puntoCinta;
export const PuenteArcoiris: React.FC<GeoCinta & { aparece?: number; brillo?: number; opacidad?: number; pilares?: number }> = ({ aparece = 1, brillo = 1, opacidad = 0.9, pilares = 5, ...g }) => {
  const f = useCurrentFrame();
  if (aparece <= 0.002) return null;
  const n = COLORES_ARCOIRIS.length;
  const sh = (f / 80) % 1.4 - 0.2;
  return (
    <Lienzo estilo={{ opacity: opacidad, filter: `drop-shadow(0 0 ${10 + 12 * brillo}px rgba(255,240,200,${0.55 * brillo}))` }}>
      {/* pilares de luz que bajan hasta el prado */}
      {Array.from({ length: pilares }, (_, i) => {
        const u = (i + 0.5) / pilares;
        if (u > aparece) return null;
        const { p, ancho } = puntoCinta(g, u);
        return <rect key={i} x={p[0] - ancho * 0.08} y={p[1]} width={ancho * 0.16} height={Math.max(0, 1500 - p[1]) * 0.5} fill="url(#pilarPuente)" opacity={0.35} />;
      })}
      <defs>
        <linearGradient id="pilarPuente" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity="0.9" />
          <stop offset="1" stopColor="#FFFFFF" stopOpacity="0" />
        </linearGradient>
      </defs>
      {/* canto inferior (espesor del tablero) */}
      <path d={franja(g, 0, aparece, 0.5, 0.68)} fill="#FFFFFF" opacity={0.35} />
      {COLORES_ARCOIRIS.map((c, i) => (
        <path key={c} d={franja(g, 0, aparece, -0.5 + i / n, -0.5 + (i + 1) / n + 0.004)} fill={c} opacity={0.82} />
      ))}
      {/* brillo iridiscente que recorre el puente */}
      {sh > 0 && sh < aparece && <path d={franja(g, Math.max(0, sh - 0.06), Math.min(aparece, sh + 0.06), -0.5, 0.5, 8)} fill="#FFFFFF" opacity={0.45 * brillo} />}
      {/* barandas de luz */}
      <path d={franja(g, 0, aparece, -0.56, -0.5)} fill="#FFFDF0" opacity={0.95} />
      <path d={franja(g, 0, aparece, 0.48, 0.52)} fill="#FFFDF0" opacity={0.7} />
      {Array.from({ length: 14 }, (_, i) => {
        const u = (i + 0.5) / 14;
        if (u > aparece) return null;
        const { p, ancho, ang } = puntoCinta(g, u);
        const nx = -Math.sin((ang * Math.PI) / 180);
        const ny = Math.cos((ang * Math.PI) / 180);
        return <circle key={i} cx={p[0] - nx * ancho * 0.53} cy={p[1] - ny * ancho * 0.53} r={Math.max(2, ancho * 0.05)} fill="#FFFFFF" opacity={0.6 + 0.4 * Math.sin(f / 7 + i)} />;
      })}
    </Lienzo>
  );
};

// Sendero dorado que sube del primer plano al horizonte (la misma geometría de cinta, apoyada en el pasto).
// `brillo` = resplandor; `avance` 0..1 = hasta dónde está encendido (una luz que lo recorre de cerca a lejos).
export const puntoSendero = puntoCinta;
export const SenderoDorado: React.FC<GeoCinta & { brillo?: number; avance?: number }> = ({ brillo = 0.6, avance = 1, ...g }) => {
  const f = useCurrentFrame();
  return (
    <Lienzo>
      <path d={franja(g, 0, 1, -0.5, 0.5)} fill="#F3DFA2" opacity={0.95} />
      <path d={franja(g, 0, 1, -0.32, 0.32)} fill="#FFF0C2" opacity={0.85} />
      {avance > 0.01 && <path d={franja(g, 0, clamp01(avance), -0.5, 0.5)} fill="#FFE27A" opacity={0.55 * brillo} style={{ filter: `blur(6px)` }} />}
      {Array.from({ length: 16 }, (_, i) => {
        const u = (i + 0.5) / 16;
        if (u > avance) return null;
        const { p, ancho } = puntoCinta(g, u);
        const off = (random(`sd${i}`) - 0.5) * ancho * 0.7;
        return <circle key={i} cx={p[0] + off} cy={p[1]} r={Math.max(1.5, ancho * 0.035)} fill="#FFFFFF" opacity={brillo * (0.4 + 0.6 * Math.sin(f / 6 + i * 1.3) ** 2)} />;
      })}
    </Lienzo>
  );
};

// ---------- mariposa ----------
// Mariposa dorada de perfil-arriba; `fase` = aleteo (radianes; avanzar ≈ 0,9 por cuadro), `rot` = rumbo (grados).
export const MariposaDorada: React.FC<{ x: number; y: number; tam?: number; rot?: number; fase?: number; color?: string; brillo?: number }> = ({ x, y, tam = 1, rot = 0, fase = 0, color = "#FFC93C", brillo = 1 }) => {
  const a = 0.2 + 0.8 * Math.abs(Math.cos(fase));
  return (
    <Lienzo estilo={{ filter: `drop-shadow(0 0 ${8 * brillo}px rgba(255,214,90,${0.9 * brillo}))` }}>
      <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${tam})`}>
        {[-1, 1].map((s) => (
          <g key={s} transform={`scale(${a * s} 1)`}>
            <path d="M 0 -4 C 10 -34 40 -40 44 -20 C 46 -6 26 2 0 2 Z" fill={color} stroke="#B9781C" strokeWidth={1.6} />
            <path d="M 0 2 C 20 4 34 16 28 30 C 22 40 6 28 0 10 Z" fill="#FFE08A" stroke="#B9781C" strokeWidth={1.6} />
            <circle cx={30} cy={-20} r={4} fill="#FFF6D6" />
            <path d="M 4 -4 Q 22 -18 36 -22 M 4 6 Q 16 14 22 26" stroke="#C98A2A" strokeWidth={1.2} fill="none" opacity={0.7} />
          </g>
        ))}
        <ellipse cx={0} cy={4} rx={3.2} ry={16} fill="#6B4A22" />
        <path d="M 0 -10 Q -6 -24 -10 -28 M 0 -10 Q 6 -24 10 -28" stroke="#6B4A22" strokeWidth={1.4} fill="none" />
      </g>
    </Lienzo>
  );
};

// ---------- pétalos ----------
// Pétalos y hojitas que saltan de un punto que se mueve (`pos(f)` = dónde se pisa en el cuadro f), desde `desde`
// hasta `hasta`, uno cada `cada` cuadros; `dir` −1/1 = hacia dónde los tira (contrario a la carrera).
export const PetalosVuelo: React.FC<{ pos: (f: number) => P2; desde: number; hasta: number; cada?: number; colores?: string[]; dir?: number; semilla?: string; tam?: number; vida?: number }> = ({
  pos,
  desde,
  hasta,
  cada = 2,
  colores = ["#FFFFFF", "#FFD1DC", "#FFE07A", "#C9B6FF", "#9EDB7A"],
  dir = -1,
  semilla = "petalos",
  tam = 1,
  vida = 42,
}) => {
  const f = useCurrentFrame();
  const items: React.ReactNode[] = [];
  for (let e = desde; e < Math.min(hasta, f + 1); e += cada) {
    const t = f - e;
    if (t < 0 || t > vida) continue;
    for (let k = 0; k < 2; k++) {
      const r = (q: number) => random(`${semilla}${e}-${k}-${q}`);
      const [x0, y0] = pos(e);
      const vx = dir * (2 + r(1) * 7);
      const vy = -(6 + r(2) * 9);
      const x = x0 + vx * t + Math.sin(t / 5 + r(3) * 6) * 6;
      const y = y0 + vy * t + 0.32 * t * t * (0.6 + r(4) * 0.5);
      const g = r(5) * 360 + t * (8 + r(6) * 10);
      const s = (6 + r(7) * 7) * tam;
      items.push(<ellipse key={`${e}-${k}`} cx={x} cy={y} rx={s} ry={s * 0.55} fill={colores[Math.floor(r(8) * colores.length)]} opacity={Math.min(1, (vida - t) / 12)} transform={`rotate(${g} ${x} ${y})`} />);
    }
  }
  return <Lienzo>{items}</Lienzo>;
};

// ---------- árbol con rama ----------
// Dónde está la rama larga del árbol (línea de apoyo, de la base al extremo) para subir un gato.
export const ramaArbol = (x: number, piso: number, escala = 1): { desde: P2; hasta: P2 } => ({ desde: [x + 20 * escala, piso - 420 * escala], hasta: [x + 400 * escala, piso - 440 * escala] });
// Árbol del prado bañado en sol: tronco, rama larga hacia la derecha (`ramaArbol`) y copa en matas que se mecen.
export const ArbolPrado: React.FC<{ x: number; piso: number; escala?: number; meneo?: number; luz?: number }> = ({ x, piso, escala = 1, meneo = 1, luz = 1 }) => {
  const f = useCurrentFrame();
  const s = escala;
  const m = ruido(f, 4, 0.25) * 6 * meneo;
  const R = ramaArbol(x, piso, s);
  return (
    <Lienzo>
      <ellipse cx={x + 60 * s} cy={piso + 6} rx={260 * s} ry={26 * s} fill="#4E8A3E" opacity={0.35} />
      <path d={`M ${x - 46 * s} ${piso} C ${x - 30 * s} ${piso - 200 * s}, ${x - 40 * s} ${piso - 380 * s}, ${x - 20 * s} ${piso - 560 * s} L ${x + 26 * s} ${piso - 560 * s} C ${x + 30 * s} ${piso - 380 * s}, ${x + 40 * s} ${piso - 200 * s}, ${x + 56 * s} ${piso} Z`} fill="#8A5A3A" />
      <path d={`M ${x + 8 * s} ${piso} C ${x + 14 * s} ${piso - 200 * s}, ${x + 10 * s} ${piso - 380 * s}, ${x + 14 * s} ${piso - 560 * s} L ${x + 26 * s} ${piso - 560 * s} C ${x + 30 * s} ${piso - 380 * s}, ${x + 40 * s} ${piso - 200 * s}, ${x + 56 * s} ${piso} Z`} fill="#C08A5C" opacity={0.8 * luz} />
      {/* rama larga (horizontal, para trepar) */}
      <path d={`M ${R.desde[0] - 30 * s} ${R.desde[1] + 30 * s} Q ${(R.desde[0] + R.hasta[0]) / 2} ${R.desde[1] - 6 * s} ${R.hasta[0]} ${R.hasta[1] + m * 0.3} L ${R.hasta[0] + 4 * s} ${R.hasta[1] + 14 * s + m * 0.3} Q ${(R.desde[0] + R.hasta[0]) / 2} ${R.desde[1] + 26 * s} ${R.desde[0] - 30 * s} ${R.desde[1] + 70 * s} Z`} fill="#8A5A3A" />
      <path d={`M ${R.desde[0]} ${R.desde[1] + 2} Q ${(R.desde[0] + R.hasta[0]) / 2} ${R.desde[1] - 6 * s} ${R.hasta[0]} ${R.hasta[1] + m * 0.3}`} stroke="#E0B07A" strokeWidth={6 * s} fill="none" strokeLinecap="round" opacity={0.9 * luz} />
      {/* copa */}
      {[
        [-150, -640, 170, "#6FB24E"],
        [60, -700, 190, "#7CC257"],
        [-40, -820, 170, "#88CC5E"],
        [200, -600, 140, "#6FB24E"],
        [-230, -520, 110, "#5E9E4A"],
        [100, -860, 130, "#9BD86C"],
      ].map(([dx, dy, r, c], i) => (
        <g key={i} transform={`translate(${m * (0.6 + i * 0.1)} 0)`}>
          <circle cx={x + (dx as number) * s} cy={piso + (dy as number) * s} r={(r as number) * s} fill={c as string} />
          <circle cx={x + ((dx as number) + 30) * s} cy={piso + ((dy as number) - 40) * s} r={(r as number) * 0.6 * s} fill="#C6EE8C" opacity={0.55 * luz} />
        </g>
      ))}
    </Lienzo>
  );
};
