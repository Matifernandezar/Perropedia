// Gráficos estilo videojuego / cómic (px de pantalla 1080×1920):
// - Rayo: rayo quebrado que titila entre dos puntos (villano, caos, energía); `hasta` lo apaga.
// - Logro: cartel dorado «+100 …» que salta, brilla y flota (logro desbloqueado); `hasta` lo saca.
// - CadenaPasos: pasos en fila con flechas (A → B → C), cada uno entra en su cuadro `desde`.
// - BotonArcade: botón rojo de máquina de juegos que se hunde en los cuadros de `pulsa`; `hasta` lo saca.
import React from "react";
import { random, useCurrentFrame } from "remotion";
import { CURVA, limitar, tramoK } from "./animacion";
import { estiloEntrada } from "./efectos";

// opacidad y escala numéricas de `estiloEntrada` (pop)
const entrada = (f: number, desde: number, dur = 12) => {
  const e = estiloEntrada(f, desde, "pop", dur);
  return { opacity: Number(e.opacity ?? 1), scale: parseFloat(String(e.scale ?? 1)) };
};
import { FUENTE_TEXTO } from "../../marca/fuentes";

type P2 = [number, number];

export const Rayo: React.FC<{ a: P2; b: P2; desde: number; hasta?: number; color?: string; grosor?: number; quiebres?: number; semilla?: string }> = ({ a, b, desde, hasta = 1e9, color = "255,60,60", grosor = 12, quiebres = 7, semilla = "rayo" }) => {
  const f = useCurrentFrame();
  if (f < desde || f > hasta + 8) return null;
  const sale = f > hasta ? 1 - (f - hasta) / 8 : 1;
  const crece = tramoK(f, desde, desde + 5, CURVA.sale);
  const salto = Math.floor(f / 3); // cambia de forma cada 3 cuadros
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const largo = Math.hypot(dx, dy) || 1;
  const nx = -dy / largo, ny = dx / largo;
  const pts: P2[] = [a];
  for (let i = 1; i < quiebres; i++) {
    const u = (i / quiebres) * crece;
    const desv = (random(`${semilla}-${salto}-${i}`) - 0.5) * largo * 0.22;
    pts.push([a[0] + dx * u + nx * desv, a[1] + dy * u + ny * desv]);
  }
  pts.push([a[0] + dx * crece, a[1] + dy * crece]);
  const d = pts.map((p, i) => `${i ? "L" : "M"} ${p[0]} ${p[1]}`).join(" ");
  const tit = 0.75 + 0.25 * random(`${semilla}-t-${f}`);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: sale * tit }}>
      <path d={d} stroke={`rgba(${color},0.35)`} strokeWidth={grosor * 3} fill="none" strokeLinejoin="round" strokeLinecap="round" style={{ filter: "blur(6px)" }} />
      <path d={d} stroke={`rgb(${color})`} strokeWidth={grosor} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <path d={d} stroke="rgba(255,240,240,0.95)" strokeWidth={grosor * 0.35} fill="none" strokeLinejoin="round" strokeLinecap="round" />
    </svg>
  );
};

export const Logro: React.FC<{ x: number; y: number; desde: number; hasta?: number; puntos?: string; texto: string; color?: string; tamano?: number }> = ({ x, y, desde, hasta, puntos = "+100", texto, color = "#FFC53D", tamano = 46 }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const e = entrada(f, desde, 14);
  const sale = hasta === undefined ? 1 : 1 - tramoK(f, hasta, hasta + 8, CURVA.sale);
  if (sale <= 0) return null;
  const flota = Math.sin((f - desde) / 10) * 6;
  const brillo = limitar(((f - desde) % 40) / 40);
  return (
    <div style={{ position: "absolute", left: x, top: y + flota, translate: "-50% -50%", opacity: e.opacity * sale, scale: String(e.scale), pointerEvents: "none" }}>
      <div style={{ position: "relative", overflow: "hidden", display: "flex", alignItems: "center", gap: 18, padding: `${tamano * 0.32}px ${tamano * 0.6}px`, borderRadius: tamano * 0.45, background: `linear-gradient(180deg, #FFE38A 0%, ${color} 55%, #D98E10 100%)`, border: "5px solid #FFF3C4", boxShadow: `0 14px 36px rgba(0,0,0,0.45), 0 0 40px ${color}99`, whiteSpace: "nowrap" }}>
        <span style={{ fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamano * 1.3, color: "#3A2200", textShadow: "0 3px 0 rgba(255,255,255,0.5)" }}>{puntos}</span>
        <span style={{ fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamano, color: "#3A2200", lineHeight: 1.05 }}>{texto}</span>
        <div style={{ position: "absolute", top: -20, bottom: -20, width: 60, left: `${-20 + brillo * 140}%`, background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.75), rgba(255,255,255,0))", rotate: "18deg" }} />
      </div>
    </div>
  );
};

