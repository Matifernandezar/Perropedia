// Música de fondo continua para todo el video (opción `musica` de video.json): un archivo de `recursos/sfx/<archivo>.wav`
// en bucle por debajo de la voz, con fundido de entrada y de salida, volumen por escena (sube y baja suave entre escenas)
// y `silencios` cortos anclados a una palabra de la narración (p. ej. «frena en seco» → 0,3 s sin música).
import React from "react";
import { Audio } from "@remotion/media";
import { staticFile, useVideoConfig } from "remotion";
import type { Caption } from "@remotion/captions";
import { normalizar } from "./texto";
import type { Escena, MusicaVideo } from "./tipos";

const suave = (u: number) => {
  const x = Math.min(1, Math.max(0, u));
  return x * x * (3 - 2 * x);
};

export const MusicaFondo: React.FC<{
  musica: MusicaVideo;
  escenas: Escena[];
  tramos: { desde: number; duracion: number }[];
  subtitulos: Caption[];
  total: number;
}> = ({ musica, escenas, tramos, subtitulos, total }) => {
  const { fps } = useVideoConfig();
  const base = musica.volumen ?? 0.08;
  const rampa = Math.round((musica.rampaSeg ?? 1) * fps);
  const entrada = Math.max(1, Math.round((musica.entradaSeg ?? 0.6) * fps));
  const salida = Math.max(1, Math.round((musica.salidaSeg ?? 2.5) * fps));
  const factores = escenas.map((e) => musica.porEscena?.[e.id] ?? 1);
  // silencios: al final de la primera palabra que coincide (después de `desdeSeg`, si se da)
  const silencios = (musica.silencios ?? [])
    .map((s) => {
      const objetivo = normalizar(s.palabra);
      const c = subtitulos.find((w) => normalizar(w.text).includes(objetivo) && w.startMs / 1000 >= (s.desdeSeg ?? 0));
      if (!c) return null;
      return { en: Math.round((c.endMs / 1000) * fps), dur: Math.max(2, Math.round((s.duracionSeg ?? 0.3) * fps)) };
    })
    .filter((s): s is { en: number; dur: number } => s !== null);

  const factorEn = (f: number) => {
    // volumen de la escena, mezclado con la siguiente en la `rampa` previa al cambio
    let i = tramos.findIndex((t) => f >= t.desde && f < t.desde + t.duracion);
    if (i < 0) i = f < 0 ? 0 : tramos.length - 1;
    const t = tramos[i];
    const fin = t.desde + t.duracion;
    const sig = factores[Math.min(i + 1, factores.length - 1)];
    return factores[i] + (sig - factores[i]) * suave((f - (fin - rampa)) / Math.max(1, rampa));
  };
  const volumen = (f: number) => {
    let v = base * factorEn(f) * suave(f / entrada) * suave((total - f) / salida);
    for (const s of silencios) {
      const baja = suave((f - (s.en - 3)) / 3) * (1 - suave((f - (s.en + s.dur)) / 8));
      v *= 1 - baja;
    }
    return Math.max(0, v);
  };

  return <Audio src={staticFile(`sfx/${musica.archivo}.wav`)} loop loopVolumeCurveBehavior="extend" volume={volumen} />;
};
