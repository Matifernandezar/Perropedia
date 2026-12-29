// Pirotecnia, Navidad y refugio — piezas reutilizables en estilo wireframe luminoso (fondos oscuros).
//   FuegoArtificialG / FuegoArtificial: estela que sube + estallido de chispas con gravedad (`en` = cuadro del estallido).
//   ArbolNavidadWireframe: árbol de Navidad de líneas doradas con luces que titilan y estrella.
//   VentanaWireframe: ventana de noche (cielo, parantes) con `children` SVG recortados adentro (fuegos), `vibra`, `cortina`.
//   CamaWireframe: cama de perfil con hueco debajo (escondite). VentiladorWireframe y ParlanteWireframe (aspas, cono que bombea).
//   CuartoSeguroWireframe: corte arquitectónico de un cuarto interno con cueva, ventana con cortina, ventilador y parlante;
//     `parte` "fondo" → gato → "frente"; capas `refugio`, `cortina`, `acustica` 0..1; `alerta` = ondas rojas de afuera.
//   SenalAguda: onda de alta frecuencia con picos que viaja de A a B (silbido, alarma). OndasCalma: arcos suaves que salen de un punto.
//   EspectroAuditivo: comparativa de rangos de audición en escala logarítmica (bandas que se llenan, límite y zona ultrasónica).
import React, { useId } from "react";
import { useCurrentFrame } from "remotion";
import { FUENTE_TEXTO } from "../../marca/fuentes";
import { CURVA, ruido, tramoK } from "./animacion";

