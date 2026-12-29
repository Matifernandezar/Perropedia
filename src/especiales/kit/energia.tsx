// Kit «energía y ritmos» (estética luminosa; svg de pantalla 1080×1920, todo por frames):
// - `MedidorEnergia`: anillo medidor que pasa de azul reposo a ámbar pulsante con `carga` 0..1 (batería, estrés, dosis).
// - `Reloj24h`: reloj radial de 24 horas con franjas encendidas (amanecer/atardecer, horarios) y aguja `hora`.
// - `CicloOrbital`: ciclo circular de N nodos unidos por flechas de luz (rutinas: cazar → comer → dormir).
// - `EstelaLuz`: estela doble (ámbar + cian) que sigue a algo que se mueve rápido (`pos(frame)`).
// - `VisorNocturno`: visor minimalista de cámara nocturna (esquinas, hora con dos puntos que titilan, líneas suaves).
// - `FantasmaDifuso`: silueta translúcida y borrosa que se desintegra en partículas (`desintegra`): mito del «fantasma».
import React, { useId } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { FUENTE_TEXTO, FUENTE_TITULO } from "../../marca/fuentes";
import { CURVA, lerp, limitar, tramoK } from "./animacion";

type P2 = [number, number];
const polar = (c: P2, r: number, gradosDesdeArriba: number): P2 => {
  const a = ((gradosDesdeArriba - 90) * Math.PI) / 180;
  return [c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)];
};
const arco = (c: P2, r: number, g0: number, g1: number) => {
  const a = polar(c, r, g0), b = polar(c, r, g1);
  const grande = Math.abs(g1 - g0) > 180 ? 1 : 0;
  return `M ${a[0].toFixed(1)} ${a[1].toFixed(1)} A ${r} ${r} 0 ${grande} ${g1 > g0 ? 1 : 0} ${b[0].toFixed(1)} ${b[1].toFixed(1)}`;
};
const mezclaRGB = (a: string, b: string, u: number) => {
  const A = a.split(",").map(Number), B = b.split(",").map(Number);
  return A.map((v, i) => Math.round(lerp(v, B[i], limitar(u)))).join(",");
};
const Svg: React.FC<{ children: React.ReactNode; o?: number }> = ({ children, o = 1 }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: o }}>
    {children}
  </svg>
);

