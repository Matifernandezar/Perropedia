// Rótulos y señalética de la estética LUMINOSA (para no reescribirlos en cada video):
// - `Tinta` (palabra de color dentro de un rótulo), `ChipLuz` (píldora que entra con pop y estallido), `LienzoSvg` (svg de pantalla),
//   `FondoMixto` (bokeh que pasa de cálido a frío sin cortes con `fresco` 0..1), `VeloColor` (tinte radial que se suma).
// - `CalloutLuz`: punto que late sobre el cuerpo → línea fina → píldora numerada (señales, síntomas, partes).
// - `PasosLuz`: fila de pasos «1 · 2 · 3» que se encienden y se tildan (protocolos).
// - `BuscadorTexto`: buscador genérico sin marca donde se escribe una consulta (y se tacha con `tacha`).
// - `CuentaRegresiva`: aro fino que se vacía con segundos. `MarcadorGuardado`: ícono de guardar que se enciende con un «clic».
// - `IconoCompartir`: avión de papel de línea fina. `RelojVuelta`: reloj cuya aguja recorre 0..1 vueltas (1 HORA, semanas).
// - `LineaHoras`: línea de tiempo horizontal con hitos (12 h · 24 h · 72 h) que se llena.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { FUENTE_TEXTO } from "../../marca/fuentes";
import { CURVA, lerp, limitar, tramoK } from "./animacion";
import { Aparecer } from "./efectos";
import { FondoBokeh } from "./luminoso";
import { Pildora } from "./senales";

type P2 = [number, number];

export const Tinta: React.FC<{ c: string; children: React.ReactNode }> = ({ c, children }) => <span style={{ color: c }}>{children}</span>;

export const ChipLuz: React.FC<{ texto: React.ReactNode; x?: number; y: number; desde: number; hasta?: number; color: string; tamano?: number }> = ({ texto, x = 540, y, desde, hasta, color, tamano = 46 }) => (
  <Aparecer desde={desde} hasta={hasta} x={x} y={y} tipo="pop" estallido={color}>
    <Pildora texto={texto} color={color} tamano={tamano} />
  </Aparecer>
);

export const LienzoSvg: React.FC<{ children: React.ReactNode; o?: number; style?: React.CSSProperties }> = ({ children, o = 1, style }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: o, ...style }}>
    {children}
  </svg>
);

export const FondoMixto: React.FC<{ fresco: number; intensidad?: number; semilla?: string }> = ({ fresco, intensidad = 0.9, semilla = "fresco" }) => (
  <AbsoluteFill>
    <FondoBokeh tono="calido" intensidad={intensidad} />
    <AbsoluteFill style={{ opacity: limitar(fresco) }}>
      <FondoBokeh tono="frio" intensidad={intensidad} semilla={semilla} />
    </AbsoluteFill>
  </AbsoluteFill>
);

export const VeloColor: React.FC<{ color?: string; fuerza: number; centro?: P2; radio?: number }> = ({ color = "255,70,30", fuerza, centro = [540, 900], radio = 82 }) =>
  fuerza > 0.01 ? <AbsoluteFill style={{ background: `radial-gradient(circle 1500px at ${centro[0]}px ${centro[1]}px, rgba(${color},${(0.34 * fuerza).toFixed(3)}) 0%, rgba(${color},${(0.13 * fuerza).toFixed(3)}) ${(radio * 0.52).toFixed(0)}%, rgba(${color},0) ${radio}%)`, mixBlendMode: "screen", pointerEvents: "none" }} /> : null;

// Borde de pantalla que late (alarma): `fuerza` 0..1.
export const BordeAlarma: React.FC<{ fuerza: number; color?: string; periodo?: number }> = ({ fuerza, color = "255,60,40", periodo = 26 }) => {
  const f = useCurrentFrame();
  const l = fuerza * (0.55 + 0.45 * Math.sin((f / periodo) * Math.PI * 2));
  return fuerza > 0.01 ? <AbsoluteFill style={{ boxShadow: `inset 0 0 ${120 + 60 * l}px rgba(${color},${(0.75 * l + 0.1 * fuerza).toFixed(3)})`, pointerEvents: "none" }} /> : null;
};

