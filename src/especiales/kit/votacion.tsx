// Kit de series interactivas (miniserie «Las Misiones de Batcat», reutilizable para cualquier «elegí el final»):
// - InsigniaSerie: chip permanente debajo de la marca de agua («BATCAT • EP. 1»).
// - TarjetaVoto: tarjeta de opción con letra grande (A/B/C), texto, ícono y color; entra con resorte y late.
// - VotacionAB: dos tarjetas apiladas en la zona segura central con «VS» entre medio y un título arriba.
import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FUENTE_TEXTO } from "../../marca/fuentes";
import { CURVA, tramoK } from "./animacion";

export const InsigniaSerie: React.FC<{ texto: string; color?: string; x?: number; y?: number; tamano?: number; desde?: number; icono?: React.ReactNode }> = ({ texto, color = "#FFC53D", x = 44, y = 118, tamano = 26, desde = 0, icono }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < desde) return null;
  const e = spring({ frame: f - desde, fps, config: { damping: 14, stiffness: 160 } });
  return (
    <div style={{ position: "absolute", left: x, top: y, transformOrigin: "0 50%", scale: String(0.7 + 0.3 * e), opacity: Math.min(1, e * 1.4), display: "flex", alignItems: "center", gap: 10, padding: "6px 16px", borderRadius: 999, background: "rgba(10,14,28,0.72)", border: `2px solid ${color}88`, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamano, letterSpacing: 2, color, whiteSpace: "nowrap", pointerEvents: "none", textShadow: "0 2px 6px rgba(0,0,0,0.6)" }}>
      {icono}
      {texto}
    </div>
  );
};

export const TarjetaVoto: React.FC<{ letra: string; texto: string; icono?: React.ReactNode; color: string; desde: number; x: number; y: number; ancho?: number; elegida?: number; atenuada?: number }> = ({ letra, texto, icono, color, desde, x, y, ancho = 860, elegida = 0, atenuada = 0 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < desde) return null;
  const e = spring({ frame: f - desde, fps, config: { damping: 11, stiffness: 150 } });
  const late = 1 + 0.025 * Math.sin((f - desde) / 6) * Math.min(1, (f - desde) / 20);
  const s = (0.5 + 0.5 * e) * late * (1 + 0.06 * elegida);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: ancho, translate: `-50% -50%`, scale: String(s), opacity: Math.min(1, e * 1.5) * (1 - 0.6 * atenuada), display: "flex", alignItems: "center", gap: 28, padding: "26px 34px", borderRadius: 40, background: "linear-gradient(160deg, rgba(20,26,48,0.96), rgba(8,12,26,0.96))", border: `6px solid ${color}`, boxShadow: `0 18px 40px rgba(0,0,0,0.55), 0 0 ${30 + 30 * elegida}px ${color}77`, fontFamily: FUENTE_TEXTO }}>
      <div style={{ flex: "0 0 auto", width: 132, height: 132, borderRadius: 30, background: color, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 900, fontSize: 96, color: "#0A1220", boxShadow: "inset 0 -8px 0 rgba(0,0,0,0.2)" }}>{letra}</div>
      <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
        <div style={{ fontWeight: 800, fontSize: 30, letterSpacing: 3, color }}>OPCIÓN {letra}</div>
        <div style={{ fontWeight: 900, fontSize: 52, lineHeight: 1.08, color: "#F4F7FB" }}>{texto}</div>
      </div>
      {icono && <div style={{ marginLeft: "auto", fontSize: 84 }}>{icono}</div>}
    </div>
  );
};

export type OpcionVoto = { letra: string; texto: string; icono?: React.ReactNode; color: string; desde: number };