// ---------- medidor de energía ----------
export const MedidorEnergia: React.FC<{
  x: number;
  y: number;
  radio?: number;
  carga: number; // 0..1
  grosor?: number;
  valor?: React.ReactNode; // texto del centro (p. ej. «16 h»)
  sub?: string; // renglón chico debajo del valor
  colorFrio?: string; // "r,g,b"
  colorCaliente?: string;
  marcas?: number;
  o?: number;
}> = ({ x, y, radio = 120, carga, grosor = 18, valor, sub, colorFrio = "90,170,255", colorCaliente = "255,190,70", marcas = 24, o = 1 }) => {
  const f = useCurrentFrame();
  const c = limitar(carga);
  const col = mezclaRGB(colorFrio, colorCaliente, c * 1.2 - 0.1);
  const lleno = c >= 0.999;
  const late = lleno ? 0.75 + 0.25 * Math.sin(f / 3) : 0.85 + 0.15 * Math.sin(f / 10);
  const C: P2 = [x, y];
  const id = useId().replace(/:/g, "");
  return (
    <>
      <Svg o={o}>
        <defs>
          <radialGradient id={`${id}-n`}>
            <stop offset="0%" stopColor={`rgba(${col},${(0.35 * late).toFixed(3)})`} />
            <stop offset="100%" stopColor={`rgba(${col},0)`} />
          </radialGradient>
        </defs>
        <circle cx={x} cy={y} r={radio * 1.35} fill={`url(#${id}-n)`} />
        <circle cx={x} cy={y} r={radio} fill="rgba(6,12,24,0.55)" stroke="rgba(160,200,255,0.18)" strokeWidth={grosor} />
        {Array.from({ length: marcas }, (_, i) => {
          const g = (i / marcas) * 360;
          const on = i / marcas < c;
          const a = polar(C, radio + grosor * 0.9, g), b = polar(C, radio + grosor * 1.45, g);
          return <line key={i} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={on ? `rgba(${col},0.95)` : "rgba(160,200,255,0.25)"} strokeWidth={3} strokeLinecap="round" />;
        })}
        {c > 0.003 && (
          <>
            <path d={arco(C, radio, 0, Math.min(359.9, c * 360))} stroke={`rgba(${col},${(0.35 * late).toFixed(3)})`} strokeWidth={grosor * 2.4} fill="none" strokeLinecap="round" />
            <path d={arco(C, radio, 0, Math.min(359.9, c * 360))} stroke={`rgb(${col})`} strokeWidth={grosor} fill="none" strokeLinecap="round" />
            <path d={arco(C, radio, 0, Math.min(359.9, c * 360))} stroke="rgba(255,255,255,0.7)" strokeWidth={grosor * 0.25} fill="none" strokeLinecap="round" />
            {(() => {
              const p = polar(C, radio, Math.min(359.9, c * 360));
              return <circle cx={p[0]} cy={p[1]} r={grosor * 0.75} fill="#FFFFFF" style={{ filter: `drop-shadow(0 0 10px rgb(${col}))` }} />;
            })()}
          </>
        )}
      </Svg>
      {valor !== undefined && (
        <div style={{ position: "absolute", left: x - radio, top: y - radio, width: radio * 2, height: radio * 2, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: o, pointerEvents: "none" }}>
          <div style={{ fontFamily: FUENTE_TITULO, fontWeight: 900, fontSize: radio * 0.5, color: "#FFFFFF", textShadow: `0 0 18px rgb(${col})`, lineHeight: 1 }}>{valor}</div>
          {sub && <div style={{ fontFamily: FUENTE_TEXTO, fontWeight: 700, fontSize: radio * 0.15, color: `rgb(${col})`, letterSpacing: 2, marginTop: radio * 0.06, textAlign: "center", maxWidth: radio * 1.6 }}>{sub}</div>}
        </div>
      )}
    </>
  );
};