export const CalloutLuz: React.FC<{ de: P2; a: P2; texto: React.ReactNode; numero?: number | string; color?: string; desde: number; hasta?: number; tamano?: number; activa?: number; punto?: boolean }> = ({ de, a, texto, numero, color = "#FF5A46", desde, hasta, tamano = 40, activa = 1, punto = true }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const sale = hasta === undefined ? 1 : 1 - tramoK(f, hasta, hasta + 8);
  if (sale <= 0.01) return null;
  const u = tramoK(f, desde, desde + 9, CURVA.entra);
  const p: P2 = [lerp(de[0], a[0], u), lerp(de[1], a[1], u)];
  const t = ((f - desde) % 28) / 28;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: sale * (0.45 + 0.55 * activa), pointerEvents: "none" }}>
      <LienzoSvg>
        <line x1={de[0]} y1={de[1]} x2={p[0]} y2={p[1]} stroke={color} strokeWidth={9} opacity={0.25} strokeLinecap="round" />
        <line x1={de[0]} y1={de[1]} x2={p[0]} y2={p[1]} stroke="#FFFFFF" strokeWidth={3.5} strokeLinecap="round" />
        {punto && (
          <>
            <circle cx={de[0]} cy={de[1]} r={10 + 34 * t} fill="none" stroke={color} strokeWidth={5 * (1 - t)} opacity={activa} />
            <circle cx={de[0]} cy={de[1]} r={11} fill={color} stroke="#FFFFFF" strokeWidth={4} />
          </>
        )}
      </LienzoSvg>
      <Aparecer desde={desde + 5} x={a[0]} y={a[1]} tipo="pop">
        <Pildora
          color={color}
          tamano={tamano}
          texto={
            numero === undefined ? (
              texto
            ) : (
              <span style={{ display: "inline-flex", alignItems: "center", gap: tamano * 0.35 }}>
                <span style={{ background: color, color: "#0A1220", borderRadius: 999, width: tamano * 1.15, height: tamano * 1.15, display: "inline-flex", alignItems: "center", justifyContent: "center", marginLeft: -tamano * 0.3, fontSize: tamano * 0.82 }}>{numero}</span>
                {texto}
              </span>
            )
          }
        />
      </Aparecer>
    </div>
  );
};

// Fila de pasos: `activo` = índice encendido (puede ser fraccionario para el encendido), `hechos` = cuántos llevan tilde.
export const PasosLuz: React.FC<{ y: number; pasos: string[]; activo: number; hechos: number; desde?: number; color?: string; tamano?: number; o?: number }> = ({ y, pasos, activo, hechos, desde = 0, color = "#4DE6FF", tamano = 31, o = 1 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: 40, right: 40, top: y, translate: "0 -50%", display: "flex", justifyContent: "center", gap: 16, opacity: o, fontFamily: FUENTE_TEXTO, pointerEvents: "none" }}>
      {pasos.map((t, i) => {
        const e = tramoK(f, desde + i * 4, desde + i * 4 + 12, CURVA.rebote);
        const a = limitar(1 - Math.abs(activo - i));
        const h = limitar(hechos - i);
        const on = Math.max(a, h * 0.7);
        return (
          <div key={i} style={{ scale: String(e * (0.96 + 0.08 * a)), opacity: 0.45 + 0.55 * on, display: "flex", alignItems: "center", gap: 10, padding: "10px 20px 10px 10px", borderRadius: 999, background: "rgba(10,18,32,0.94)", border: `4px solid ${on > 0.3 ? color : "rgba(200,220,240,0.4)"}`, boxShadow: `0 0 ${26 * a}px ${color}`, whiteSpace: "nowrap" }}>
            <span style={{ width: 46, height: 46, borderRadius: 99, background: on > 0.3 ? color : "rgba(200,220,240,0.35)", color: "#0A1220", fontWeight: 900, fontSize: 30, display: "flex", alignItems: "center", justifyContent: "center" }}>{h > 0.5 ? "✓" : i + 1}</span>
            <span style={{ fontWeight: 900, fontSize: tamano, color: "#F4F7FB", letterSpacing: 0.5 }}>{t}</span>
          </div>
        );
      })}
    </div>
  );
};