type P2 = [number, number];
const rnd = (s: number) => {
  const x = Math.sin(s * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const lim = (u: number) => Math.max(0, Math.min(1, u));
const glow = (c: string, r = 8) => ({ filter: `drop-shadow(0 0 ${r}px rgba(${c},0.9))` });

// ---------------------------------------------------------------------------------------------------------------
// Fuego artificial
// ---------------------------------------------------------------------------------------------------------------
export type PropsFuego = {
  x: number;
  y: number; // punto del estallido
  en: number; // cuadro del estallido
  subida?: number; // cuadros de la estela que sube antes (0 = sin estela)
  desdeY?: number; // de dónde sube
  color?: string; // "r,g,b"
  color2?: string;
  radio?: number;
  particulas?: number;
  duracion?: number;
  gravedad?: number;
  semilla?: number;
  grosor?: number;
};
export const FuegoArtificialG: React.FC<PropsFuego> = ({ x, y, en, subida = 18, desdeY, color = "255,206,120", color2 = "255,90,70", radio = 220, particulas = 34, duracion = 46, gravedad = 0.22, semilla = 1, grosor = 4 }) => {
  const f = useCurrentFrame();
  const t = f - en;
  if (t < -subida || t > duracion) return null;
  if (t < 0) {
    const u = (t + subida) / subida;
    const y0 = desdeY ?? y + 600;
    const yy = lerp(y0, y, CURVA.sale(u));
    return (
      <g>
        <line x1={x} y1={yy} x2={x + ruido(f, semilla, 0.9) * 4} y2={yy + 70} stroke={`rgba(${color},0.5)`} strokeWidth={grosor} strokeLinecap="round" />
        <circle cx={x} cy={yy} r={grosor * 1.4} fill={`rgb(${color})`} style={glow(color, 6)} />
      </g>
    );
  }
  const op = 1 - lim((t - duracion * 0.45) / (duracion * 0.55));
  const pos = (i: number, tt: number): P2 => {
    const a = (i / particulas) * Math.PI * 2 + rnd(semilla * 31 + i) * 0.25;
    const v = radio * (0.65 + 0.35 * rnd(semilla * 17 + i * 3));
    const r = v * (1 - Math.exp(-tt / 7));
    return [x + Math.cos(a) * r, y + Math.sin(a) * r + gravedad * tt * tt * 0.5];
  };
  return (
    <g opacity={op}>
      {t < 8 && <circle cx={x} cy={y} r={radio * 0.45 * (1 - t / 8) + 8} fill={`rgba(255,250,235,${0.85 * (1 - t / 8)})`} style={glow(color, 30)} />}
      {Array.from({ length: particulas }, (_, i) => {
        const p = pos(i, t);
        const q = pos(i, Math.max(0, t - 5));
        const c = i % 3 === 0 ? color2 : color;
        const tit = 0.65 + 0.35 * Math.sin(f * 1.3 + i);
        return (
          <g key={i}>
            <line x1={q[0]} y1={q[1]} x2={p[0]} y2={p[1]} stroke={`rgba(${c},${0.55 * tit})`} strokeWidth={grosor} strokeLinecap="round" />
            <circle cx={p[0]} cy={p[1]} r={grosor * 0.9} fill={`rgba(255,248,230,${tit})`} style={glow(c, 5)} />
          </g>
        );
      })}
    </g>
  );
};
export const FuegoArtificial: React.FC<PropsFuego> = (p) => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
    <FuegoArtificialG {...p} />
  </svg>
);

// ---------------------------------------------------------------------------------------------------------------
// Árbol de Navidad wireframe
// ---------------------------------------------------------------------------------------------------------------
export const ArbolNavidadWireframe: React.FC<{ x: number; piso: number; alto?: number; color?: string; brillo?: number; luces?: boolean; o?: number }> = ({ x, piso, alto = 700, color = "255,206,120", brillo = 1, luces = true, o = 1 }) => {
  const f = useCurrentFrame();
  const top = piso - alto;
  const tronco = alto * 0.09;
  const base = piso - tronco;
  const pisos = [
    [0.0, 0.36, 0.2],
    [0.22, 0.66, 0.34],
    [0.48, 1, 0.48],
  ];
  const yA = (k: number) => top + (base - top) * k;
  const lucesPts: P2[] = [];
  for (let i = 0; i < 26; i++) {
    const k = 0.12 + 0.86 * rnd(i * 7.3);
    const ancho = alto * 0.48 * k * (0.8 + 0.2 * rnd(i));
    lucesPts.push([x + (rnd(i * 3.1) * 2 - 1) * ancho * 0.85, yA(k) + 6]);
  }
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: o }}>
      <g stroke={`rgba(${color},${0.75 * brillo})`} fill="none" strokeWidth={3} strokeLinejoin="round" style={glow(color, 6)}>
        {pisos.map(([a, b, w], i) => {
          const y1 = yA(a), y2 = yA(b), hw = alto * w;
          return (
            <g key={i}>
              <path d={`M ${x} ${y1} Q ${x - hw * 0.35} ${lerp(y1, y2, 0.6)} ${x - hw} ${y2} Q ${x} ${y2 + 26} ${x + hw} ${y2} Q ${x + hw * 0.35} ${lerp(y1, y2, 0.6)} ${x} ${y1} Z`} fill={`rgba(${color},0.04)`} />
              {[-0.5, 0, 0.5].map((s) => (
                <line key={s} x1={x} y1={y1 + 10} x2={x + s * hw} y2={y2 + 8} strokeWidth={1.5} opacity={0.45} />
              ))}
            </g>
          );
        })}
        {/* guirnalda en zigzag */}
        <path d={`M ${x - alto * 0.12} ${yA(0.25)} Q ${x} ${yA(0.33)} ${x + alto * 0.22} ${yA(0.42)} Q ${x} ${yA(0.52)} ${x - alto * 0.32} ${yA(0.66)} Q ${x} ${yA(0.78)} ${x + alto * 0.42} ${yA(0.9)}`} strokeWidth={2} strokeDasharray="6 8" opacity={0.7} />
        <rect x={x - alto * 0.04} y={base} width={alto * 0.08} height={tronco} strokeWidth={2.5} />
      </g>
      {/* estrella */}
      <g transform={`translate(${x} ${top - 18}) rotate(${Math.sin(f / 30) * 6})`} style={glow("255,230,150", 14)}>
        <path d={Array.from({ length: 10 }, (_, i) => {
          const r = i % 2 ? 14 : 34;
          const a = (i / 10) * Math.PI * 2 - Math.PI / 2;
          return `${i ? "L" : "M"} ${Math.cos(a) * r} ${Math.sin(a) * r}`;
        }).join(" ") + " Z"} fill={`rgba(255,236,170,${0.85 * brillo})`} stroke="#FFF4D0" strokeWidth={2} />
      </g>
      {luces &&
        lucesPts.map(([lx, ly], i) => {
          const tit = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(f / (5 + (i % 4)) + i * 1.7));
          const c = ["255,214,120", "255,120,90", "140,220,255", "255,240,200"][i % 4];
          return <circle key={i} cx={lx} cy={ly} r={5} fill={`rgba(${c},${tit * brillo})`} style={glow(c, 8)} />;
        })}
    </svg>
  );
};

