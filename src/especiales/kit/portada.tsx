// Portada (miniatura vertical 1080×1920) de un Short: arte de fondo + título gigante con una palabra destacada,
// bajada, chip de serie, insignia «PARTE N» y marca del canal. Sin subtítulos ni animación: se renderiza con `remotion still`.
import React from "react";
import { AbsoluteFill } from "remotion";
import { FUENTE_TEXTO, FUENTE_TITULO } from "../../marca/fuentes";
import { MarcaDeAgua } from "../../componentes/MarcaDeAgua";

// Contorno grueso con sombras (funciona en cualquier navegador, a diferencia de paint-order en HTML).
const contorno = (grosor: number, color = "#0A1220") => {
  const capas: string[] = [];
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2;
    capas.push(`${(Math.cos(a) * grosor).toFixed(1)}px ${(Math.sin(a) * grosor).toFixed(1)}px 0 ${color}`);
  }
  return capas;
};

// "NOS DIO *VUELTA*" → renglones (separados por \n) con segmentos normales y destacados.
const partirTitulo = (texto: string) =>
  texto.split("\n").map((renglon) =>
    renglon
      .split(/(\*[^*]+\*)/)
      .filter(Boolean)
      .map((s) => (s.startsWith("*") ? { t: s.slice(1, -1), d: true } : { t: s, d: false })),
  );

export const PortadaShort: React.FC<{
  fondo: React.ReactNode; // arte de pantalla completa
  titulo: string; // * marca la palabra destacada; \n corta el renglón
  bajada?: string; // frase corta debajo del título
  serie?: string; // chip arriba del título (nombre de la serie)
  parte?: string; // insignia girada («PARTE 1»)
  chip?: string; // dato corto abajo («HACE 10.000 AÑOS»)
  acento?: string; // color de la palabra destacada y de los bordes
  tamano?: number; // alto de letra del título
  top?: number; // dónde empieza el bloque del título
  chipY?: number;
  marca?: boolean; // marca de agua del canal
  velo?: number; // cuánto se oscurece detrás del título (1 = normal; menos si el fondo ya es oscuro)
  children?: React.ReactNode; // encima del fondo, debajo de los textos
}> = ({ fondo, titulo, bajada, serie, parte, chip, acento = "#FFC53D", tamano = 150, top = 200, chipY = 1420, marca = true, velo = 1, children }) => {
  const renglones = partirTitulo(titulo);
  const sombraBase = [...contorno(Math.max(4, tamano * 0.045)), `0 ${tamano * 0.08}px ${tamano * 0.12}px rgba(0,0,0,0.65)`];
  return (
    <AbsoluteFill style={{ background: "#0B1026", overflow: "hidden" }}>
      {fondo}
      {children}
      {/* velo arriba para que el título se lea sobre cualquier fondo, y viñeta abajo */}
      <AbsoluteFill style={{ opacity: velo, background: `linear-gradient(180deg, rgba(8,12,26,0.82) 0%, rgba(8,12,26,0.5) ${((top + tamano * (renglones.length + 1.2)) / 1920) * 100}%, rgba(8,12,26,0) ${((top + tamano * (renglones.length + 2.4)) / 1920) * 100}%)` }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 70% at 50% 55%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.5) 100%)" }} />
      <div style={{ position: "absolute", left: 50, right: 50, top, display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
        {serie && (
          <div style={{ padding: "8px 24px", borderRadius: 999, background: "rgba(10,14,28,0.78)", border: `3px solid ${acento}`, fontFamily: FUENTE_TEXTO, fontWeight: 800, fontSize: 30, letterSpacing: 3, color: acento, whiteSpace: "nowrap", textShadow: "0 2px 6px rgba(0,0,0,0.6)" }}>{serie}</div>
        )}
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", lineHeight: 0.98 }}>
          {renglones.map((segs, i) => (
            <div key={i} style={{ whiteSpace: "nowrap", fontFamily: FUENTE_TITULO, fontWeight: 900, fontSize: tamano, letterSpacing: -2, textAlign: "center" }}>
              {segs.map((s, j) => (
                <span key={j} style={{ color: s.d ? acento : "#F7F9FC", textShadow: (s.d ? [...sombraBase, `0 0 ${tamano * 0.35}px ${acento}99`] : sombraBase).join(", ") }}>
                  {s.t}
                </span>
              ))}
            </div>
          ))}
        </div>
        {bajada && (
          <div style={{ marginTop: 6, padding: "12px 30px", borderRadius: 24, background: "rgba(10,14,28,0.82)", border: `3px solid ${acento}AA`, fontFamily: FUENTE_TEXTO, fontWeight: 800, fontSize: 46, color: "#F4F7FB", whiteSpace: "nowrap", boxShadow: "0 10px 30px rgba(0,0,0,0.45)" }}>{bajada}</div>
        )}
      </div>
      {parte && (
        <div style={{ position: "absolute", right: 46, top: top - 96, rotate: "8deg", padding: "10px 26px", borderRadius: 18, background: acento, color: "#0A1220", fontFamily: FUENTE_TITULO, fontWeight: 900, fontSize: 44, letterSpacing: 1, whiteSpace: "nowrap", boxShadow: "0 10px 26px rgba(0,0,0,0.5), inset 0 -5px 0 rgba(0,0,0,0.18)" }}>{parte}</div>
      )}
      {chip && (
        <div style={{ position: "absolute", left: 0, right: 0, top: chipY, display: "flex", justifyContent: "center" }}>
          <div style={{ padding: "12px 30px", borderRadius: 999, background: "linear-gradient(180deg, rgba(40,26,8,0.95), rgba(20,12,4,0.95))", border: `4px solid ${acento}`, boxShadow: `0 0 36px ${acento}77`, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 44, color: acento, whiteSpace: "nowrap", letterSpacing: 1 }}>{chip}</div>
        </div>
      )}
      {marca && <MarcaDeAgua />}
    </AbsoluteFill>
  );
};