export type PasoCadena = { texto: string; desde: number; color?: string; icono?: string };
export const CadenaPasos: React.FC<{ pasos: PasoCadena[]; y: number; x0?: number; x1?: number; tamano?: number; alto?: number; hasta?: number }> = ({ pasos, y, x0 = 60, x1 = 1020, tamano = 32, alto = 150, hasta }) => {
  const f = useCurrentFrame();
  const n = pasos.length;
  const flecha = 46;
  const ancho = (x1 - x0 - flecha * (n - 1)) / n;
  const sale = hasta === undefined ? 1 : 1 - tramoK(f, hasta, hasta + 10, CURVA.sale);
  if (sale <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, opacity: sale, pointerEvents: "none" }}>
      {pasos.map((p, i) => {
        if (f < p.desde) return null;
        const e = entrada(f, p.desde, 12);
        const color = p.color ?? "#4DD4EC";
        const left = x0 + i * (ancho + flecha);
        return (
          <React.Fragment key={i}>
            {i > 0 && (
              <div style={{ position: "absolute", left: left - flecha + 4, top: y - 22, width: flecha - 8, height: 44, opacity: e.opacity, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 48, color: "#F4F7FB", textAlign: "center", lineHeight: "44px" }}>▶</div>
            )}
            <div style={{ position: "absolute", left, top: y - alto / 2, width: ancho, height: alto, opacity: e.opacity, scale: String(e.scale), borderRadius: 26, background: "rgba(10,18,32,0.92)", border: `4px solid ${color}`, boxShadow: `0 10px 26px rgba(0,0,0,0.45), 0 0 18px ${color}55`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 4, padding: "0 10px", boxSizing: "border-box" }}>
              {p.icono && <div style={{ fontSize: tamano * 1.3, lineHeight: 1 }}>{p.icono}</div>}
              <div style={{ fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamano, color: "#F4F7FB", textAlign: "center", lineHeight: 1.08 }}>{p.texto}</div>
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

export const BotonArcade: React.FC<{ x: number; y: number; desde: number; hasta?: number; pulsa?: number[]; escala?: number; color?: string; etiqueta?: string }> = ({ x, y, desde, hasta, pulsa = [], escala = 1, color = "#FF3B3B", etiqueta }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const sale = hasta === undefined ? 1 : 1 - tramoK(f, hasta, hasta + 8, CURVA.sale);
  if (sale <= 0) return null;
  const e0 = entrada(f, desde, 12);
  const e = { opacity: e0.opacity * sale, scale: e0.scale * (0.8 + 0.2 * sale) };
  const hund = Math.max(0, ...pulsa.map((p) => (f >= p && f < p + 10 ? 1 - Math.abs(f - p - 4) / 6 : 0)));
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: e.opacity, scale: String(e.scale * escala), pointerEvents: "none", display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
      <svg viewBox="-110 -90 220 150" width={220} height={150} style={{ overflow: "visible" }}>
        <ellipse cx={0} cy={30} rx={104} ry={34} fill="#2A2F3A" />
        <rect x={-104} y={-4} width={208} height={34} fill="#2A2F3A" />
        <ellipse cx={0} cy={-4} rx={104} ry={34} fill="#3B4252" />
        <ellipse cx={0} cy={18 - 36 + hund * 18} rx={72} ry={24} fill="#8C1414" />
        <rect x={-72} y={-18 - 36 + hund * 18} width={144} height={36 - hund * 18} fill={color} />
        <ellipse cx={0} cy={-18 - 36 + hund * 18} rx={72} ry={24} fill={color} />
        <ellipse cx={-20} cy={-26 - 36 + hund * 18} rx={30} ry={8} fill="rgba(255,255,255,0.45)" />
      </svg>
      {etiqueta && <div style={{ padding: "8px 22px", borderRadius: 999, background: "rgba(10,18,32,0.92)", border: `4px solid ${color}`, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 36, color: "#F4F7FB", whiteSpace: "nowrap" }}>{etiqueta}</div>}
    </div>
  );
};
