// Íconos de redes (esquemas simples) y placa final de Perropedia.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Insignia } from "../../componentes/Insignia";
import { TextoDestacado } from "../../componentes/TextoDestacado";
import { COLOR, MARCA } from "../../marca/tema";
import { FUENTE_TEXTO, FUENTE_TITULO } from "../../marca/fuentes";

export type RedSocial = "facebook" | "instagram" | "youtube" | "tiktok";
export const IconoRed: React.FC<{ red: RedSocial; tam: number }> = ({ red, tam }) => (
  <svg width={tam} height={tam} viewBox="0 0 100 100" style={{ display: "block", flexShrink: 0 }}>
    {red === "facebook" ? (
      <>
        <rect x={4} y={4} width={92} height={92} rx={22} fill="#1877F2" />
        <text x={58} y={82} textAnchor="middle" fontFamily={FUENTE_TITULO} fontWeight={900} fontSize={76} fill="#FFFFFF">f</text>
      </>
    ) : red === "instagram" ? (
      <>
        <defs>
          <linearGradient id="ig-grad" x1="0" y1="1" x2="1" y2="0">
            <stop offset="0%" stopColor="#FEDA75" />
            <stop offset="35%" stopColor="#FA7E1E" />
            <stop offset="65%" stopColor="#D62976" />
            <stop offset="100%" stopColor="#4F5BD5" />
          </linearGradient>
        </defs>
        <rect x={4} y={4} width={92} height={92} rx={24} fill="url(#ig-grad)" />
        <rect x={22} y={22} width={56} height={56} rx={17} fill="none" stroke="#FFFFFF" strokeWidth={8} />
        <circle cx={50} cy={50} r={13} fill="none" stroke="#FFFFFF" strokeWidth={8} />
        <circle cx={67} cy={33} r={4.5} fill="#FFFFFF" />
      </>
    ) : red === "tiktok" ? (
      <>
        <rect x={4} y={4} width={92} height={92} rx={24} fill="#111111" />
        {[
          ["#25F4EE", -3, -3],
          ["#FE2C55", 3, 3],
          ["#FFFFFF", 0, 0],
        ].map(([c, dx, dy]) => (
          <path key={c as string} transform={`translate(${dx} ${dy})`} d="M 54 22 L 54 62 A 12 12 0 1 1 42 50 L 42 40 A 22 22 0 1 0 64 62 L 64 40 Q 72 46 80 46 L 80 36 Q 66 34 64 22 Z" fill={c as string} />
        ))}
      </>
    ) : (
      <>
        <rect x={4} y={18} width={92} height={64} rx={20} fill="#FF0000" />
        <path d="M 41 35 L 66 50 L 41 65 Z" fill="#FFFFFF" />
      </>
    )}
  </svg>
);

// Placa final (4 a 6 s): logo, lema, pregunta votable, llamado a comentar y usuario de cada red (config/canal.json → redes).
// `titulo` con *palabra destacada*; `fondo` 0..1 = cuánto tapa la escena de atrás, que puede seguir viva detrás;
// `aviso` = texto veterinario (obligatorio en temas de salud); `children` va encima (p. ej. un clip del perro abajo).
export const PlacaFinal: React.FC<{
  titulo?: string;
  tamanoTitulo?: number;
  bajada?: string;
  aviso?: string;
  redes?: RedSocial[];
  fondo?: number;
  desde?: number;
  arriba?: number;
  children?: React.ReactNode;
}> = ({ titulo, tamanoTitulo = 66, bajada, aviso, redes = MARCA.redes.map((r) => r.red), fondo = 0.88, desde = 0, arriba = 210, children }) => {
  const f = useCurrentFrame() - desde;
  if (f < 0) return null;
  const e = (d: number, dur = 10) => Math.min(1, Math.max(0, (f - d) / dur));
  const pop = (d: number) => {
    const u = e(d, 12);
    return 0.6 + 0.4 * u + 0.16 * Math.sin(Math.PI * u);
  };
  return (
    <AbsoluteFill style={{ opacity: e(0, 8) }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 28%, rgba(44,66,86,${fondo}) 0%, rgba(23,34,46,${Math.min(1, fondo + 0.08)}) 72%)` }} />
      <div style={{ position: "absolute", left: 80, right: 80, top: arriba, display: "flex", flexDirection: "column", alignItems: "center", gap: 24 }}>
        <div style={{ scale: String(pop(0)) }}>
          <Insignia tamano={68} />
        </div>
        <div style={{ fontFamily: FUENTE_TEXTO, fontWeight: 700, fontStyle: "italic", fontSize: 34, lineHeight: 1.25, color: COLOR.tintaSuave, textAlign: "center", opacity: e(6) }}>{MARCA.lema}</div>
        {titulo ? (
          <div style={{ marginTop: 40, marginBottom: 22, opacity: e(10) }}>
            <TextoDestacado texto={titulo} tamano={tamanoTitulo} acento="lima" anchoMax={900} />
          </div>
        ) : null}
        {bajada ? (
          <div style={{ fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 42, color: COLOR.tintaOscura, background: COLOR.lima, padding: "12px 32px", borderRadius: 999, opacity: e(16), scale: String(pop(16)) }}>{bajada}</div>
        ) : null}
        <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-start", gap: 22, marginTop: 34 }}>
          {MARCA.redes
            .filter((r) => redes.includes(r.red))
            .map((r, i) => (
              <div key={r.red} style={{ display: "flex", alignItems: "center", gap: 24, opacity: e(22 + i * 5), scale: String(pop(22 + i * 5)), transformOrigin: "0 50%" }}>
                <IconoRed red={r.red} tam={92} />
                <span style={{ fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 52, color: COLOR.tinta }}>{r.usuario}</span>
              </div>
            ))}
        </div>
        {aviso ? <div style={{ marginTop: 26, maxWidth: 860, fontFamily: FUENTE_TEXTO, fontWeight: 600, fontSize: 34, lineHeight: 1.3, color: COLOR.tintaSuave, textAlign: "center", opacity: e(30) }}>{aviso}</div> : null}
      </div>
      {children}
    </AbsoluteFill>
  );
};