export const BuscadorTexto: React.FC<{ y: number; texto: string; desde: number; escribe?: number; tacha?: number; hasta?: number; ancho?: number; color?: string }> = ({ y, texto, desde, escribe = 40, tacha, hasta, ancho = 860, color = "#FF5A46" }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const e = tramoK(f, desde, desde + 12, CURVA.rebote);
  const sale = hasta === undefined ? 1 : 1 - tramoK(f, hasta, hasta + 8);
  const n = Math.floor(texto.length * limitar((f - desde - 6) / escribe));
  const k = tacha === undefined ? 0 : tramoK(f, tacha, tacha + 8, CURVA.entra);
  const cursor = Math.floor(f / 8) % 2 === 0 && k < 0.1;
  return (
    <div style={{ position: "absolute", left: 540 - ancho / 2, top: y - 56, width: ancho, height: 112, opacity: e * sale, scale: String(0.86 + 0.14 * e), pointerEvents: "none" }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 60, background: `rgba(246,249,253,${0.96 - 0.3 * k})`, boxShadow: "0 18px 44px rgba(0,0,0,0.55)", display: "flex", alignItems: "center", gap: 22, padding: "0 34px", fontFamily: FUENTE_TEXTO, fontWeight: 700, fontSize: 43, color: "#1C2A3C", whiteSpace: "nowrap", overflow: "hidden" }}>
        <svg width={54} height={54} viewBox="0 0 54 54" style={{ flex: "none" }}>
          <circle cx={22} cy={22} r={16} fill="none" stroke="#5A6B80" strokeWidth={6} />
          <line x1={34} y1={34} x2={49} y2={49} stroke="#5A6B80" strokeWidth={7} strokeLinecap="round" />
        </svg>
        <span>
          {texto.slice(0, n)}
          <span style={{ opacity: cursor ? 1 : 0, color: "#2C7BE5" }}>|</span>
        </span>
      </div>
      <svg width={ancho} height={112} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
        <path d={`M -10 84 Q ${ancho * 0.5} 26 ${ancho + 10} 30`} stroke={color} strokeWidth={15} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - k} opacity={k > 0 ? 1 : 0} style={{ filter: `drop-shadow(0 0 12px ${color})` }} />
      </svg>
    </div>
  );
};

export const CuentaRegresiva: React.FC<{ x: number; y: number; r?: number; desde: number; hasta: number; segundos?: number; color?: string; o?: number }> = ({ x, y, r = 78, desde, hasta, segundos = 10, color = "#FF5A46", o = 1 }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const e = tramoK(f, desde, desde + 10, CURVA.rebote);
  const u = limitar((f - desde) / Math.max(1, hasta - desde));
  const c = 2 * Math.PI * r;
  const n = Math.max(0, Math.ceil(segundos * (1 - u)));
  const late = 1 + 0.06 * Math.max(0, 1 - ((f - desde) % ((hasta - desde) / segundos)) / 5);
  return (
    <svg width={2 * r + 60} height={2 * r + 60} viewBox={`${-r - 30} ${-r - 30} ${2 * r + 60} ${2 * r + 60}`} style={{ position: "absolute", left: x - r - 30, top: y - r - 30, scale: String(e * late), opacity: o, overflow: "visible" }}>
      <circle r={r + 8} fill="rgba(10,18,32,0.9)" />
      <circle r={r} fill="none" stroke="rgba(255,255,255,0.16)" strokeWidth={9} />
      <circle r={r} fill="none" stroke={color} strokeWidth={9} strokeLinecap="round" strokeDasharray={c} strokeDashoffset={c * u} transform="rotate(-90) scale(1 -1)" style={{ filter: `drop-shadow(0 0 12px ${color})` }} />
      <text textAnchor="middle" y={r * 0.3} fontFamily={FUENTE_TEXTO} fontWeight={900} fontSize={r * 0.9} fill="#F4F7FB">{n}</text>
    </svg>
  );
};

