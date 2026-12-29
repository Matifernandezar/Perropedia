// Señalética y composición genéricas (episodio 5 de Gatopedia, reutilizables):
// Pildora (cartel redondeado), CartelAlerta (triángulo amarillo «!» que late), Corazones (corazoncitos que suben),
// PantallaDividida (dos paneles arriba/abajo o izquierda/derecha con divisor luminoso y etiquetas) y Velo (atenúa un panel).
import React from "react";
import { useCurrentFrame } from "remotion";
import { FUENTE_TEXTO } from "../../marca/fuentes";
import { CURVA, ruido, tramoK } from "./animacion";

type P2 = [number, number];

// Cartel tipo píldora (texto en negrita, borde de color y brillo).
export const Pildora: React.FC<{ texto: React.ReactNode; color: string; tamano?: number; fondo?: string; tinta?: string }> = ({ texto, color, tamano = 64, fondo = "rgba(10,18,32,0.94)", tinta = "#F4F7FB" }) => (
  <div style={{ padding: `${tamano * 0.22}px ${tamano * 0.55}px`, borderRadius: 999, background: fondo, border: `5px solid ${color}`, boxShadow: `0 14px 34px rgba(0,0,0,0.5), 0 0 30px ${color}55`, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamano, color: tinta, whiteSpace: "nowrap", letterSpacing: 1 }}>{texto}</div>
);

// Cartel de alerta: triángulo amarillo con «!» que late y texto al lado. `x, y` = centro; `desde` = frame en que entra.
export const CartelAlerta: React.FC<{ x: number; y: number; desde: number; hasta?: number; texto: string; sub?: string; color?: string; tamano?: number }> = ({ x, y, desde, hasta, texto, sub, color = "#FFC53D", tamano = 54 }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const e = tramoK(f, desde, desde + 12, CURVA.rebote);
  const sale = hasta === undefined ? 1 : 1 - tramoK(f, hasta, hasta + 8, CURVA.sale);
  const late = 1 + 0.06 * Math.max(0, Math.sin((f - desde) / 4));
  const t = tamano * 1.9;
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: Math.min(1, e * 1.4) * sale, scale: String(0.6 + 0.4 * e) }}>
      <div style={{ display: "flex", alignItems: "center", gap: tamano * 0.35, padding: `${tamano * 0.25}px ${tamano * 0.5}px ${tamano * 0.25}px ${tamano * 0.3}px`, borderRadius: tamano * 0.5, background: "rgba(20,16,4,0.94)", border: `5px solid ${color}`, boxShadow: `0 16px 40px rgba(0,0,0,0.5), 0 0 ${40 * late}px ${color}88` }}>
        <svg width={t} height={t} viewBox="-50 -50 100 100" style={{ scale: String(late), flexShrink: 0 }}>
          <path d="M 0 -42 L 46 38 L -46 38 Z" fill={color} stroke="#3A2A00" strokeWidth={6} strokeLinejoin="round" />
          <rect x={-5} y={-18} width={10} height={34} rx={5} fill="#2A1E00" />
          <circle cx={0} cy={27} r={6} fill="#2A1E00" />
        </svg>
        <div>
          <div style={{ fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamano, color, lineHeight: 1.05, whiteSpace: "nowrap" }}>{texto}</div>
          {sub && <div style={{ fontFamily: FUENTE_TEXTO, fontWeight: 700, fontSize: tamano * 0.5, color: "#F4F7FB", marginTop: 4, whiteSpace: "nowrap" }}>{sub}</div>}
        </div>
      </div>
    </div>
  );
};

// Corazoncitos que nacen en `origen` y suben ondulando (cariño, ronroneo feliz). `fuerza` 0..1 apaga o prende.
export const Corazones: React.FC<{ origen: P2; desde?: number; fuerza?: number; cada?: number; vida?: number; color?: string; tam?: number; ancho?: number; alto?: number; semilla?: number }> = ({ origen, desde = 0, fuerza = 1, cada = 14, vida = 60, color = "#FF6F91", tam = 34, ancho = 90, alto = 260, semilla = 1 }) => {
  const f = useCurrentFrame();
  if (f < desde || fuerza <= 0.01) return null;
  const items: React.ReactNode[] = [];
  const n0 = Math.max(0, Math.floor((f - desde - vida) / cada));
  for (let n = n0; n * cada <= f - desde; n++) {
    const t = (f - desde - n * cada) / vida;
    if (t < 0 || t > 1) continue;
    const dx = ruido(n * 7.3, semilla, 1) * ancho * 0.6 + Math.sin(t * 6 + n) * 18;
    const s = tam * (0.6 + 0.5 * Math.sin(Math.min(1, t * 3) * Math.PI * 0.5)) * (0.8 + 0.3 * ((n * 37) % 5) / 5);
    const o = Math.min(1, t * 6) * (1 - t) * fuerza;
    items.push(
      <path key={n} transform={`translate(${origen[0] + dx} ${origen[1] - t * alto}) scale(${s / 30}) rotate(${Math.sin(t * 5 + n) * 14})`} d="M 0 10 C -22 -6 -14 -26 0 -14 C 14 -26 22 -6 0 10 Z" fill={color} opacity={o} />,
    );
  }
  return <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>{items}</svg>;
};

