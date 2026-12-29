// Estética «luminosa» (ilustración científica brillante sobre fondo oscuro): piezas genéricas.
// - `FondoBokeh`: fondo oscuro con luces desenfocadas que derivan despacio (cálido, frío o mixto).
// - `ZoomEscalas`: viaje de cámara sin cortes entre escalas (cuerpo → tejido → célula → núcleo → ADN): cada nivel nace
//   chiquito en el foco del anterior y crece; `z` es el nivel actual en «potencias» (z = 2 → el tercer nivel a escala 1).
// - `FlujoParticulas`: esferas de luz que viajan por una poligonal (pigmento que sube por un pelo, señales, nutrientes).
// - `PulsoViaje`: un destello que va de A a B (señal de un gen, una orden, un clic).
// - `Neurona`: neurona brillante (soma, dendritas y axón) con `brillo`; sirve chiquita como chiste o grande como esquema.
// - `LlaveLuz`: llave de luz (la «llave» genética que abre algo).
// - `ParticulasCalor`: partículas que suben desde unos puntos y se apagan (calor ámbar, saliva, brillos).
// - `VaporLuz`: hebras de vapor luminoso en espiral (evaporación, frescura).
// - `BarridoLaser`: línea de escáner láser con grilla y estela sobre una caja (micro-CT, análisis).
// - `GotaLuzG`: gota de líquido luminoso (`<g>`): saliva, agua, suero.
// - `BrilloPunto`: destello en estrella de 4 puntas (revelar un detalle).
import React, { useId } from "react";
import { AbsoluteFill, random, useCurrentFrame } from "remotion";
import { CURVA, lerp, limitar, ruido } from "./animacion";

type P2 = [number, number];
const azar = (i: number, s: number) => {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453;
  return x - Math.floor(x);
};

// ---------- fondo con bokeh ----------
const PALETAS_BOKEH = {
  calido: { fondo: ["#1C1008", "#0B0604"], luces: ["255,170,80", "255,128,50", "255,206,120", "230,110,60"] },
  frio: { fondo: ["#0A1426", "#04070F"], luces: ["90,200,255", "120,150,255", "160,120,255", "90,230,220"] },
  mixto: { fondo: ["#140E18", "#05040A"], luces: ["255,160,70", "90,210,255", "255,196,110", "150,120,255"] },
} as const;

export const FondoBokeh: React.FC<{ tono?: keyof typeof PALETAS_BOKEH; cantidad?: number; semilla?: string; intensidad?: number; centro?: P2; deriva?: number }> = ({
  tono = "calido",
  cantidad = 22,
  semilla = "bokeh",
  intensidad = 1,
  centro = [540, 760],
  deriva = 1,
}) => {
  const f = useCurrentFrame();
  const P = PALETAS_BOKEH[tono];
  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at ${(centro[0] / 10.8).toFixed(1)}% ${(centro[1] / 19.2).toFixed(1)}%, ${P.fondo[0]} 0%, ${P.fondo[1]} 78%)` }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <filter id={`bk-${semilla}`} x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation={14} />
          </filter>
        </defs>
        <g filter={`url(#bk-${semilla})`}>
          {Array.from({ length: cantidad }, (_, i) => {
            const r = 30 + random(`${semilla}-r-${i}`) * 95;
            const x = random(`${semilla}-x-${i}`) * 1180 - 50 + ruido(f, i * 7 + 1, 0.12 * deriva) * 60;
            const y = random(`${semilla}-y-${i}`) * 2000 - 40 + ruido(f, i * 7 + 3, 0.1 * deriva) * 50 - ((f * 0.15 * deriva * (0.4 + random(`${semilla}-v-${i}`))) % 2000);
            const yy = ((y % 2000) + 2000) % 2000 - 40;
            const col = P.luces[i % P.luces.length];
            const o = (0.1 + 0.16 * random(`${semilla}-o-${i}`)) * intensidad * (0.75 + 0.25 * Math.sin(f / 40 + i));
            return (
              <g key={i}>
                <circle cx={x} cy={yy} r={r} fill={`rgba(${col},${o.toFixed(3)})`} />
                <circle cx={x} cy={yy} r={r * 0.92} fill="none" stroke={`rgba(${col},${(o * 0.9).toFixed(3)})`} strokeWidth={3} />
              </g>
            );
          })}
        </g>
      </svg>
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.55) 100%)" }} />
    </AbsoluteFill>
  );
};