// ---------------------------------------------------------------------------------------------------------------
// Ventana de noche (con fuegos adentro) y cortina
// ---------------------------------------------------------------------------------------------------------------
export const VentanaWireframe: React.FC<{ x: number; y: number; ancho: number; alto: number; color?: string; vibra?: number; cortina?: number; colorCortina?: string; brillo?: number; children?: React.ReactNode }> = ({ x, y, ancho, alto, color = "190,215,255", vibra = 0, cortina = 0, colorCortina = "77,230,255", brillo = 1, children }) => {
  const f = useCurrentFrame();
  const id = useId().replace(/:/g, "");
  const dx = vibra * Math.sin(f * 2.3) * 6;
  const dy = vibra * Math.cos(f * 3.1) * 3;
  const c = lim(cortina);
  const pliegues = 7;
  const panoW = (ancho / 2) * c;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
      <defs>
        <clipPath id={`${id}-v`}>
          <rect x={x} y={y} width={ancho} height={alto} />
        </clipPath>
        <linearGradient id={`${id}-c`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#0B1838" />
          <stop offset="1" stopColor="#1A1430" />
        </linearGradient>
      </defs>
      <g transform={`translate(${dx} ${dy})`}>
        <rect x={x} y={y} width={ancho} height={alto} fill={`url(#${id}-c)`} />
        {Array.from({ length: 22 }, (_, i) => (
          <circle key={i} cx={x + rnd(i * 5.1) * ancho} cy={y + rnd(i * 9.7) * alto * 0.7} r={1.6 + rnd(i) * 1.4} fill="#EAF2FF" opacity={0.3 + 0.4 * Math.abs(Math.sin(f / 20 + i))} />
        ))}
        {/* edificios lejanos */}
        <path d={`M ${x} ${y + alto} L ${x} ${y + alto * 0.78} L ${x + ancho * 0.18} ${y + alto * 0.78} L ${x + ancho * 0.18} ${y + alto * 0.7} L ${x + ancho * 0.36} ${y + alto * 0.7} L ${x + ancho * 0.36} ${y + alto * 0.83} L ${x + ancho * 0.55} ${y + alto * 0.83} L ${x + ancho * 0.55} ${y + alto * 0.66} L ${x + ancho * 0.74} ${y + alto * 0.66} L ${x + ancho * 0.74} ${y + alto * 0.8} L ${x + ancho} ${y + alto * 0.8} L ${x + ancho} ${y + alto} Z`} fill="#070B18" stroke={`rgba(${color},0.25)`} strokeWidth={1.5} />
        <g clipPath={`url(#${id}-v)`}>{children}</g>
        <g fill="none" stroke={`rgba(${color},${0.85 * brillo})`} style={glow(color, 6)}>
          <rect x={x} y={y} width={ancho} height={alto} strokeWidth={5} />
          <line x1={x + ancho / 2} y1={y} x2={x + ancho / 2} y2={y + alto} strokeWidth={3} />
          <line x1={x} y1={y + alto * 0.45} x2={x + ancho} y2={y + alto * 0.45} strokeWidth={3} />
          <rect x={x - 18} y={y + alto} width={ancho + 36} height={16} strokeWidth={3} />
        </g>
      </g>
      {/* cortina gruesa: dos paños que se cierran desde los costados */}
      {c > 0.01 &&
        [0, 1].map((lado) => {
          const x0 = lado === 0 ? x - 20 : x + ancho + 20 - panoW - 20;
          const w = panoW + 20;
          return (
            <g key={lado}>
              <rect x={x0} y={y - 30} width={w} height={alto + 50} fill="rgba(10,30,52,0.92)" stroke={`rgba(${colorCortina},0.8)`} strokeWidth={3} style={glow(colorCortina, 8)} />
              {Array.from({ length: pliegues }, (_, i) => (
                <line key={i} x1={x0 + ((i + 0.5) / pliegues) * w} y1={y - 26} x2={x0 + ((i + 0.5) / pliegues) * w + Math.sin(f / 30 + i) * 3} y2={y + alto + 16} stroke={`rgba(${colorCortina},0.35)`} strokeWidth={2} />
              ))}
            </g>
          );
        })}
      {c > 0.01 && <line x1={x - 40} y1={y - 30} x2={x + ancho + 40} y2={y - 30} stroke={`rgba(${colorCortina},0.9)`} strokeWidth={6} strokeLinecap="round" />}
    </svg>
  );
};