// Dos tarjetas apiladas (centro de la zona segura) con «VS» en el medio; `titulo` arriba (opcional).
export const VotacionAB: React.FC<{ a: OpcionVoto; b: OpcionVoto; titulo?: React.ReactNode; tituloDesde?: number; y?: number; separacion?: number }> = ({ a, b, titulo, tituloDesde = 0, y = 900, separacion = 330 }) => {
  const f = useCurrentFrame();
  const vs = tramoK(f, Math.max(a.desde, b.desde - 6), Math.max(a.desde, b.desde - 6) + 12, CURVA.rebote);
  const t = tramoK(f, tituloDesde, tituloDesde + 12, CURVA.rebote);
  return (
    <>
      {titulo && f >= tituloDesde && (
        <div style={{ position: "absolute", left: 540, top: y - separacion / 2 - 230, translate: "-50% -50%", scale: String(t), fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 76, color: "#FFFFFF", whiteSpace: "nowrap", textShadow: "0 6px 20px rgba(0,0,0,0.7)", WebkitTextStroke: "3px #0A1220" }}>{titulo}</div>
      )}
      <TarjetaVoto {...a} x={540} y={y - separacion / 2} />
      {vs > 0 && (
        <div style={{ position: "absolute", left: 540, top: y, translate: "-50% -50%", scale: String(vs), width: 120, height: 120, borderRadius: 999, background: "#0A1220", border: "5px solid #FFFFFF", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 52, color: "#FFFFFF", zIndex: 2 }}>VS</div>
      )}
      <TarjetaVoto {...b} x={540} y={y + separacion / 2} />
    </>
  );
};

// ---------- tarjetas lado a lado (serie «Noche de lluvia») ----------
// TarjetaVotoLado: tarjeta vertical translúcida («tarjeta nocturna») con borde dorado suave: letra arriba, ícono ilustrado
// en el medio (cualquier ReactNode, p. ej. un <svg>) y texto abajo. `elegida`/`atenuada` como TarjetaVoto.
export const TarjetaVotoLado: React.FC<{ letra: string; texto: string; icono?: React.ReactNode; color: string; desde: number; x: number; y: number; ancho?: number; alto?: number; borde?: string; elegida?: number; atenuada?: number }> = ({ letra, texto, icono, color, desde, x, y, ancho = 450, alto = 520, borde = "#E9C46A", elegida = 0, atenuada = 0 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < desde) return null;
  const e = spring({ frame: f - desde, fps, config: { damping: 12, stiffness: 140 } });
  const late = 1 + 0.02 * Math.sin((f - desde) / 7) * Math.min(1, (f - desde) / 20);
  const brillo = 0.5 + 0.5 * Math.sin((f - desde) / 10);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: ancho, height: alto, translate: "-50% -50%", scale: String((0.6 + 0.4 * e) * late * (1 + 0.05 * elegida)), opacity: Math.min(1, e * 1.5) * (1 - 0.6 * atenuada), borderRadius: 34, background: "linear-gradient(170deg, rgba(26,34,62,0.82), rgba(8,12,28,0.86))", backdropFilter: "blur(6px)", border: `4px solid ${borde}`, boxShadow: `0 20px 44px rgba(0,0,0,0.55), 0 0 ${18 + 14 * brillo + 30 * elegida}px ${borde}66, inset 0 0 30px rgba(233,196,106,0.12)`, display: "flex", flexDirection: "column", alignItems: "center", padding: "22px 22px 26px", boxSizing: "border-box", fontFamily: FUENTE_TEXTO }}>
      <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
        <div style={{ width: 84, height: 84, borderRadius: 22, background: color, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 900, fontSize: 62, color: "#0A1220", boxShadow: "inset 0 -6px 0 rgba(0,0,0,0.2)" }}>{letra}</div>
        <div style={{ fontWeight: 800, fontSize: 30, letterSpacing: 3, color }}>OPCIÓN {letra}</div>
      </div>
      <div style={{ flex: 1, width: "100%", display: "flex", alignItems: "center", justifyContent: "center" }}>{icono}</div>
      <div style={{ fontWeight: 900, fontSize: 44, lineHeight: 1.1, color: "#F4F7FB", textAlign: "center" }}>{texto}</div>
    </div>
  );
};

// Dos tarjetas lado a lado (A a la izquierda, B a la derecha) centradas en `y`.
export const VotacionLado: React.FC<{ a: OpcionVoto; b: OpcionVoto; y?: number; separacion?: number; ancho?: number; alto?: number; borde?: string }> = ({ a, b, y = 760, separacion = 500, ancho = 450, alto = 520, borde }) => (
  <>
    <TarjetaVotoLado {...a} x={540 - separacion / 2} y={y} ancho={ancho} alto={alto} borde={borde} />
    <TarjetaVotoLado {...b} x={540 + separacion / 2} y={y} ancho={ancho} alto={alto} borde={borde} />
  </>
);

