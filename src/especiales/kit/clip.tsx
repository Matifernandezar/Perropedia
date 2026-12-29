// Clip de video real dentro de una escena animada (gancho con un video viral, testimonio, material de archivo).
// El clip va en `producciones/<id>/recursos/` y se cita por su nombre (`staticFile`). Se controla cuadro a cuadro con
// <Freeze> (no se reproduce solo): así puede ir más rápido o más lento, congelarse en un cuadro (pausa) o acercarse a un
// punto (`zoom` + `foco`, en px del clip). `fondo` llena la pantalla con una copia desenfocada (clips que no son 9:16).
import React from "react";
import { AbsoluteFill, Freeze, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";

type P2 = [number, number];

export type TiempoClip = { frames: number; desde?: number; inicio?: number; velocidad?: number; congelar?: number };

// Qué cuadro del clip se ve en el cuadro `f` de la escena (para sincronizar sonidos o efectos con lo que pasa en el clip).
export const cuadroClip = (f: number, { frames, desde = 0, inicio = 0, velocidad = 1, congelar }: TiempoClip): number => {
  if (congelar !== undefined) return Math.max(0, Math.min(frames - 1, Math.round(congelar)));
  return Math.max(0, Math.min(frames - 1, Math.floor(inicio + Math.max(0, f - desde) * velocidad)));
};

// Cuadro de la escena en que se ve el cuadro `c` del clip (inversa de `cuadroClip`).
export const enEscenaClip = (c: number, { desde = 0, inicio = 0, velocidad = 1 }: Omit<TiempoClip, "frames">): number => desde + (c - inicio) / velocidad;

// Cuadro del clip por tramos: `puntos` = [[cuadro de la escena, cuadro del clip], …] en orden; entre puntos interpola
// lineal (cámara lenta o rápida por partes: p. ej. el gatito lento mientras la voz lo describe y la cara de la mamá al
// ritmo justo para terminar en el último cuadro). Antes del primer punto y después del último queda quieto.
export const cuadroPorTramos = (f: number, puntos: P2[]): number => {
  if (!puntos.length) return 0;
  if (f <= puntos[0][0]) return Math.round(puntos[0][1]);
  for (let i = 1; i < puntos.length; i++) {
    const [e0, c0] = puntos[i - 1];
    const [e1, c1] = puntos[i];
    if (f <= e1) return Math.floor(c0 + ((c1 - c0) * (f - e0)) / Math.max(1e-6, e1 - e0));
  }
  return Math.round(puntos[puntos.length - 1][1]);
};

// Seguimiento de un punto que se mueve en el clip (p. ej. el ratón en la boca del gatito): `claves` = [[cuadro del clip,
// [x, y]], …] en px del clip; interpola lineal entre claves.
export const seguirEnClip = (c: number, claves: [number, P2][]): P2 => {
  if (!claves.length) return [0, 0];
  if (c <= claves[0][0]) return claves[0][1];
  for (let i = 1; i < claves.length; i++) {
    const [c0, p0] = claves[i - 1];
    const [c1, p1] = claves[i];
    if (c <= c1) {
      const u = (c - c0) / Math.max(1e-6, c1 - c0);
      return [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u];
    }
  }
  return claves[claves.length - 1][1];
};

// Dónde cae en pantalla un punto del clip (px del clip), con la misma ubicación, escala y zoom que <ClipReal>.
export const enPantallaClip = (p: P2, u: { ancho: number; alto: number; x?: number; y?: number; escala?: number; zoom?: number; foco?: P2; desplazar?: P2 }): P2 => {
  const { ancho, alto, x = 540, y = 960, zoom = 1, desplazar = [0, 0] } = u;
  const escala = u.escala ?? 1080 / ancho;
  const foco = u.foco ?? [ancho / 2, alto / 2];
  const esq: P2 = [x - (ancho * escala) / 2, y - (alto * escala) / 2];
  const fp: P2 = [esq[0] + foco[0] * escala, esq[1] + foco[1] * escala];
  const pp: P2 = [esq[0] + p[0] * escala, esq[1] + p[1] * escala];
  return [fp[0] + (pp[0] - fp[0]) * zoom + desplazar[0], fp[1] + (pp[1] - fp[1]) * zoom + desplazar[1]];
};

const Cuadro: React.FC<{ src: string; cuadro: number; estilo?: React.CSSProperties }> = ({ src, cuadro, estilo }) => (
  <Freeze frame={cuadro}>
    <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover", ...estilo }} />
  </Freeze>
);

export const ClipReal: React.FC<
  TiempoClip & {
    src: string; // archivo dentro de recursos/
    ancho: number; // tamaño del clip en px
    alto: number;
    x?: number; // centro del clip en pantalla
    y?: number;
    escala?: number; // px de pantalla por px del clip (por defecto llena el ancho de 1080)
    zoom?: number; // acercamiento extra alrededor de `foco`
    foco?: P2; // px del clip
    desplazar?: P2; // corrimiento en px de pantalla (para llevar el foco al centro mientras se acerca)
    fondo?: number; // 0..1 copia desenfocada y oscurecida que llena la pantalla
    radio?: number; // esquinas redondeadas del recuadro
    marco?: string | null; // color del borde del recuadro
    filtro?: string; // filtro CSS del clip (p. ej. desaturar en un congelado)
    opacidad?: number;
    cuadro?: number; // cuadro del clip fijado a mano (p. ej. con `cuadroPorTramos`); pisa desde/inicio/velocidad
  }
> = ({ src, ancho, alto, x = 540, y = 960, escala, zoom = 1, foco, desplazar = [0, 0], fondo = 0, radio = 0, marco = null, filtro, opacidad = 1, cuadro, ...tiempo }) => {
  const f = useCurrentFrame();
  const c = cuadro !== undefined ? Math.max(0, Math.min(tiempo.frames - 1, Math.round(cuadro))) : cuadroClip(f, tiempo);
  const k = escala ?? 1080 / ancho;
  const W = ancho * k;
  const H = alto * k;
  const fc = foco ?? [ancho / 2, alto / 2];
  const origen = `${fc[0] * k}px ${fc[1] * k}px`;
  return (
    <AbsoluteFill style={{ opacity: opacidad, overflow: "hidden" }}>
      {fondo > 0 && (
        <AbsoluteFill style={{ opacity: fondo }}>
          <div style={{ position: "absolute", left: -120, top: -120, right: -120, bottom: -120, filter: "blur(38px) brightness(0.55) saturate(1.15)" }}>
            <Cuadro src={src} cuadro={c} />
          </div>
        </AbsoluteFill>
      )}
      <div
        style={{
          position: "absolute",
          left: x - W / 2 + desplazar[0],
          top: y - H / 2 + desplazar[1],
          width: W,
          height: H,
          transformOrigin: origen,
          transform: `scale(${zoom})`,
        }}
      >
        <div style={{ position: "absolute", inset: 0, borderRadius: radio, overflow: "hidden", boxShadow: marco ? `0 0 0 6px ${marco}, 0 24px 60px rgba(0,0,0,0.55)` : radio > 0 ? "0 24px 60px rgba(0,0,0,0.55)" : undefined, filter: filtro }}>
          <Cuadro src={src} cuadro={c} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
