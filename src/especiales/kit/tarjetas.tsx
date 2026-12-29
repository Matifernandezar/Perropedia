// Tarjeta numerada para videos de lista («las 4 posiciones…», «las 5 colas…»): cuadro redondeado con fondo de
// degradado + piso, lo que va adentro (`children`, coordenadas locales de la tarjeta: 0..ancho × 0..alto), insignia
// con el número arriba a la izquierda y etiqueta abajo. Pensada para grillas 2×2 en el gancho y en el cierre.
//   `desde` = entra con rebote; `oculta` 0..1 = se desenfoca y queda un «?» grande (loop abierto: «la última…»);
//   `activa` 0..1 = borde que brilla y se agranda un poco; `atenuada` 0..1 = se apaga; `check` = ✓ verde arriba a la
//   derecha (p. ej. «todas son normales»); `pulso` = latido suave (cuando se nombra).
import React from "react";
import { useCurrentFrame } from "remotion";
import { FUENTE_TEXTO } from "../../marca/fuentes";
import { CURVA, tramoK } from "./animacion";

export const TarjetaNumerada: React.FC<{
  x: number; // centro
  y: number; // centro
  ancho?: number;
  alto?: number;
  numero?: number | string;
  etiqueta?: string;
  color?: string; // acento (insignia y borde)
  fondo?: [string, string]; // degradado de arriba a abajo
  piso?: string | null; // franja de piso (null = sin piso)
  alturaPiso?: number;
  desde?: number;
  oculta?: number;
  activa?: number;
  atenuada?: number;
  check?: number; // 0..1 aparece el ✓
  pulso?: number; // 0..1 latido
  rot?: number;
  children?: React.ReactNode;
}> = ({ x, y, ancho = 450, alto = 380, numero, etiqueta, color = "#FFD25A", fondo = ["#2A3456", "#3C4A78"], piso = "rgba(0,0,0,0.22)", alturaPiso = 86, desde = 0, oculta = 0, activa = 0, atenuada = 0, check = 0, pulso = 0, rot = 0, children }) => {
  const f = useCurrentFrame();
  const e = tramoK(f, desde, desde + 12, CURVA.rebote);
  if (e <= 0.001) return null;
  const escala = (0.6 + 0.4 * e) * (1 + 0.04 * activa + 0.03 * pulso * Math.sin(f / 4));
  const tam = Math.min(ancho, alto);
  return (
    <div
      style={{
        position: "absolute",
        left: x - ancho / 2,
        top: y - alto / 2,
        width: ancho,
        height: alto,
        transform: `rotate(${rot}deg) scale(${escala})`,
        opacity: Math.min(1, e * 1.4) * (1 - 0.55 * atenuada),
        filter: atenuada > 0.01 ? `grayscale(${0.8 * atenuada})` : undefined,
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          borderRadius: 34,
          overflow: "hidden",
          background: `linear-gradient(180deg, ${fondo[0]}, ${fondo[1]})`,
          border: `6px solid ${activa > 0.05 ? color : "rgba(255,255,255,0.75)"}`,
          boxShadow: `0 18px 40px rgba(0,0,0,0.45)${activa > 0.05 ? `, 0 0 ${40 * activa}px ${color}` : ""}`,
        }}
      >
        {piso && <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: alturaPiso, background: piso }} />}
        <div style={{ position: "absolute", inset: 0, filter: oculta > 0.01 ? `blur(${(18 * oculta).toFixed(1)}px) brightness(${1 - 0.5 * oculta})` : undefined }}>{children}</div>
        {oculta > 0.01 && (
          <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", opacity: oculta, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tam * 0.55, color: "#FFFFFF", textShadow: `0 0 30px ${color}, 0 8px 20px rgba(0,0,0,0.6)` }}>?</div>
        )}
      </div>
      {numero !== undefined && (
        <div
          style={{
            position: "absolute",
            left: -18,
            top: -18,
            width: 96,
            height: 96,
            borderRadius: "50%",
            background: color,
            border: "6px solid #FFFFFF",
            boxShadow: "0 8px 20px rgba(0,0,0,0.45)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: FUENTE_TEXTO,
            fontWeight: 900,
            fontSize: 58,
            color: "#1A1A2A",
          }}
        >
          {numero}
        </div>
      )}
      {etiqueta && (
        <div style={{ position: "absolute", left: 0, right: 0, bottom: 14, display: "flex", justifyContent: "center", opacity: 1 - oculta }}>
          <div style={{ padding: "6px 20px", borderRadius: 999, background: "rgba(10,18,32,0.82)", border: `3px solid ${color}`, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 36, color: "#FFFFFF", whiteSpace: "nowrap", letterSpacing: 1 }}>{etiqueta}</div>
        </div>
      )}
      {check > 0.01 && (
        <div
          style={{
            position: "absolute",
            right: -16,
            top: -16,
            width: 84,
            height: 84,
            borderRadius: "50%",
            background: "#5BD27A",
            border: "6px solid #FFFFFF",
            boxShadow: "0 8px 20px rgba(0,0,0,0.4)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: FUENTE_TEXTO,
            fontWeight: 900,
            fontSize: 50,
            color: "#FFFFFF",
            transform: `scale(${tramoK(check, 0, 1, CURVA.rebote)})`,
          }}
        >
          ✓
        </div>
      )}
    </div>
  );
};