// ---------- reloj de 24 horas ----------
export type FranjaReloj = { desde: number; hasta: number; color?: string; etiqueta?: string };
export const Reloj24h: React.FC<{
  x: number;
  y: number;
  radio?: number;
  hora?: number | null; // aguja (0..24); null = sin aguja
  franjas?: FranjaReloj[];
  aparece?: number; // 0..1 el aro se dibuja
  brilloFranjas?: number; // 0..1
  o?: number;
  color?: string; // "r,g,b" de la línea base
}> = ({ x, y, radio = 300, hora = null, franjas = [], aparece = 1, brilloFranjas = 1, o = 1, color = "150,200,255" }) => {
  const f = useCurrentFrame();
  const C: P2 = [x, y];
  const ap = limitar(aparece);
  const deg = (h: number) => (h / 24) * 360;
  const late = 0.8 + 0.2 * Math.sin(f / 9);
  return (
    <>
      <Svg o={o}>
        <circle cx={x} cy={y} r={radio} fill="rgba(6,12,26,0.35)" />
        <path d={arco(C, radio, 0, Math.max(0.1, ap * 359.9))} stroke={`rgba(${color},0.55)`} strokeWidth={3} fill="none" />
        <path d={arco(C, radio * 0.86, 0, Math.max(0.1, ap * 359.9))} stroke={`rgba(${color},0.18)`} strokeWidth={1.5} fill="none" strokeDasharray="4 10" />
        {Array.from({ length: 24 }, (_, h) => {
          if (h / 24 > ap) return null;
          const largo = h % 6 === 0 ? 26 : 12;
          const a = polar(C, radio - 2, deg(h)), b = polar(C, radio - 2 - largo, deg(h));
          return <line key={h} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={`rgba(${color},${h % 6 === 0 ? 0.9 : 0.45})`} strokeWidth={h % 6 === 0 ? 4 : 2} strokeLinecap="round" />;
        })}
        {franjas.map((fr, i) => {
          const col = fr.color ?? "255,190,70";
          const b = limitar(brilloFranjas * ap) * late;
          return (
            <g key={i} opacity={limitar(brilloFranjas * 1.5)}>
              <path d={arco(C, radio + 24, deg(fr.desde), deg(fr.hasta))} stroke={`rgba(${col},${(0.3 * b).toFixed(3)})`} strokeWidth={44} fill="none" strokeLinecap="round" />
              <path d={arco(C, radio + 24, deg(fr.desde), deg(fr.hasta))} stroke={`rgba(${col},${(0.95 * limitar(brilloFranjas)).toFixed(3)})`} strokeWidth={16} fill="none" strokeLinecap="round" />
            </g>
          );
        })}
        {/* sol arriba (mediodía), luna abajo (medianoche) */}
        {(() => {
          const s = polar(C, radio * 0.62, 180);
          const l = polar(C, radio * 0.62, 0);
          return (
            <g opacity={ap}>
              <circle cx={s[0]} cy={s[1]} r={radio * 0.07} fill="none" stroke="rgba(255,214,120,0.8)" strokeWidth={3} />
              {Array.from({ length: 8 }, (_, k) => {
                const a = polar([s[0], s[1]], radio * 0.1, k * 45), b = polar([s[0], s[1]], radio * 0.14, k * 45);
                return <line key={k} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke="rgba(255,214,120,0.8)" strokeWidth={3} strokeLinecap="round" />;
              })}
              <path d={`M ${l[0] + radio * 0.03} ${l[1] - radio * 0.08} A ${radio * 0.08} ${radio * 0.08} 0 1 0 ${l[0] + radio * 0.03} ${l[1] + radio * 0.08} A ${radio * 0.06} ${radio * 0.06} 0 1 1 ${l[0] + radio * 0.03} ${l[1] - radio * 0.08} Z`} fill="rgba(170,200,255,0.85)" />
            </g>
          );
        })()}
        {hora !== null && (
          <g opacity={ap}>
            {(() => {
              const p = polar(C, radio * 0.8, deg(hora));
              return (
                <>
                  <line x1={x} y1={y} x2={p[0]} y2={p[1]} stroke="rgba(77,230,255,0.3)" strokeWidth={14} strokeLinecap="round" />
                  <line x1={x} y1={y} x2={p[0]} y2={p[1]} stroke="#BFF6FF" strokeWidth={5} strokeLinecap="round" />
                  <circle cx={p[0]} cy={p[1]} r={9} fill="#FFFFFF" style={{ filter: "drop-shadow(0 0 10px #4DE6FF)" }} />
                </>
              );
            })()}
            <circle cx={x} cy={y} r={12} fill="#BFF6FF" />
          </g>
        )}
      </Svg>
      {[0, 6, 12, 18].map((h) => {
        const p = polar(C, radio - 58, deg(h));
        return (
          <div key={h} style={{ position: "absolute", left: p[0] - 40, top: p[1] - 18, width: 80, textAlign: "center", fontFamily: FUENTE_TEXTO, fontWeight: 700, fontSize: 28, color: `rgba(${color},0.85)`, opacity: o * limitar(ap * 1.5 - h / 24) }}>{`${h} h`}</div>
        );
      })}
      {franjas.map((fr, i) =>
        fr.etiqueta ? (
          (() => {
            const p = polar(C, radio + 82, deg((fr.desde + fr.hasta) / 2));
            return (
              <div key={i} style={{ position: "absolute", left: p[0] - 140, top: p[1] - 20, width: 280, textAlign: "center", fontFamily: FUENTE_TEXTO, fontWeight: 700, fontSize: 30, letterSpacing: 2, color: `rgb(${fr.color ?? "255,190,70"})`, opacity: o * limitar(brilloFranjas), textShadow: "0 2px 10px rgba(0,0,0,0.8)" }}>{fr.etiqueta}</div>
            );
          })()
        ) : null,
      )}
    </>
  );
};