// ---------------------------------------------------------------------------------------------------------------
// Cama de perfil (con hueco debajo), ventilador y parlante
// ---------------------------------------------------------------------------------------------------------------
export const CamaWireframe: React.FC<{ x: number; piso: number; ancho?: number; alto?: number; color?: string; o?: number }> = ({ x, piso, ancho = 640, alto = 330, color = "190,215,255", o = 1 }) => {
  const col = alto * 0.55; // altura del bastidor
  const yB = piso - col;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: o }}>
      <g fill="none" stroke={`rgba(${color},0.8)`} strokeWidth={3.5} strokeLinejoin="round" style={glow(color, 6)}>
        {/* respaldo */}
        <path d={`M ${x} ${piso} L ${x} ${piso - alto * 1.5} Q ${x + 40} ${piso - alto * 1.62} ${x + 80} ${piso - alto * 1.5} L ${x + 80} ${yB}`} fill="rgba(140,170,220,0.05)" />
        {/* bastidor y patas */}
        <rect x={x + 80} y={yB - 22} width={ancho - 80} height={22} fill="rgba(140,170,220,0.06)" />
        <line x1={x + ancho - 16} y1={yB} x2={x + ancho - 16} y2={piso} />
        {/* colchón */}
        <rect x={x + 80} y={yB - 22 - alto * 0.3} width={ancho - 70} height={alto * 0.3} rx={20} fill="rgba(140,170,220,0.05)" />
        {/* manta que cae del borde */}
        <path d={`M ${x + 200} ${yB - 22 - alto * 0.34} Q ${x + ancho * 0.6} ${yB - 40 - alto * 0.36} ${x + ancho + 18} ${yB - 30 - alto * 0.3} L ${x + ancho + 22} ${yB + 40} Q ${x + ancho - 20} ${yB + 56} ${x + ancho - 60} ${yB + 36}`} stroke={`rgba(${color},0.55)`} strokeDasharray="10 7" />
        {/* almohada */}
        <rect x={x + 96} y={yB - 22 - alto * 0.3 - 34} width={140} height={44} rx={20} />
      </g>
    </svg>
  );
};

export const VentiladorWireframeG: React.FC<{ x: number; y: number; escala?: number; giro?: number; color?: string }> = ({ x, y, escala = 1, giro = 0, color = "77,230,255" }) => (
  <g transform={`translate(${x} ${y}) scale(${escala})`} fill="none" stroke={`rgba(${color},0.9)`} strokeWidth={3} style={glow(color, 6)}>
    <line x1={0} y1={0} x2={0} y2={250} strokeWidth={5} />
    <ellipse cx={0} cy={256} rx={70} ry={14} />
    <circle cx={0} cy={0} r={92} />
    <circle cx={0} cy={0} r={74} opacity={0.4} />
    {Array.from({ length: 12 }, (_, i) => (
      <line key={i} x1={0} y1={0} x2={Math.cos((i / 12) * Math.PI * 2) * 92} y2={Math.sin((i / 12) * Math.PI * 2) * 92} strokeWidth={1} opacity={0.35} />
    ))}
    <g transform={`rotate(${giro})`}>
      {[0, 120, 240].map((a) => (
        <path key={a} transform={`rotate(${a})`} d="M 0 -8 C 30 -40 70 -40 72 -14 C 70 6 30 10 0 8 Z" fill={`rgba(${color},0.18)`} />
      ))}
    </g>
    <circle cx={0} cy={0} r={12} fill={`rgba(${color},0.5)`} />
  </g>
);

export const ParlanteWireframeG: React.FC<{ x: number; y: number; escala?: number; bombeo?: number; color?: string }> = ({ x, y, escala = 1, bombeo = 0, color = "77,230,255" }) => (
  <g transform={`translate(${x} ${y}) scale(${escala})`} fill="none" stroke={`rgba(${color},0.9)`} strokeWidth={3} style={glow(color, 6)}>
    <rect x={-60} y={-100} width={120} height={200} rx={12} fill="rgba(20,40,70,0.4)" />
    <circle cx={0} cy={-46} r={22} />
    <circle cx={0} cy={36} r={42 + bombeo * 4} />
    <circle cx={0} cy={36} r={16 + bombeo * 3} fill={`rgba(${color},0.3)`} />
  </g>
);