// Tarjeta de vidrio luminoso (pasos de un protocolo, opciones, consejos): `children` = ícono SVG o dibujo; `titulo` acepta
// \n; `activa` 0..1 la enciende, `numero` arriba a la izquierda, `check` 0..1 muestra el ✓.
export const TarjetaLuz: React.FC<{ x: number; y: number; ancho?: number; alto?: number; titulo: string; sub?: string; numero?: number | string; color?: string; desde?: number; activa?: number; check?: number; tamano?: number; children?: React.ReactNode }> = ({ x, y, ancho = 310, alto = 360, titulo, sub, numero, color = "77,230,255", desde = 0, activa = 1, check = 0, tamano = 36, children }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const e = tramoK(f, desde, desde + 14, CURVA.rebote);
  const late = 0.85 + 0.15 * Math.sin(f / 9);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: ancho, height: alto, translate: "-50% -50%", scale: String((0.7 + 0.3 * e) * (0.97 + 0.03 * activa)), opacity: Math.min(1, e * 1.4) * (0.5 + 0.5 * activa), borderRadius: 34, overflow: "visible", background: `linear-gradient(180deg, rgba(${color},${0.08 + 0.14 * activa}) 0%, rgba(8,16,30,0.86) 62%)`, border: `4px solid rgba(${color},${0.45 + 0.5 * activa})`, boxShadow: `0 18px 40px rgba(0,0,0,0.45), 0 0 ${40 * activa * late}px rgba(${color},0.5), inset 0 0 40px rgba(${color},${0.12 * activa})`, fontFamily: FUENTE_TEXTO, pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, bottom: sub ? 132 : 100, overflow: "hidden", borderRadius: "30px 30px 0 0" }}>{children}</div>
      {numero !== undefined && <div style={{ position: "absolute", left: -14, top: -18, width: 62, height: 62, borderRadius: 31, background: `rgb(${color})`, color: "#07121F", fontWeight: 900, fontSize: 40, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 8px 20px rgba(0,0,0,0.4)" }}>{numero}</div>}
      <div style={{ position: "absolute", left: 10, right: 10, bottom: 14, textAlign: "center", whiteSpace: "pre-line" }}>
        <div style={{ fontWeight: 900, fontSize: tamano, lineHeight: 1.04, color: "#F4F7FB", letterSpacing: 0.5 }}>{titulo}</div>
        {sub && <div style={{ marginTop: 6, fontWeight: 800, fontSize: tamano * 0.72, lineHeight: 1.1, color: `rgb(${color})` }}>{sub}</div>}
      </div>
      {check > 0.01 && <div style={{ position: "absolute", right: -14, top: -18, width: 62, height: 62, borderRadius: 31, background: "#0B1B2B", border: `4px solid rgb(${color})`, color: `rgb(${color})`, fontWeight: 900, fontSize: 40, display: "flex", alignItems: "center", justifyContent: "center", scale: String(Math.min(1.15, check * 1.15)) }}>✓</div>}
    </div>
  );
};

// Conector entre tarjetas: línea de luz con punta de flecha y destellos que avanzan (`avance` 0..1).
export const ConectorLuz: React.FC<{ de: [number, number]; a: [number, number]; avance?: number; color?: string }> = ({ de, a, avance = 1, color = "77,230,255" }) => {
  const f = useCurrentFrame();
  if (avance <= 0.01) return null;
  const p: [number, number] = [de[0] + (a[0] - de[0]) * avance, de[1] + (a[1] - de[1]) * avance];
  const ang = (Math.atan2(a[1] - de[1], a[0] - de[0]) * 180) / Math.PI;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
      <line x1={de[0]} y1={de[1]} x2={p[0]} y2={p[1]} stroke={`rgba(${color},0.35)`} strokeWidth={14} strokeLinecap="round" />
      <line x1={de[0]} y1={de[1]} x2={p[0]} y2={p[1]} stroke="rgba(235,253,255,0.95)" strokeWidth={5} strokeDasharray="12 9" strokeDashoffset={-f * 1.4} strokeLinecap="round" />
      <path transform={`translate(${p[0]} ${p[1]}) rotate(${ang})`} d="M -4 -15 L 18 0 L -4 15 Z" fill={`rgb(${color})`} />
    </svg>
  );
};