// ---------- ciclo orbital ----------
export type NodoCiclo = { etiqueta: React.ReactNode; icono?: React.ReactNode; color?: string };
// `activo` = índice (con decimales) del nodo encendido (−1 = ninguno); `aparece` 0..N nodos que entran; `flujo` = el anillo
// de luz recorre las flechas. El ícono se dibuja centrado en (0, 0) dentro de un círculo de radio `radioNodo`.
export const CicloOrbital: React.FC<{
  x: number;
  y: number;
  radio?: number;
  nodos: NodoCiclo[];
  activo?: number;
  aparece?: number;
  flujo?: number; // 0..1 brillo de las flechas
  radioNodo?: number;
  inicio?: number; // grados desde arriba del primer nodo
  o?: number;
  tamanoEtiqueta?: number;
}> = ({ x, y, radio = 300, nodos, activo = -1, aparece = nodos.length, flujo = 1, radioNodo = 105, inicio = 0, o = 1, tamanoEtiqueta = 38 }) => {
  const f = useCurrentFrame();
  const C: P2 = [x, y];
  const n = nodos.length;
  const ang = (i: number) => inicio + (i * 360) / n;
  const pos = nodos.map((_, i) => polar(C, radio, ang(i)));
  const gap = (radioNodo / (2 * Math.PI * radio)) * 360 + 4;
  return (
    <>
      <Svg o={o}>
        {nodos.map((nd, i) => {
          const ap = limitar(aparece - i - 0.3);
          if (ap <= 0) return null;
          const g0 = ang(i) + gap, g1 = ang(i + 1) - gap;
          const col = nd.color ?? "255,190,70";
          const punta = polar(C, radio, g1);
          const antes = polar(C, radio, g1 - 3);
          const dir = Math.atan2(punta[1] - antes[1], punta[0] - antes[0]);
          const viaje = (f * 0.022 + i / n) % 1;
          const pv = polar(C, radio, lerp(g0, g1, viaje));
          return (
            <g key={`a${i}`} opacity={ap}>
              <path d={arco(C, radio, g0, lerp(g0, g1, ap))} stroke={`rgba(${col},${(0.25 * flujo).toFixed(3)})`} strokeWidth={22} fill="none" strokeLinecap="round" />
              <path d={arco(C, radio, g0, lerp(g0, g1, ap))} stroke={`rgba(${col},${(0.5 + 0.5 * flujo).toFixed(3)})`} strokeWidth={6} fill="none" strokeLinecap="round" />
              {ap > 0.95 && (
                <>
                  <path d={`M ${punta[0]} ${punta[1]} l ${(-22 * Math.cos(dir - 0.45)).toFixed(1)} ${(-22 * Math.sin(dir - 0.45)).toFixed(1)} M ${punta[0]} ${punta[1]} l ${(-22 * Math.cos(dir + 0.45)).toFixed(1)} ${(-22 * Math.sin(dir + 0.45)).toFixed(1)}`} stroke={`rgb(${col})`} strokeWidth={6} strokeLinecap="round" />
                  <circle cx={pv[0]} cy={pv[1]} r={18} fill={`rgba(${col},${(0.3 * flujo).toFixed(3)})`} />
                  <circle cx={pv[0]} cy={pv[1]} r={7} fill="#FFFFFF" opacity={flujo} />
                </>
              )}
            </g>
          );
        })}
        {nodos.map((nd, i) => {
          const ap = tramoK(aparece - i, 0, 1, CURVA.rebote);
          if (aparece - i <= 0) return null;
          const p = pos[i];
          const col = nd.color ?? "255,190,70";
          const on = Math.max(0, 1 - Math.abs(activo - i));
          return (
            <g key={`n${i}`} transform={`translate(${p[0]} ${p[1]}) scale(${(ap * (1 + 0.08 * on)).toFixed(3)})`}>
              <circle r={radioNodo * 1.3} fill={`rgba(${col},${(0.1 + 0.25 * on).toFixed(3)})`} />
              <circle r={radioNodo} fill="rgba(8,14,28,0.92)" stroke={`rgba(${col},${(0.55 + 0.45 * on).toFixed(3)})`} strokeWidth={5 + 3 * on} />
              <g opacity={0.65 + 0.35 * on}>{nd.icono}</g>
            </g>
          );
        })}
      </Svg>
      {nodos.map((nd, i) => {
        const p = pos[i];
        const ap = limitar(aparece - i);
        const col = nd.color ?? "255,190,70";
        return (
          <div key={`e${i}`} style={{ position: "absolute", left: p[0] - 200, top: p[1] + radioNodo + 14, width: 400, display: "flex", justifyContent: "center", opacity: o * ap }}>
            <div style={{ padding: "6px 22px", borderRadius: 999, background: "rgba(8,14,28,0.9)", border: `4px solid rgb(${col})`, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamanoEtiqueta, color: "#F4F7FB", whiteSpace: "nowrap", boxShadow: `0 0 24px rgba(${col},0.4)` }}>{nd.etiqueta}</div>
          </div>
        );
      })}
    </>
  );
};