export const MarcadorGuardado: React.FC<{ x: number; y: number; tam?: number; desde: number; enciende: number; color?: string }> = ({ x, y, tam = 170, desde, enciende, color = "#FFC53D" }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const e = tramoK(f, desde, desde + 12, CURVA.rebote);
  const k = tramoK(f, enciende, enciende + 6, CURVA.entra);
  const golpe = f >= enciende ? Math.exp(-(f - enciende) / 5) * Math.cos((f - enciende) / 2.2) : 0;
  const d = "M -34 -52 L 34 -52 Q 44 -52 44 -42 L 44 56 L 0 24 L -44 56 L -44 -42 Q -44 -52 -34 -52 Z";
  return (
    <svg width={tam * 2} height={tam * 2} viewBox="-120 -120 240 240" style={{ position: "absolute", left: x - tam, top: y - tam, overflow: "visible", scale: String(e * (1 + 0.16 * golpe)) }}>
      {[0, 1].map((i) => {
        const t = limitar((f - enciende - i * 7) / 24);
        return t > 0 && t < 1 ? <circle key={i} r={60 + 90 * t} fill="none" stroke={color} strokeWidth={6 * (1 - t)} opacity={1 - t} /> : null;
      })}
      <circle r={90} fill="rgba(10,18,32,0.9)" stroke={k > 0.5 ? color : "rgba(230,240,250,0.6)"} strokeWidth={5} style={{ filter: k > 0.1 ? `drop-shadow(0 0 ${22 * k}px ${color})` : undefined }} />
      <path d={d} fill="none" stroke="#F4F7FB" strokeWidth={7} strokeLinejoin="round" />
      <g style={{ clipPath: `inset(${(1 - k) * 100}% 0 0 0)` }}>
        <path d={d} fill={color} stroke={color} strokeWidth={7} strokeLinejoin="round" />
      </g>
    </svg>
  );
};

export const IconoCompartir: React.FC<{ tam?: number; color?: string; grosor?: number }> = ({ tam = 60, color = "#4DE6FF", grosor = 4 }) => (
  <svg width={tam} height={tam} viewBox="0 0 48 48" fill="none" stroke={color} strokeWidth={grosor} strokeLinejoin="round" strokeLinecap="round" style={{ flex: "none" }}>
    <path d="M 44 5 L 4 21 L 19 28 L 26 43 Z" />
    <path d="M 44 5 L 19 28" />
  </svg>
);

