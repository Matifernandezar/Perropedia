// Marca del canal visible durante todo el video (arriba a la izquierda, dentro de los márgenes seguros).
import React from "react";
import { FUENTE_TEXTO } from "../marca/fuentes";
import { Insignia } from "./Insignia";
import { MARCA } from "../marca/tema";

export const MarcaDeAgua: React.FC = () => (
  <div style={{ position: "absolute", left: 44, top: 58, display: "flex", alignItems: "center", gap: 12, padding: "8px 16px 8px 10px", borderRadius: 999, background: "rgba(23,34,46,0.55)", opacity: 0.85, pointerEvents: "none" }}>
    <div style={{ scale: "0.82", transformOrigin: "0 50%" }}>
      <Insignia tamano={26} />
    </div>
    <span style={{ fontFamily: FUENTE_TEXTO, fontWeight: 800, fontSize: 26, color: "#FFF6E8", textShadow: "0 2px 6px rgba(0,0,0,0.6)" }}>{MARCA.usuario}</span>
  </div>
);