// ---------- zoom continuo entre escalas ----------
// Cada nivel: `nodo` (dibujo 1080×1920 en coordenadas propias), `foco` (punto del nivel que queda en `destino` de pantalla;
// puede depender de z para panear dentro del nivel) y `en` (z en que el nivel está a escala 1). Entre dos niveles la escala
// crece `factor` veces: el siguiente nace dentro del foco del anterior. Desenfoca lo que se agranda demasiado.
export type NivelZoom = { nodo: React.ReactNode; foco: P2 | ((z: number) => P2); en: number; fondo?: boolean };
export const ZoomEscalas: React.FC<{ z: number; niveles: NivelZoom[]; destino?: P2; factor?: number; desenfoque?: number }> = ({ z, niveles, destino = [540, 900], factor = 5, desenfoque = 10 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {niveles.map((n, i) => {
        const sig = niveles[i + 1];
        const prev = niveles[i - 1];
        const dz = z - n.en;
        if (prev && z < n.en - 0.95) return null;
        if (sig && z > sig.en + 0.35) return null;
        const s = Math.pow(factor, dz);
        const entra = prev ? limitar((z - (n.en - 0.8)) / 0.55) : 1;
        const sale = sig ? 1 - limitar((z - (sig.en - 0.5)) / 0.48) : 1; // al llegar al nivel siguiente el anterior ya no se ve (sin fantasmas)
        const o = Math.min(entra, sale);
        if (o <= 0.001) return null;
        const foco = typeof n.foco === "function" ? n.foco(z) : n.foco;
        const T: P2 = [destino[0] - s * foco[0] + ruido(f, 3 + i, 0.4) * 3, destino[1] - s * foco[1] + ruido(f, 9 + i, 0.35) * 3];
        const blur = sig ? limitar((z - (sig.en - 0.6)) / 0.6) * desenfoque : 0;
        return (
          <div key={i} style={{ position: "absolute", inset: 0, opacity: o, filter: blur > 0.4 ? `blur(${blur.toFixed(1)}px)` : undefined }}>
            <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: `translate(${T[0]}px, ${T[1]}px) scale(${s})` }}>{n.nodo}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------- partículas de luz por un camino ----------
const largoCamino = (pts: P2[]) => {
  const L = [0];
  for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return L;
};
export const puntoEnCamino = (pts: P2[], u: number): P2 => {
  const L = largoCamino(pts);
  const t = limitar(u) * L[L.length - 1];
  for (let i = 1; i < pts.length; i++) {
    if (t <= L[i] || i === pts.length - 1) {
      const k = (t - L[i - 1]) / Math.max(0.001, L[i] - L[i - 1]);
      return [lerp(pts[i - 1][0], pts[i][0], limitar(k)), lerp(pts[i - 1][1], pts[i][1], limitar(k))];
    }
  }
  return pts[pts.length - 1];
};
// `desde` = cuadro en que sale la primera; `porCuadro` = cuántas salen por cuadro; `viaje` = cuadros que tarda cada una;
// `hasta` = deja de emitir; `ancho` = dispersión a los costados del camino; `color` "r,g,b".
export const FlujoParticulas: React.FC<{ camino: P2[]; desde: number; hasta?: number; porCuadro?: number; viaje?: number; color?: string; radio?: number; ancho?: number; semilla?: string; brillo?: number }> = ({
  camino,
  desde,
  hasta = 1e9,
  porCuadro = 0.5,
  viaje = 40,
  color = "255,170,70",
  radio = 9,
  ancho = 14,
  semilla = "flujo",
  brillo = 1,
}) => {
  const f = useCurrentFrame();
  const cada = 1 / Math.max(0.01, porCuadro);
  const n0 = Math.max(0, Math.floor((f - viaje - desde) / cada));
  const n1 = Math.floor((Math.min(f, hasta) - desde) / cada);
  const items: React.ReactNode[] = [];
  for (let k = n0; k <= n1; k++) {
    const nace = desde + k * cada;
    const u = (f - nace) / (viaje * (0.85 + 0.3 * random(`${semilla}-v-${k}`)));
    if (u < 0 || u > 1) continue;
    const p = puntoEnCamino(camino, u);
    const lado = (random(`${semilla}-l-${k}`) - 0.5) * 2 * ancho + Math.sin(u * 9 + k) * ancho * 0.3;
    const r = radio * (0.65 + 0.6 * random(`${semilla}-r-${k}`));
    const o = Math.min(1, u * 6, (1 - u) * 5) * brillo;
    items.push(
      <g key={k} opacity={o}>
        <circle cx={p[0] + lado} cy={p[1]} r={r * 2.2} fill={`rgba(${color},0.22)`} />
        <circle cx={p[0] + lado} cy={p[1]} r={r} fill={`rgb(${color})`} />
        <circle cx={p[0] + lado - r * 0.3} cy={p[1] - r * 0.3} r={r * 0.35} fill="rgba(255,255,255,0.7)" />
      </g>,
    );
  }
  return <g>{items}</g>;
};

// ---------- pulso que viaja de A a B ----------
export const PulsoViaje: React.FC<{ de: P2; a: P2; desde: number; duracion?: number; color?: string; radio?: number; curva?: number; estela?: boolean }> = ({ de, a, desde, duracion = 16, color = "255,214,120", radio = 12, curva = 0, estela = true }) => {
  const f = useCurrentFrame();
  const u = (f - desde) / duracion;
  if (u < 0 || u > 1.25) return null;
  const pos = (t: number): P2 => {
    const tt = limitar(t);
    const m: P2 = [(de[0] + a[0]) / 2 - (a[1] - de[1]) * curva, (de[1] + a[1]) / 2 + (a[0] - de[0]) * curva];
    return [(1 - tt) ** 2 * de[0] + 2 * (1 - tt) * tt * m[0] + tt * tt * a[0], (1 - tt) ** 2 * de[1] + 2 * (1 - tt) * tt * m[1] + tt * tt * a[1]];
  };
  const p = pos(u);
  const o = u > 1 ? 1 - (u - 1) / 0.25 : 1;
  return (
    <g opacity={o}>
      {estela &&
        Array.from({ length: 6 }, (_, i) => {
          const q = pos(u - (i + 1) * 0.05);
          return <circle key={i} cx={q[0]} cy={q[1]} r={radio * (1 - i * 0.14)} fill={`rgba(${color},${(0.35 - i * 0.05).toFixed(2)})`} />;
        })}
      <circle cx={p[0]} cy={p[1]} r={radio * 2.4} fill={`rgba(${color},0.25)`} />
      <circle cx={p[0]} cy={p[1]} r={radio} fill={`rgb(${color})`} />
      <circle cx={p[0]} cy={p[1]} r={radio * 0.45} fill="#FFFFFF" />
    </g>
  );
};

// ---------- neurona ----------
export const Neurona: React.FC<{ x: number; y: number; tam?: number; rot?: number; color?: string; brillo?: number; semilla?: number }> = ({ x, y, tam = 60, rot = 0, color = "255,214,120", brillo = 1, semilla = 1 }) => {
  const f = useCurrentFrame();
  const late = 0.75 + 0.25 * Math.sin(f / 7 + semilla);
  const ramas = [-150, -110, -70, -30, 15, 60];
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${tam / 60})`} opacity={limitar(brillo)}>
      <circle r={44} fill={`rgba(${color},${(0.16 * late).toFixed(3)})`} />
      {ramas.map((a, i) => {
        const r = (a * Math.PI) / 180;
        const L = 30 + (i % 2) * 10;
        const p1: P2 = [Math.cos(r) * L, Math.sin(r) * L];
        const p2: P2 = [Math.cos(r + 0.35) * (L + 14), Math.sin(r + 0.35) * (L + 14)];
        const p3: P2 = [Math.cos(r - 0.3) * (L + 12), Math.sin(r - 0.3) * (L + 12)];
        return (
          <g key={i} stroke={`rgb(${color})`} strokeLinecap="round" fill="none">
            <path d={`M 0 0 L ${p1[0]} ${p1[1]}`} strokeWidth={4.5} />
            <path d={`M ${p1[0]} ${p1[1]} L ${p2[0]} ${p2[1]} M ${p1[0]} ${p1[1]} L ${p3[0]} ${p3[1]}`} strokeWidth={2.6} />
          </g>
        );
      })}
      <path d="M 10 8 Q 34 30 60 34 Q 74 36 84 46" stroke={`rgb(${color})`} strokeWidth={4} fill="none" strokeLinecap="round" />
      <path d="M 84 46 l 8 -4 M 84 46 l 6 8 M 84 46 l 10 4" stroke={`rgb(${color})`} strokeWidth={2.4} strokeLinecap="round" />
      <circle r={13} fill={`rgb(${color})`} style={{ filter: `drop-shadow(0 0 ${(6 * late).toFixed(1)}px rgb(${color}))` }} />
      <circle r={5.5} cx={-2} cy={-2} fill="#FFFFFF" opacity={0.85} />
    </g>
  );
};

// ---------- piezas del viaje microscópico (lengua de lija) ----------
// Partículas que suben desde `puntos` (px de pantalla) y se apagan. Cada una vive `vida` frames; nacen en ciclo.
// `subida` = cuántos px suben; `color` "r,g,b"; `hasta` deja de crear partículas nuevas (las que están terminan su vida).
export const ParticulasCalor: React.FC<{ puntos: P2[]; desde?: number; hasta?: number; color?: string; cantidad?: number; subida?: number; tam?: number; vida?: number; semilla?: number; opacidad?: number }> = ({
  puntos,
  desde = 0,
  hasta = 1e9,
  color = "255,170,60",
  cantidad = 40,
  subida = 220,
  tam = 7,
  vida = 46,
  semilla = 3,
  opacidad = 1,
}) => {
  const f = useCurrentFrame();
  if (f < desde || puntos.length === 0) return null;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
      {Array.from({ length: cantidad }, (_, i) => {
        const fase = (i / cantidad) * vida + azar(i, semilla) * 8;
        const ciclo = Math.floor((f - desde - fase) / vida);
        const nace = desde + fase + ciclo * vida;
        if (f - desde < fase || nace > hasta) return null;
        const t = (f - nace) / vida;
        const p = puntos[(i * 7 + ciclo * 3) % puntos.length];
        const dx = Math.sin(t * 5 + i) * 14 + (azar(i + ciclo, semilla + 1) - 0.5) * 30;
        const y = p[1] - subida * CURVA.entra(t);
        const o = Math.sin(Math.PI * t) * opacidad;
        const r = tam * (0.6 + 0.6 * azar(i, semilla + 2)) * (1 - 0.4 * t);
        return (
          <g key={i} opacity={o}>
            <circle cx={p[0] + dx} cy={y} r={r * 2.6} fill={`rgba(${color},0.18)`} />
            <circle cx={p[0] + dx} cy={y} r={r} fill={`rgba(${color},0.95)`} />
          </g>
        );
      })}
    </svg>
  );
};

// Hebras de vapor luminoso que suben en espiral desde `puntos`. `fuerza` 0..1 (aparecen/desaparecen sin saltos).
export const VaporLuz: React.FC<{ puntos: P2[]; fuerza?: number; color?: string; alto?: number; grosor?: number; vida?: number; semilla?: number }> = ({
  puntos,
  fuerza = 1,
  color = "150,230,255",
  alto = 240,
  grosor = 6,
  vida = 60,
  semilla = 9,
}) => {
  const f = useCurrentFrame();
  if (fuerza <= 0.01) return null;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
      {puntos.map((p, i) => {
        const t = (((f + azar(i, semilla) * vida) % vida) + vida) % vida / vida;
        const base = p[1] - alto * 0.25 * t;
        const pts: string[] = [];
        for (let k = 0; k <= 16; k++) {
          const u = k / 16;
          const y = base - alto * u * (0.5 + 0.5 * t);
          const x = p[0] + Math.sin(u * 7 + f / 9 + i) * (8 + 26 * u) * (0.6 + 0.4 * t);
          pts.push(`${k === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`);
        }
        const o = Math.sin(Math.PI * t) * fuerza;
        return (
          <g key={i} opacity={o}>
            <path d={pts.join(" ")} stroke={`rgba(${color},0.25)`} strokeWidth={grosor * 3} fill="none" strokeLinecap="round" />
            <path d={pts.join(" ")} stroke={`rgba(${color},0.85)`} strokeWidth={grosor} fill="none" strokeLinecap="round" />
          </g>
        );
      })}
    </svg>
  );
};

// Línea de escáner que recorre la caja [x, y, ancho, alto] según `avance` 0..1 (de arriba hacia abajo; `horizontal`
// = de izquierda a derecha). Deja detrás una grilla tenue y lleva un halo. `color` "r,g,b".
export const BarridoLaser: React.FC<{ caja: [number, number, number, number]; avance: number; color?: string; horizontal?: boolean; opacidad?: number }> = ({ caja, avance, color = "77,230,255", horizontal = false, opacidad = 1 }) => {
  const f = useCurrentFrame();
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  const [x, y, w, h] = caja;
  if (avance <= 0 || avance >= 1.02 || opacidad <= 0) return null;
  const pos = horizontal ? x + w * avance : y + h * avance;
  const titila = 0.85 + 0.15 * Math.sin(f * 1.7);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: opacidad }}>
      <defs>
        <linearGradient id={`${id}-estela`} x1="0" y1={horizontal ? "0" : "1"} x2={horizontal ? "1" : "0"} y2="0">
          <stop offset="0%" stopColor={`rgba(${color},0)`} />
          <stop offset="100%" stopColor={`rgba(${color},0.22)`} />
        </linearGradient>
        <pattern id={`${id}-grilla`} width={34} height={34} patternUnits="userSpaceOnUse">
          <path d="M 34 0 L 0 0 0 34" fill="none" stroke={`rgba(${color},0.22)`} strokeWidth={1.5} />
        </pattern>
      </defs>
      {horizontal ? (
        <>
          <rect x={x} y={y} width={pos - x} height={h} fill={`url(#${id}-grilla)`} opacity={0.7} />
          <rect x={Math.max(x, pos - 160)} y={y} width={Math.min(160, pos - x)} height={h} fill={`url(#${id}-estela)`} />
          <line x1={pos} y1={y - 30} x2={pos} y2={y + h + 30} stroke={`rgba(${color},0.35)`} strokeWidth={34 * titila} />
          <line x1={pos} y1={y - 30} x2={pos} y2={y + h + 30} stroke="rgba(235,255,255,0.95)" strokeWidth={5} />
        </>
      ) : (
        <>
          <rect x={x} y={y} width={w} height={pos - y} fill={`url(#${id}-grilla)`} opacity={0.7} />
          <rect x={x} y={Math.max(y, pos - 160)} width={w} height={Math.min(160, pos - y)} fill={`url(#${id}-estela)`} />
          <line x1={x - 30} y1={pos} x2={x + w + 30} y2={pos} stroke={`rgba(${color},0.35)`} strokeWidth={34 * titila} />
          <line x1={x - 30} y1={pos} x2={x + w + 30} y2={pos} stroke="rgba(235,255,255,0.95)" strokeWidth={5} />
        </>
      )}
    </svg>
  );
};

// Gota de líquido luminoso centrada en (x, y) con radio `r`. `estira` > 0 la alarga hacia arriba (gota que sube),
// < 0 hacia abajo (gota que cae). `color` "r,g,b". Es un `<g>`: va dentro de un svg.
export const GotaLuzG: React.FC<{ x: number; y: number; r: number; color?: string; estira?: number; opacidad?: number; brillo?: number }> = ({ x, y, r, color = "77,230,255", estira = 0, opacidad = 1, brillo = 1 }) => {
  const e = Math.max(-1, Math.min(1, estira));
  const punta = r * (1 + 1.4 * Math.abs(e));
  const dir = e >= 0 ? -1 : 1;
  const d = `M ${x - r} ${y} A ${r} ${r} 0 0 ${dir < 0 ? 0 : 1} ${x + r} ${y} Q ${x + r * 0.5} ${y + dir * punta * 0.7} ${x} ${y + dir * punta} Q ${x - r * 0.5} ${y + dir * punta * 0.7} ${x - r} ${y} Z`;
  return (
    <g opacity={opacidad}>
      <circle cx={x} cy={y} r={r * 2.4} fill={`rgba(${color},${0.16 * brillo})`} />
      <path d={d} fill={`rgba(${color},0.88)`} stroke="rgba(235,255,255,0.9)" strokeWidth={Math.max(1, r * 0.08)} />
      <ellipse cx={x - r * 0.3} cy={y - r * 0.3} rx={r * 0.28} ry={r * 0.2} fill="rgba(255,255,255,0.85)" />
    </g>
  );
};

// ---------- llave de luz ----------
export const LlaveLuz: React.FC<{ x: number; y: number; tam?: number; rot?: number; color?: string; brillo?: number }> = ({ x, y, tam = 90, rot = 0, color = "255,184,80", brillo = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${tam / 90})`} style={{ filter: `drop-shadow(0 0 ${(10 * brillo).toFixed(1)}px rgb(${color}))` }}>
    <circle cx={-26} cy={0} r={20} fill="none" stroke={`rgb(${color})`} strokeWidth={9} />
    <circle cx={-26} cy={0} r={7} fill={`rgba(${color},0.5)`} />
    <path d="M -6 0 L 44 0 M 30 0 L 30 14 M 42 0 L 42 11" stroke={`rgb(${color})`} strokeWidth={9} strokeLinecap="round" />
    <path d="M -36 -8 L -30 -14" stroke="#FFFFFF" strokeWidth={3} strokeLinecap="round" opacity={0.7} />
  </g>
);

// Destello en estrella de cuatro puntas (revelar un detalle). `en` = frame del pico; dura `duracion`.
export const BrilloPunto: React.FC<{ x: number; y: number; en: number; tam?: number; color?: string; duracion?: number }> = ({ x, y, en, tam = 60, color = "255,255,255", duracion = 18 }) => {
  const f = useCurrentFrame();
  const t = (f - en) / duracion;
  if (t < -0.3 || t > 1) return null;
  const k = t < 0 ? (t + 0.3) / 0.3 : 1 - CURVA.entra(t);
  const s = tam * (0.4 + 0.6 * k);
  const g = (f - en) * 3;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
      <g transform={`translate(${x} ${y}) rotate(${g})`} opacity={k}>
        <circle r={s * 0.5} fill={`rgba(${color},0.25)`} />
        <path d={`M 0 ${-s} Q ${s * 0.12} ${-s * 0.12} ${s} 0 Q ${s * 0.12} ${s * 0.12} 0 ${s} Q ${-s * 0.12} ${s * 0.12} ${-s} 0 Q ${-s * 0.12} ${-s * 0.12} 0 ${-s} Z`} fill={`rgba(${color},0.95)`} />
      </g>
    </svg>
  );
};