// Arcos suaves que salen de un punto (calma, música, ruido blanco). `de` = origen; `dir` = ángulo en grados.
export const OndasCalmaG: React.FC<{ de: P2; desde: number; dir?: number; abertura?: number; cada?: number; vida?: number; alcance?: number; color?: string; fuerza?: number }> = ({ de, desde, dir = 180, abertura = 70, cada = 14, vida = 60, alcance = 420, color = "77,230,255", fuerza = 1 }) => {
  const f = useCurrentFrame();
  if (f < desde || fuerza <= 0.01) return null;
  const arcos: number[] = [];
  for (let k = Math.max(0, Math.floor((f - desde - vida) / cada)); desde + k * cada <= f; k++) arcos.push(desde + k * cada);
  const a0 = ((dir - abertura / 2) * Math.PI) / 180;
  const a1 = ((dir + abertura / 2) * Math.PI) / 180;
  return (
    <g fill="none" strokeLinecap="round">
      {arcos.map((n) => {
        const u = (f - n) / vida;
        const r = 30 + u * alcance;
        const p0: P2 = [de[0] + Math.cos(a0) * r, de[1] + Math.sin(a0) * r];
        const p1: P2 = [de[0] + Math.cos(a1) * r, de[1] + Math.sin(a1) * r];
        return <path key={n} d={`M ${p0[0]} ${p0[1]} A ${r} ${r} 0 0 1 ${p1[0]} ${p1[1]}`} stroke={`rgba(${color},${fuerza * 0.8 * (1 - u)})`} strokeWidth={5 * (1 - u * 0.5)} style={glow(color, 8)} />;
      })}
    </g>
  );
};

// Onda aguda con picos que viaja de A a B (silbido, alarma). `avance` 0..1 = cuánto del camino ya recorrió.
export const SenalAgudaG: React.FC<{ de: P2; a: P2; avance?: number; amplitud?: number; picos?: number; color?: string; grosor?: number; o?: number }> = ({ de, a, avance = 1, amplitud = 34, picos = 26, color = "255,90,70", grosor = 4, o = 1 }) => {
  const f = useCurrentFrame();
  const L = Math.hypot(a[0] - de[0], a[1] - de[1]);
  const ux = (a[0] - de[0]) / L, uy = (a[1] - de[1]) / L;
  const nx = -uy, ny = ux;
  const n = picos * 2;
  const pts: string[] = [];
  for (let i = 0; i <= n * lim(avance); i++) {
    const s = (i / n) * L;
    const sgn = i % 2 ? 1 : -1;
    const amp = amplitud * (0.5 + 0.5 * Math.abs(Math.sin(i * 0.9 + f * 0.8))) * (i === 0 ? 0 : 1);
    pts.push(`${(de[0] + ux * s + nx * sgn * amp).toFixed(1)},${(de[1] + uy * s + ny * sgn * amp).toFixed(1)}`);
  }
  if (pts.length < 2) return null;
  return <polyline points={pts.join(" ")} fill="none" stroke={`rgba(${color},${0.9 * o})`} strokeWidth={grosor} strokeLinejoin="miter" style={glow(color, 8)} />;
};