// Velo que atenúa o tiñe un panel (p. ej., el panel que todavía no «habla»).
export const Velo: React.FC<{ fuerza: number; color?: string }> = ({ fuerza, color = "8,12,24" }) =>
  fuerza <= 0.001 ? null : <div style={{ position: "absolute", inset: 0, background: `rgba(${color},${fuerza})`, pointerEvents: "none" }} />;

// Pantalla dividida en dos paneles de 1080×1920 recortados. Cada panel recibe una escena completa (1080×1920) que se
// corre con `desplazar*` para encuadrar lo importante. `corte` = dónde está el divisor (px) y `entra` 0..1 lo anima
// (0 = el panel A ocupa todo). `etiquetaA/B` aparecen pegadas al divisor.
export const PantallaDividida: React.FC<{
  a: React.ReactNode;
  b: React.ReactNode;
  orientacion?: "vertical" | "horizontal"; // vertical = arriba/abajo
  corte?: number;
  entra?: number;
  desplazarA?: P2;
  desplazarB?: P2;
  colorA?: string;
  colorB?: string;
  etiquetaA?: React.ReactNode;
  etiquetaB?: React.ReactNode;
  grosor?: number;
}> = ({ a, b, orientacion = "vertical", corte, entra = 1, desplazarA = [0, 0], desplazarB = [0, 0], colorA = "#B6F23E", colorB = "#FFC53D", etiquetaA, etiquetaB, grosor = 10 }) => {
  const vert = orientacion === "vertical";
  const total = vert ? 1920 : 1080;
  const c0 = corte ?? total / 2;
  const c = total + (c0 - total) * entra; // con entra = 0 el divisor está fuera de cuadro
  const panelA: React.CSSProperties = vert ? { left: 0, top: 0, width: 1080, height: c } : { left: 0, top: 0, width: c, height: 1920 };
  const panelB: React.CSSProperties = vert ? { left: 0, top: c, width: 1080, height: total - c } : { left: c, top: 0, width: total - c, height: 1920 };
  const offB: P2 = vert ? [desplazarB[0], desplazarB[1] + (1 - entra) * 300] : [desplazarB[0] + (1 - entra) * 300, desplazarB[1]];
  return (
    <>
      <div style={{ position: "absolute", overflow: "hidden", ...panelA }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, translate: `${desplazarA[0]}px ${desplazarA[1]}px` }}>{a}</div>
      </div>
      {entra > 0.001 && (
        <div style={{ position: "absolute", overflow: "hidden", ...panelB }}>
          <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, translate: `${offB[0] - (vert ? 0 : c)}px ${offB[1] - (vert ? c : 0)}px` }}>{b}</div>
        </div>
      )}
      {entra > 0.001 && (
        <div style={{ position: "absolute", ...(vert ? { left: 0, width: 1080, top: c - grosor / 2, height: grosor } : { top: 0, height: 1920, left: c - grosor / 2, width: grosor }), background: `linear-gradient(${vert ? "90deg" : "180deg"}, ${colorA}, #FFFFFF, ${colorB})`, boxShadow: "0 0 30px rgba(255,255,255,0.6)" }} />
      )}
      {etiquetaA && entra > 0.3 && <div style={{ position: "absolute", ...(vert ? { left: 40, top: c - 24, translate: "0 -100%" } : { left: c - 24, top: 260, translate: "-100% 0" }) }}>{etiquetaA}</div>}
      {etiquetaB && entra > 0.3 && <div style={{ position: "absolute", ...(vert ? { left: 40, top: c + 24 } : { left: c + 24, top: 260 }) }}>{etiquetaB}</div>}
    </>
  );
};