// Campo para que el público proponga algo en comentarios: «¿CÓMO LO LLAMAMOS?: ______» con cursor que titila
// y `ejemplos` que se escriben y borran solos en el renglón (opcional).
export const CampoNombre: React.FC<{ titulo: string; desde: number; x?: number; y?: number; ancho?: number; ejemplos?: string[]; borde?: string; resalta?: number }> = ({ titulo, desde, x = 540, y = 330, ancho = 900, ejemplos = [], borde = "#E9C46A", resalta = 0 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < desde) return null;
  const e = spring({ frame: f - desde, fps, config: { damping: 13, stiffness: 150 } });
  const t = f - desde - 14;
  let texto = "";
  if (ejemplos.length && t > 0) {
    const ciclo = 54;
    const i = Math.floor(t / ciclo) % ejemplos.length;
    const u = t % ciclo;
    const pal = ejemplos[i];
    const n = u < 22 ? Math.floor((u / 22) * pal.length) : u < 40 ? pal.length : Math.max(0, Math.floor(pal.length * (1 - (u - 40) / 12)));
    texto = pal.slice(0, n);
  }
  const cursor = Math.floor(f / 8) % 2 === 0;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: ancho, translate: "-50% -50%", scale: String((0.7 + 0.3 * e) * (1 + 0.04 * resalta * Math.sin(f / 4))), opacity: Math.min(1, e * 1.5), padding: "18px 30px", borderRadius: 30, background: "linear-gradient(170deg, rgba(26,34,62,0.86), rgba(8,12,28,0.9))", border: `4px solid ${borde}`, boxShadow: `0 16px 40px rgba(0,0,0,0.5), 0 0 ${24 + 30 * resalta}px ${borde}66`, display: "flex", alignItems: "center", gap: 18, fontFamily: FUENTE_TEXTO, boxSizing: "border-box" }}>
      <div style={{ fontWeight: 900, fontSize: 46, color: borde, whiteSpace: "nowrap" }}>{titulo}</div>
      <div style={{ flex: 1, height: 64, borderBottom: "5px dashed rgba(244,247,251,0.75)", display: "flex", alignItems: "flex-end", paddingBottom: 4, fontWeight: 900, fontSize: 48, color: "#F4F7FB", fontStyle: "italic" }}>
        {texto}
        <span style={{ opacity: cursor ? 1 : 0, color: borde, marginLeft: 2 }}>|</span>
      </div>
    </div>
  );
};

// Tarjeta píldora de opción para comentar/votar (estética luminosa): ícono fino a la izquierda + texto, borde de luz.
// `x, y` = centro; entra con pop en `desde`; `activa` 0..1 la ilumina (cuando se nombra).
export const OpcionPildora: React.FC<{ x: number; y: number; desde: number; texto: React.ReactNode; icono?: React.ReactNode; color?: string; ancho?: number; alto?: number; activa?: number; tamano?: number }> = ({
  x,
  y,
  desde,
  texto,
  icono,
  color = "#FFC53D",
  ancho = 820,
  alto = 118,
  activa = 0,
  tamano = 44,
}) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const e = tramoK(f, desde, desde + 12, CURVA.rebote);
  const a = Math.min(1, Math.max(0, activa));
  return (
    <div style={{ position: "absolute", left: x - ancho / 2, top: y - alto / 2, width: ancho, height: alto, transform: `scale(${(0.6 + 0.4 * e) * (1 + 0.04 * a)})`, opacity: Math.min(1, e * 1.5), display: "flex", alignItems: "center", gap: 26, padding: `0 ${alto * 0.36}px`, boxSizing: "border-box", borderRadius: 999, background: "rgba(8,14,28,0.88)", border: `4px solid ${color}`, boxShadow: `0 0 ${18 + 26 * a}px ${color}${a > 0.5 ? "AA" : "55"}, 0 12px 30px rgba(0,0,0,0.5)` }}>
      {icono && (
        <svg width={alto * 0.68} height={alto * 0.68} viewBox="-44 -44 88 88" style={{ flexShrink: 0, overflow: "visible" }}>
          {icono}
        </svg>
      )}
      <div style={{ fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamano, color: "#F4F7FB", whiteSpace: "nowrap", letterSpacing: 1 }}>{texto}</div>
    </div>
  );
};