// ---------------------------------------------------------------------------------------------------------------
// Cuarto seguro (corte arquitectónico)
// ---------------------------------------------------------------------------------------------------------------
export const CUARTO_SEGURO = {
  piso: 1320,
  techo: 560,
  muroX: 860, // pared exterior (derecha)
  ventana: { x: 880, y: 720, ancho: 150, alto: 300 },
  cueva: { x: 150, y: 1320, ancho: 430, alto: 300 }, // x = izquierda, y = piso
  ventilador: [690, 1000] as P2,
  parlante: [500, 1222] as P2,
};
export const CuartoSeguroWireframe: React.FC<{ parte: "fondo" | "frente"; refugio?: number; cortina?: number; acustica?: number; alerta?: number; color?: string; calma?: string; desde?: number }> = ({ parte, refugio = 0, cortina = 0, acustica = 0, alerta = 0, color = "170,195,235", calma = "77,230,255", desde = 0 }) => {
  const f = useCurrentFrame();
  const C = CUARTO_SEGURO;
  const cv = C.cueva;
  const r = lim(refugio);
  const mezcla = (a: string, b: string, u: number) => {
    const A = a.split(",").map(Number), B = b.split(",").map(Number);
    return A.map((v, i) => Math.round(lerp(v, B[i], u))).join(",");
  };
  const cCueva = mezcla(color, calma, r);
  if (parte === "fondo") {
    return (
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
        {/* ondas rojas de afuera (se amortiguan con la cortina y la capa acústica) */}
        {alerta > 0 &&
          [0, 1, 2, 3].map((k) => {
            const u = (((f - desde) / 40 + k / 4) % 1 + 1) % 1;
            const rr = 60 + u * 520;
            const atenua = 1 - 0.75 * lim(cortina) - 0.2 * lim(acustica);
            return <circle key={k} cx={C.ventana.x + 260} cy={C.ventana.y + C.ventana.alto / 2} r={rr} fill="none" stroke={`rgba(255,80,60,${alerta * (1 - u) * 0.7 * (rr < 300 ? 1 : atenua)})`} strokeWidth={10 * (1 - u) + 2} style={glow("255,80,60", 10)} />;
          })}
        {/* cuarto en corte: piso, techo, pared exterior con la ventana */}
        <g fill="none" stroke={`rgba(${color},0.7)`} strokeWidth={3.5} style={glow(color, 5)}>
          <line x1={40} y1={C.piso} x2={C.muroX + 40} y2={C.piso} strokeWidth={5} />
          <line x1={40} y1={C.techo} x2={C.muroX + 40} y2={C.techo} />
          <path d={`M ${C.muroX} ${C.techo} L ${C.muroX} ${C.ventana.y} M ${C.muroX} ${C.ventana.y + C.ventana.alto} L ${C.muroX} ${C.piso}`} strokeWidth={5} />
          <path d={`M ${C.muroX + 40} ${C.techo} L ${C.muroX + 40} ${C.ventana.y} M ${C.muroX + 40} ${C.ventana.y + C.ventana.alto} L ${C.muroX + 40} ${C.piso}`} strokeWidth={5} />
          <line x1={C.muroX} y1={C.ventana.y} x2={C.muroX + 40} y2={C.ventana.y} />
          <line x1={C.muroX} y1={C.ventana.y + C.ventana.alto} x2={C.muroX + 40} y2={C.ventana.y + C.ventana.alto} />
          <line x1={C.muroX + 20} y1={C.ventana.y} x2={C.muroX + 20} y2={C.ventana.y + C.ventana.alto} strokeWidth={2} opacity={0.6} />
          {/* grilla del piso en perspectiva */}
          {Array.from({ length: 9 }, (_, i) => (
            <line key={i} x1={60 + i * 100} y1={C.piso} x2={20 + i * 108} y2={C.piso + 90} strokeWidth={1.2} opacity={0.3} />
          ))}
          <line x1={20} y1={C.piso + 90} x2={C.muroX + 60} y2={C.piso + 90} strokeWidth={1.2} opacity={0.3} />
        </g>
        {/* cueva: fondo y techo de la caja */}
        <g style={glow(cCueva, 6 + 10 * r)}>
          <rect x={cv.x} y={cv.y - cv.alto} width={cv.ancho} height={cv.alto} fill={`rgba(8,20,40,${0.5 + 0.4 * r})`} stroke={`rgba(${cCueva},0.6)`} strokeWidth={3} />
          <rect x={cv.x} y={cv.y - cv.alto} width={cv.ancho} height={cv.alto} fill={`rgba(${calma},${0.08 * r})`} />
        </g>
      </svg>
    );
  }
  const giro = (f - desde) * 18 * lim(acustica * 3);
  const late = 0.5 + 0.5 * Math.sin(f / 5);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
      {/* frente de la cueva: marco, manta que cae y aberturas */}
      <g fill="none" stroke={`rgba(${cCueva},0.95)`} strokeWidth={4} style={glow(cCueva, 6 + 10 * r)}>
        <path d={`M ${cv.x} ${cv.y} L ${cv.x} ${cv.y - cv.alto} L ${cv.x + cv.ancho} ${cv.y - cv.alto} L ${cv.x + cv.ancho} ${cv.y}`} />
        <path d={`M ${cv.x - 30} ${cv.y - cv.alto - 10} Q ${cv.x + cv.ancho / 2} ${cv.y - cv.alto - 50} ${cv.x + cv.ancho + 30} ${cv.y - cv.alto - 10} L ${cv.x + cv.ancho + 40} ${cv.y - cv.alto * 0.45} Q ${cv.x + cv.ancho + 10} ${cv.y - cv.alto * 0.38} ${cv.x + cv.ancho - 10} ${cv.y - cv.alto * 0.5}`} fill={`rgba(${calma},${0.1 * r})`} strokeDasharray={r > 0.5 ? undefined : "10 8"} />
        <path d={`M ${cv.x - 30} ${cv.y - cv.alto - 10} L ${cv.x - 40} ${cv.y - cv.alto * 0.5}`} />
      </g>
      {/* ventilador y parlante (capa acústica) */}
      <g opacity={0.35 + 0.65 * lim(acustica * 2)}>
        <VentiladorWireframeG x={C.ventilador[0]} y={C.ventilador[1]} escala={0.9} giro={giro} color={calma} />
        <ParlanteWireframeG x={C.parlante[0]} y={C.parlante[1]} escala={0.8} bombeo={acustica * late} color={calma} />
      </g>
      <OndasCalmaG de={C.ventilador} desde={desde} dir={180} abertura={80} cada={16} vida={70} alcance={480} fuerza={acustica} />
      <OndasCalmaG de={[C.parlante[0], C.parlante[1] - 20]} desde={desde + 6} dir={-150} abertura={70} cada={20} vida={60} alcance={340} fuerza={acustica * 0.8} />
    </svg>
  );
};