// ---------- estela de luz ----------
// Dos hebras (colores `colores`) que siguen `pos(frame)` durante `largo` frames hacia atrás; se afinan hacia la cola.
export const EstelaLuz: React.FC<{ pos: (f: number) => P2; desde: number; hasta?: number; largo?: number; colores?: [string, string]; ancho?: number; separacion?: number; o?: number }> = ({
  pos,
  desde,
  hasta = 1e9,
  largo = 14,
  colores = ["255,190,70", "77,230,255"],
  ancho = 26,
  separacion = 16,
  o = 1,
}) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const fin = Math.min(f, hasta);
  const apaga = f > hasta ? 1 - limitar((f - hasta) / largo) : 1;
  if (apaga <= 0) return null;
  const pts: P2[] = [];
  for (let k = 0; k <= largo * 2; k++) {
    const t = fin - k / 2;
    if (t < desde) break;
    pts.push(pos(t));
  }
  if (pts.length < 2) return null;
  const hebra = (col: string, lado: number, w: number) =>
    pts.slice(0, -1).map((p, i) => {
      const q = pts[i + 1];
      const dx = q[0] - p[0], dy = q[1] - p[1];
      const L = Math.hypot(dx, dy) || 1;
      const nx = (-dy / L) * separacion * lado * (1 - i / pts.length), ny = (dx / L) * separacion * lado * (1 - i / pts.length);
      const k = 1 - i / (pts.length - 1);
      return <line key={i} x1={p[0] + nx} y1={p[1] + ny} x2={q[0] + nx} y2={q[1] + ny} stroke={`rgba(${col},${(k * 0.85 * apaga).toFixed(3)})`} strokeWidth={Math.max(1, w * k)} strokeLinecap="round" />;
    });
  return (
    <Svg o={o}>
      <g style={{ filter: `drop-shadow(0 0 12px rgb(${colores[0]}))` }}>{hebra(colores[0], 1, ancho)}</g>
      <g style={{ filter: `drop-shadow(0 0 12px rgb(${colores[1]}))` }}>{hebra(colores[1], -1, ancho * 0.7)}</g>
      {hebra("255,255,255", 0, ancho * 0.22)}
    </Svg>
  );
};

// ---------- visor nocturno ----------
export const VisorNocturno: React.FC<{ texto?: string; desde?: number; x?: number; y?: number; caja?: [number, number, number, number]; color?: string; o?: number }> = ({
  texto = "03:00 AM",
  desde = 0,
  x = 760,
  y = 330,
  caja = [70, 250, 940, 1180],
  color = "150,230,255",
  o = 1,
}) => {
  const f = useCurrentFrame();
  const e = tramoK(f, desde, desde + 14);
  if (e <= 0) return null;
  const [cx, cy, w, h] = caja;
  const L = 60;
  const esquina = (px: number, py: number, sx: number, sy: number, k: number) => <path key={k} d={`M ${px} ${py + sy * L} L ${px} ${py} L ${px + sx * L} ${py}`} stroke={`rgba(${color},0.6)`} strokeWidth={4} fill="none" strokeLinecap="round" />;
  const [hh, mm] = texto.split(":");
  const dos = Math.floor(f / 15) % 2 === 0;
  return (
    <AbsoluteFill style={{ opacity: o * e, pointerEvents: "none" }}>
      <Svg>
        {esquina(cx, cy, 1, 1, 0)}
        {esquina(cx + w, cy, -1, 1, 1)}
        {esquina(cx, cy + h, 1, -1, 2)}
        {esquina(cx + w, cy + h, -1, -1, 3)}
        {Array.from({ length: 30 }, (_, i) => (
          <line key={i} x1={cx} x2={cx + w} y1={cy + ((i * h) / 30 + f * 1.2) % h} y2={cy + ((i * h) / 30 + f * 1.2) % h} stroke={`rgba(${color},0.035)`} strokeWidth={2} />
        ))}
        <circle cx={cx + 40} cy={cy + 44} r={9} fill={`rgba(255,94,91,${dos ? 0.9 : 0.35})`} />
      </Svg>
      <div style={{ position: "absolute", left: x - 220, top: y - 40, width: 440, textAlign: "center", fontFamily: FUENTE_TEXTO, fontWeight: 600, fontSize: 76, letterSpacing: 8, color: `rgb(${color})`, textShadow: `0 0 22px rgba(${color},0.7)` }}>
        {hh}
        <span style={{ opacity: dos ? 1 : 0.25 }}>:</span>
        {mm}
      </div>
    </AbsoluteFill>
  );
};

