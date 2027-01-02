import React, { useMemo } from "react";
import type { Caption } from "@remotion/captions";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../marca/tema";
import type { FrasesDestacadas } from "../video/tipos";
import { FUENTE_TEXTO } from "../marca/fuentes";

export type PaginaSubtitulo = {
  desdeMs: number;
  hastaMs: number;
  palabras: { texto: string; desdeMs: number; hastaMs: number }[];
};

const MAX_CARACTERES = 24;
const MAX_PALABRAS = 5;
const PAUSA_CORTE_MS = 550;
const RETENCION_MS = 350;

// Agrupa palabras en páginas cortas (1–2 líneas) y corta en puntuación o pausas.
export const paginarSubtitulos = (subs: Caption[], maxCaracteres = MAX_CARACTERES, maxPalabras = MAX_PALABRAS): PaginaSubtitulo[] => {
  const paginas: PaginaSubtitulo[] = [];
  let actual: PaginaSubtitulo | null = null;
  let largo = 0;
  subs.forEach((c, i) => {
    const texto = c.text.trim();
    if (!texto) return;
    const previo = subs[i - 1];
    const pausa = previo ? c.startMs - previo.endMs : 0;
    const lleno = actual && (largo + texto.length + 1 > maxCaracteres || actual.palabras.length >= maxPalabras);
    if (!actual || lleno || pausa > PAUSA_CORTE_MS) {
      if (actual) paginas.push(actual);
      actual = { desdeMs: c.startMs, hastaMs: c.endMs, palabras: [] };
      largo = 0;
    }
    actual.palabras.push({ texto, desdeMs: c.startMs, hastaMs: c.endMs });
    actual.hastaMs = c.endMs;
    largo += texto.length + 1;
    if (/[.!?…;:]$/.test(texto) || (/,$/.test(texto) && largo > maxCaracteres * 0.5)) {
      paginas.push(actual);
      actual = null;
    }
  });
  if (actual) paginas.push(actual);
  return paginas.map((p, i) => {
    const siguiente = paginas[i + 1];
    const fin = siguiente ? Math.min(siguiente.desdeMs, p.hastaMs + RETENCION_MS) : p.hastaMs + RETENCION_MS;
    return { ...p, hastaMs: fin };
  });
};

const Pagina: React.FC<{ pagina: PaginaSubtitulo; tamano: number; anchoMax: number; banda?: boolean; colorActiva?: string; destacadas?: Map<number, string> }> = ({ pagina, tamano, anchoMax, banda, colorActiva = COLOR.lima, destacadas }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ms = pagina.desdeMs + (frame / fps) * 1000;
  const entrada = interpolate(frame, [0, 4], [0.86, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div
      style={{
        maxWidth: anchoMax,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        gap: `0 ${tamano * 0.28}px`,
        scale: String(entrada),
        fontFamily: FUENTE_TEXTO,
        fontWeight: 700,
        fontSize: tamano,
        lineHeight: 1.18,
        textAlign: "center",
        ...(banda ? { padding: `${tamano * 0.14}px ${tamano * 0.42}px`, borderRadius: tamano * 0.3, background: "rgba(6,10,20,0.62)" } : null),
      }}
    >
      {pagina.palabras.map((p, i) => {
        // Una sola palabra activa por vez: si dos se solapaban, las dos se agrandaban y se comían el espacio.
        const siguiente = pagina.palabras[i + 1];
        const activa = ms >= p.desdeMs && ms < Math.min(p.hastaMs + 60, siguiente ? siguiente.desdeMs : Infinity);
        const dicha = ms >= p.desdeMs;
        return (
          <span
            key={i}
            style={{
              color: destacadas?.get(p.desdeMs) ?? (activa ? colorActiva : COLOR.tinta),
              opacity: dicha ? 1 : 0.92,
              WebkitTextStroke: `${tamano * 0.16}px rgba(6,10,20,0.92)`,
              paintOrder: "stroke fill",
              textShadow: "0 6px 18px rgba(0,0,0,0.6)",
              scale: activa ? "1.06" : "1",
              display: "inline-block",
            }}
          >
            {p.texto}
          </span>
        );
      })}
    </div>
  );
};

export const Subtitulos: React.FC<{
  subtitulos: Caption[];
  centroY: number | ((ms: number) => number); // fijo o según la escena
  tamano?: number;
  anchoMax?: number;
  banda?: boolean; // banda oscura semitransparente detrás del texto (máx. 4 palabras por línea)
  colorActiva?: string; // color de la palabra que se está diciendo
  destacadas?: Map<number, string>; // inicio (ms) → color de las palabras que van siempre resaltadas (frases clave)
}> = ({
  subtitulos,
  centroY,
  tamano = 66,
  anchoMax = 880,
  banda = false,
  colorActiva,
  destacadas,
}) => {
  const { fps } = useVideoConfig();
  const paginas = useMemo(() => paginarSubtitulos(subtitulos, MAX_CARACTERES, banda ? 4 : MAX_PALABRAS), [subtitulos, banda]);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {paginas.map((p, i) => {
        const desde = Math.round((p.desdeMs / 1000) * fps);
        const dur = Math.max(1, Math.round((p.hastaMs / 1000) * fps) - desde);
        return (
          <Sequence key={i} from={desde} durationInFrames={dur} name={`Subtítulo ${i + 1}`} layout="none">
            <div
              style={{
                position: "absolute",
                left: 0,
                right: 0,
                top: typeof centroY === "number" ? centroY : centroY(p.desdeMs),
                translate: "0px -50%",
                display: "flex",
                justifyContent: "center",
              }}
            >
              <Pagina pagina={p} tamano={tamano} anchoMax={anchoMax} banda={banda} colorActiva={colorActiva} destacadas={destacadas} />
            </div>
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

// Frases clave que van siempre resaltadas (p. ej. «caja de cartón»): devuelve el inicio (ms) de cada palabra que forma
// parte de alguna de las `frases` (comparación sin tildes ni signos, palabra por palabra y en orden).
export const palabrasDestacadas = (subs: Caption[], grupos: FrasesDestacadas | FrasesDestacadas[] | undefined, normalizar: (s: string) => string): Map<number, string> => {
  const mapa = new Map<number, string>();
  const limpiar = (s: string) => normalizar(s).replace(/[^\p{L}\p{N} ]/gu, "").trim();
  const palabras = subs.map((c) => limpiar(c.text));
  for (const g of grupos ? [grupos].flat() : []) for (const frase of g.frases) {
    const partes = limpiar(frase).split(/\s+/).filter(Boolean);
    for (let i = 0; i + partes.length <= palabras.length; i++) {
      if (partes.every((w, j) => palabras[i + j] === w)) for (let j = 0; j < partes.length; j++) mapa.set(subs[i + j].startMs, g.color ?? COLOR.celeste);
    }
  }
  return mapa;
};