// ---------------------------------------------------------------------------------------------------------------
// Espectro auditivo comparativo (escala logarítmica)
// ---------------------------------------------------------------------------------------------------------------
export type BandaAudio = {
  etiqueta: string;
  desde: number; // Hz
  hasta: number; // Hz
  avance: number; // 0..1 se llena de izquierda a derecha
  color: string; // "r,g,b"
  color2?: string; // degradé hacia la derecha
  rangoTexto?: string;
  extra?: { hasta: number; avance: number; texto?: string; color?: string }; // tramo que se suma (p. ej. con sonidos fuertes)
  atenuada?: number;
};
export const EspectroAuditivo: React.FC<{ x: number; y: number; ancho?: number; bandas: BandaAudio[]; minHz?: number; maxHz?: number; altoBanda?: number; sep?: number; limite?: number; limiteO?: number; limiteTexto?: string; ultraTexto?: string; marcas?: { hz: number; texto: string }[]; cursor?: number | null; o?: number }> = ({
  x,
  y,
  ancho = 940,
  bandas,
  minHz = 10,
  maxHz = 100000,
  altoBanda = 92,
  sep = 96,
  limite,
  limiteO = 0,
  limiteTexto = "LÍMITE HUMANO",
  ultraTexto = "ULTRASONIDO",
  marcas = [
    { hz: 20, texto: "20 Hz" },
    { hz: 1000, texto: "1 kHz" },
    { hz: 20000, texto: "20 kHz" },
    { hz: 100000, texto: "100 kHz" },
  ],
  cursor = null,
  o = 1,
}) => {
  const f = useCurrentFrame();
  const id = useId().replace(/:/g, "");
  const L0 = Math.log10(minHz), L1 = Math.log10(maxHz);
  const X = (hz: number) => x + ((Math.log10(Math.max(minHz, hz)) - L0) / (L1 - L0)) * ancho;
  const hzEn = (a: number, b: number, u: number) => Math.pow(10, lerp(Math.log10(a), Math.log10(b), lim(u)));
  const filaY = (i: number) => y + 70 + i * (altoBanda + sep);
  const altoTotal = 70 + bandas.length * (altoBanda + sep);
  const barras = (x0: number, x1: number, yy: number, c: string, sem: number) => {
    const n = Math.max(0, Math.floor((x1 - x0) / 11));
    return Array.from({ length: n }, (_, i) => {
      const h = altoBanda * (0.25 + 0.6 * Math.abs(Math.sin(i * 0.7 + f * 0.25 + sem) * Math.cos(i * 0.23 - f * 0.11)));
      return <rect key={i} x={x0 + 4 + i * 11} y={yy + altoBanda / 2 - h / 2} width={6} height={h} rx={3} fill={`rgba(${c},0.55)`} />;
    });
  };
  const txt = (tam: number, color = "#F4F7FB", peso = 900): React.CSSProperties => ({ fontFamily: FUENTE_TEXTO, fontWeight: peso, fontSize: tam, fill: color } as React.CSSProperties);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: o }}>
      <defs>
        <pattern id={`${id}-r`} width={18} height={18} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width={9} height={18} fill="rgba(255,197,61,0.12)" />
        </pattern>
        {bandas.map((b, i) => (
          <linearGradient key={i} id={`${id}-g${i}`} x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor={`rgb(${b.color})`} />
            <stop offset="1" stopColor={`rgb(${b.color2 ?? b.color})`} />
          </linearGradient>
        ))}
      </defs>
      {/* zona ultrasónica */}
      {limite && limiteO > 0 && (
        <g opacity={limiteO}>
          <rect x={X(limite)} y={y + 40} width={x + ancho - X(limite)} height={altoTotal - 20} fill={`url(#${id}-r)`} />
          <text x={(X(limite) + x + ancho) / 2} y={y + 30} textAnchor="middle" style={txt(Math.min(26, (x + ancho - X(limite)) / 7.2), "#FFC53D")}>{ultraTexto}</text>
          <line x1={X(limite)} y1={y + 20} x2={X(limite)} y2={y + altoTotal + 20} stroke="#FFC53D" strokeWidth={4} strokeDasharray="12 8" style={glow("255,197,61", 6)} />
          <text x={X(limite) - 12} y={y + 30} textAnchor="end" style={txt(26, "#FFE2A0")}>{limiteTexto}</text>
        </g>
      )}
      {bandas.map((b, i) => {
        const yy = filaY(i);
        const hz1 = hzEn(b.desde, b.hasta, b.avance);
        const x0 = X(b.desde), x1 = X(hz1);
        const op = 1 - 0.6 * (b.atenuada ?? 0);
        const ex = b.extra;
        const xe = ex ? X(hzEn(b.hasta, ex.hasta, ex.avance)) : x1;
        const late = 0.6 + 0.4 * Math.sin(f / 4);
        return (
          <g key={i} opacity={op}>
            <text x={x} y={yy - 16} style={txt(38)}>
              {b.etiqueta}
              {b.rangoTexto && b.avance > 0.9 && (
                <tspan dx={18} style={{ fontSize: 32, fill: `rgb(${b.color2 ?? b.color})` }}>{b.rangoTexto}</tspan>
              )}
            </text>
            <rect x={x} y={yy} width={ancho} height={altoBanda} rx={altoBanda / 2} fill="rgba(255,255,255,0.04)" stroke="rgba(200,215,240,0.25)" strokeWidth={2} />
            {b.avance > 0.01 && (
              <g>
                <rect x={x0} y={yy} width={Math.max(altoBanda, x1 - x0)} height={altoBanda} rx={altoBanda / 2} fill={`url(#${id}-g${i})`} opacity={0.35} style={glow(b.color, 10)} />
                {barras(x0 + 10, x1 - 10, yy, b.color2 ?? b.color, i * 3)}
                <rect x={x0} y={yy} width={Math.max(altoBanda, x1 - x0)} height={altoBanda} rx={altoBanda / 2} fill="none" stroke={`rgb(${b.color2 ?? b.color})`} strokeWidth={4} style={glow(b.color2 ?? b.color, 8)} />
              </g>
            )}
            {ex && ex.avance > 0.01 && (
              <g>
                <rect x={x1 - altoBanda / 2} y={yy - 6} width={xe - x1 + altoBanda / 2} height={altoBanda + 12} rx={(altoBanda + 12) / 2} fill={`rgba(${ex.color ?? "255,197,61"},${0.25 + 0.25 * late})`} stroke={`rgb(${ex.color ?? "255,197,61"})`} strokeWidth={4} style={glow(ex.color ?? "255,197,61", 14)} />
                {ex.texto && ex.avance > 0.9 && <text x={xe} y={yy + altoBanda + 46} textAnchor="end" style={txt(30, `rgb(${ex.color ?? "255,197,61"})`)}>{ex.texto}</text>}
              </g>
            )}
          </g>
        );
      })}
      {/* eje */}
      <g>
        <line x1={x} y1={y + altoTotal + 8} x2={x + ancho} y2={y + altoTotal + 8} stroke="rgba(200,215,240,0.5)" strokeWidth={2} />
        {marcas.map((m) => (
          <g key={m.hz}>
            <line x1={X(m.hz)} y1={y + altoTotal} x2={X(m.hz)} y2={y + altoTotal + 16} stroke="rgba(200,215,240,0.7)" strokeWidth={2} />
            <text x={X(m.hz)} y={y + altoTotal + 50} textAnchor="middle" style={txt(26, "#B9C8E0", 700)}>{m.texto}</text>
          </g>
        ))}
      </g>
      {cursor !== null && (
        <g>
          <line x1={X(cursor)} y1={y + 50} x2={X(cursor)} y2={y + altoTotal + 8} stroke="#FFFFFF" strokeWidth={3} style={glow("255,255,255", 10)} />
          <circle cx={X(cursor)} cy={y + altoTotal + 8} r={8} fill="#FFFFFF" />
        </g>
      )}
    </svg>
  );
};

// Atajo para animar el avance de una banda entre dos cuadros.
export const avanceBanda = (f: number, a: number, b: number) => tramoK(f, a, b, CURVA.suave);
