import React from "react";
import { COLOR, MARCA } from "../marca/tema";
import { FUENTE_TITULO, FUENTE_TEXTO } from "../marca/fuentes";

// Logo del canal: píldora ámbar → dorada con una cabeza de perro de orejas caídas.
export const Insignia: React.FC<{ tamano?: number; conUsuario?: boolean }> = ({ tamano = 40, conUsuario = false }) => {
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: tamano * 0.25 }}>
      <div
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: tamano * 0.35,
          padding: `${tamano * 0.28}px ${tamano * 0.7}px ${tamano * 0.28}px ${tamano * 0.4}px`,
          borderRadius: tamano,
          background: `linear-gradient(90deg, ${COLOR.lima} 0%, ${COLOR.ambar} 100%)`,
          boxShadow: "0 10px 30px rgba(0,0,0,0.4)",
        }}
      >
        <svg width={tamano * 1.05} height={tamano * 1.05} viewBox="0 0 40 40">
          <circle cx={20} cy={20} r={18} fill={COLOR.tintaOscura} />
          {/* cabeza y hocico */}
          <path d="M 12 15 Q 13 8.5 20 8.5 Q 27 8.5 28 15 L 28.4 22 Q 28 31.5 20 31.5 Q 12 31.5 11.6 22 Z" fill={COLOR.ambar} />
          {/* orejas caídas */}
          <path d="M 14.5 9.2 Q 8.4 8.2 6.6 14.5 Q 5.2 20.6 7.8 24.6 Q 11.4 25.4 12.6 20 Q 13 14 14.5 9.2 Z" fill={COLOR.lima} />
          <path d="M 25.5 9.2 Q 31.6 8.2 33.4 14.5 Q 34.8 20.6 32.2 24.6 Q 28.6 25.4 27.4 20 Q 27 14 25.5 9.2 Z" fill={COLOR.lima} />
          <ellipse cx={20} cy={26} rx={5.6} ry={4.6} fill={COLOR.tinta} />
          <circle cx={16.4} cy={18.6} r={1.7} fill={COLOR.tintaOscura} />
          <circle cx={23.6} cy={18.6} r={1.7} fill={COLOR.tintaOscura} />
          <path d="M 17.4 23.2 Q 20 21.8 22.6 23.2 Q 22.2 25.8 20 26 Q 17.8 25.8 17.4 23.2 Z" fill={COLOR.tintaOscura} />
          <path d="M 20 26 L 20 27.6 M 17.4 28 Q 18.8 29.2 20 27.6 Q 21.2 29.2 22.6 28" stroke={COLOR.tintaOscura} strokeWidth={0.9} fill="none" strokeLinecap="round" />
        </svg>
        <span
          style={{
            fontFamily: FUENTE_TITULO,
            fontWeight: 900,
            fontSize: tamano,
            lineHeight: 1,
            letterSpacing: "0.02em",
            color: COLOR.tintaOscura,
            whiteSpace: "nowrap",
          }}
        >
          {MARCA.nombre.toLocaleUpperCase("es")}
        </span>
      </div>
      {conUsuario && MARCA.usuario ? (
        <span style={{ fontFamily: FUENTE_TEXTO, fontWeight: 600, fontSize: tamano * 0.6, color: COLOR.tintaSuave }}>{MARCA.usuario}</span>
      ) : null}
    </div>
  );
};