// `vueltas` = cuánto giró la aguja larga (1 = 1 HORA). `lleno` pinta el sector recorrido.
export const RelojVuelta: React.FC<{ x: number; y: number; r?: number; vueltas: number; color?: string; texto?: string; bloqueado?: number; o?: number; lleno?: boolean }> = ({ x, y, r = 80, vueltas, color = "#FF5A46", texto, bloqueado = 0, o = 1, lleno = true }) => {
  const a = vueltas * Math.PI * 2;
  const u = vueltas >= 1 && Number.isInteger(vueltas) ? 0.9999 : Math.min(0.9999, vueltas);
  const p = (ang: number, rr: number): P2 => [Math.sin(ang) * rr, -Math.cos(ang) * rr];
  const b = p(u * Math.PI * 2, r - 12);
  return (
    <svg width={2 * r + 40} height={2 * r + 40 + (texto ? 64 : 0)} viewBox={`${-r - 20} ${-r - 20} ${2 * r + 40} ${2 * r + 40 + (texto ? 64 : 0)}`} style={{ position: "absolute", left: x - r - 20, top: y - r - 20, overflow: "visible", opacity: o }}>
      <circle r={r} fill="rgba(8,16,30,0.9)" stroke={color} strokeWidth={6} style={{ filter: `drop-shadow(0 0 14px ${color})` }} />
      {lleno && u > 0.003 && <path d={`M 0 0 L 0 ${-(r - 12)} A ${r - 12} ${r - 12} 0 ${u > 0.5 ? 1 : 0} 1 ${b[0]} ${b[1]} Z`} fill={color} opacity={0.34} />}
      {Array.from({ length: 12 }, (_, i) => {
        const q = p((i / 12) * Math.PI * 2, r - 12);
        const w = p((i / 12) * Math.PI * 2, r - (i % 3 === 0 ? 27 : 20));
        return <line key={i} x1={q[0]} y1={q[1]} x2={w[0]} y2={w[1]} stroke="rgba(240,247,255,0.85)" strokeWidth={i % 3 === 0 ? 5 : 3} strokeLinecap="round" />;
      })}
      <line x1={0} y1={0} x2={p(a / 12, r * 0.46)[0]} y2={p(a / 12, r * 0.46)[1]} stroke="#F4F7FB" strokeWidth={8} strokeLinecap="round" />
      <line x1={0} y1={0} x2={p(a, r * 0.68)[0]} y2={p(a, r * 0.68)[1]} stroke={color} strokeWidth={7} strokeLinecap="round" />
      <circle r={8} fill="#F4F7FB" />
      {bloqueado > 0.01 && (
        <g opacity={bloqueado}>
          <circle r={r} fill="rgba(8,16,30,0.55)" />
          <rect x={-26} y={-8} width={52} height={42} rx={8} fill={color} />
          <path d="M -16 -8 V -22 A 16 16 0 0 1 16 -22 V -8" fill="none" stroke={color} strokeWidth={9} />
          <circle cy={10} r={6} fill="#0A1220" />
        </g>
      )}
      {texto && (
        <text y={r + 52} textAnchor="middle" fontFamily={FUENTE_TEXTO} fontWeight={900} fontSize={40} fill="#F4F7FB" stroke="rgba(8,16,30,0.9)" strokeWidth={8} paintOrder="stroke">{texto}</text>
      )}
    </svg>
  );
};

export const LineaHoras: React.FC<{ x0?: number; x1?: number; y: number; hitos: { u: number; texto: string }[]; avance: number; desde: number; color?: string; titulo?: React.ReactNode }> = ({ x0 = 150, x1 = 930, y, hitos, avance, desde, color = "#FF5A46", titulo }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const e = tramoK(f, desde, desde + 12, CURVA.entra);
  const xp = lerp(x0, x1, limitar(avance));
  return (
    <div style={{ position: "absolute", inset: 0, opacity: e, pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: x0 - 80, top: y - (titulo ? 128 : 62), width: x1 - x0 + 160, height: titulo ? 224 : 156, borderRadius: 40, background: "rgba(8,16,30,0.86)", border: `3px solid ${color}66` }} />
      {titulo && <div style={{ position: "absolute", left: x0 - 80, width: x1 - x0 + 160, top: y - 106, textAlign: "center", fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 42, color: "#F4F7FB" }}>{titulo}</div>}
      <LienzoSvg>
        <line x1={x0} y1={y} x2={x1} y2={y} stroke="rgba(230,240,250,0.3)" strokeWidth={10} strokeLinecap="round" />
        <line x1={x0} y1={y} x2={xp} y2={y} stroke={color} strokeWidth={12} strokeLinecap="round" style={{ filter: `drop-shadow(0 0 12px ${color})` }} />
        {hitos.map((h, i) => {
          const hx = lerp(x0, x1, h.u);
          const on = avance >= h.u - 0.01;
          return (
            <g key={i}>
              <circle cx={hx} cy={y} r={on ? 17 : 13} fill={on ? color : "#22304A"} stroke="#F4F7FB" strokeWidth={5} />
              <text x={hx} y={y + 66} textAnchor="middle" fontFamily={FUENTE_TEXTO} fontWeight={900} fontSize={38} fill={on ? "#FFFFFF" : "rgba(230,240,250,0.6)"}>{h.texto}</text>
            </g>
          );
        })}
        <circle cx={xp} cy={y} r={11 + 4 * Math.sin(f / 4)} fill="#FFFFFF" />
      </LienzoSvg>
    </div>
  );
};