// ---------- fantasma difuso ----------
// Silueta vaga (cabeza + manto) translúcida y borrosa; `desintegra` 0..1 la deshace en partículas que suben y se apagan.
export const FantasmaDifuso: React.FC<{ x: number; y: number; alto?: number; aparece?: number; desintegra?: number; color?: string; o?: number }> = ({ x, y, alto = 520, aparece = 1, desintegra = 0, color = "200,220,255", o = 1 }) => {
  const f = useCurrentFrame();
  const id = useId().replace(/:/g, "");
  const ap = limitar(aparece);
  const d = limitar(desintegra);
  const a = alto;
  const flota = Math.sin(f / 18) * 10;
  const cuerpo = `M ${x - a * 0.12} ${y - a * 0.72} C ${x - a * 0.26} ${y - a * 0.5} ${x - a * 0.3} ${y - a * 0.2} ${x - a * 0.28} ${y} Q ${x - a * 0.18} ${y - a * 0.06} ${x - a * 0.09} ${y} Q ${x} ${y - a * 0.07} ${x + a * 0.09} ${y} Q ${x + a * 0.18} ${y - a * 0.06} ${x + a * 0.28} ${y} C ${x + a * 0.3} ${y - a * 0.2} ${x + a * 0.26} ${y - a * 0.5} ${x + a * 0.12} ${y - a * 0.72} Z`;
  return (
    <Svg o={o * ap}>
      <defs>
        <filter id={`${id}-b`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={14 + 20 * d} />
        </filter>
        <linearGradient id={`${id}-g`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={`rgba(${color},0.55)`} />
          <stop offset="100%" stopColor={`rgba(${color},0)`} />
        </linearGradient>
      </defs>
      <g transform={`translate(0 ${flota})`} opacity={1 - d}>
        <g filter={`url(#${id}-b)`}>
          <circle cx={x} cy={y - a * 0.8} r={a * 0.14} fill={`rgba(${color},0.55)`} />
          <path d={cuerpo} fill={`url(#${id}-g)`} />
        </g>
        <circle cx={x - a * 0.05} cy={y - a * 0.8} r={a * 0.018} fill={`rgba(${color},0.5)`} />
        <circle cx={x + a * 0.05} cy={y - a * 0.8} r={a * 0.018} fill={`rgba(${color},0.5)`} />
      </g>
      {d > 0 &&
        Array.from({ length: 60 }, (_, i) => {
          const r1 = Math.sin(i * 91.7) * 0.5 + 0.5, r2 = Math.sin(i * 37.3 + 2) * 0.5 + 0.5;
          const px = x + (r1 - 0.5) * a * 0.55 + (r2 - 0.5) * 160 * d;
          const py = y - r2 * a * 0.9 - 220 * d * (0.4 + r1);
          return <circle key={i} cx={px} cy={py} r={2 + 4 * r1} fill={`rgba(${color},${((1 - d) * 0.8).toFixed(3)})`} />;
        })}
    </Svg>
  );
};
