// Miradas, ojos y duelos (episodio «parpadeo lento», reutilizable):
//   <FiltroWestern fuerza={1} />                       tono sepia de película del Lejano Oeste (grano, viñeta, polvo)
//   <PlantaRodante x={…} y={piso} tam={90} giro={…} /> planta rodante (tumbleweed) que rueda por el piso; giro = distancia/radio·57,3
//   <RayoMirada de={ojos} a={ojos} tono={0..1} />      mirada fija (0 = roja, tensa, con pulsos) → mirada suave (1 = aura azul ondulada)
//   <OjoGrande x y ancho tipo="humano"|"gato" apertura />  primer plano de un ojo con párpados (parpadeo lento cuadro a cuadro)
//   <CorazonFlotante x y desde />                      corazoncito ilustrado que sube, late y se desvanece
//   aperturaParpadeoLento(f, en, {cierra, sostiene, abre, medios}) → apertura 0..1 de la secuencia del parpadeo lento
//   (medios parpadeos → entrecerrar → cierre completo sostenido → apertura relajada; Humphrey et al., 2020).
import React from "react";
import { random, useCurrentFrame } from "remotion";
import { CURVA, limitar, lerp, tramoK } from "./animacion";
import { FUENTE_TEXTO } from "../../marca/fuentes";

type P2 = [number, number];

// ---------- filtro de película western ----------
export const FiltroWestern: React.FC<{ fuerza: number; polvo?: boolean }> = ({ fuerza, polvo = true }) => {
  const f = useCurrentFrame();
  if (fuerza <= 0) return null;
  const parpadeo = 0.92 + 0.08 * random(`w${f}`);
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: fuerza }}>
      {/* tinte cálido sepia (multiplica) + luz dorada */}
      <div style={{ position: "absolute", inset: 0, background: "#D99A4E", mixBlendMode: "multiply", opacity: 0.55 * parpadeo }} />
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 30%, rgba(255,214,140,0.35) 0%, rgba(120,60,20,0) 60%)", mixBlendMode: "screen" }} />
      {/* viñeta */}
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 45%, rgba(40,18,4,0.75) 100%)" }} />
      {/* grano y rayones de película */}
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: 70 }, (_, i) => (
          <circle key={i} cx={random(`gx${i}-${f}`) * 1080} cy={random(`gy${i}-${f}`) * 1920} r={1 + random(`gr${i}-${f}`) * 2.4} fill={i % 2 ? "rgba(60,30,8,0.35)" : "rgba(255,236,200,0.3)"} />
        ))}
        {random(`raya${Math.floor(f / 3)}`) > 0.55 && <line x1={random(`rx${Math.floor(f / 3)}`) * 1080} y1={0} x2={random(`rx${Math.floor(f / 3)}`) * 1080 + 6} y2={1920} stroke="rgba(255,240,210,0.22)" strokeWidth={2} />}
        {polvo &&
          Array.from({ length: 16 }, (_, i) => {
            const x = ((f * (2 + (i % 4)) + i * 157) % 1260) - 90;
            const y = 900 + ((i * 113) % 700) + Math.sin(f / 12 + i) * 18;
            return <circle key={`p${i}`} cx={x} cy={y} r={2.5 + (i % 3)} fill="rgba(255,220,160,0.35)" />;
          })}
      </svg>
    </div>
  );
};

// ---------- planta rodante ----------
export const PlantaRodante: React.FC<{ x: number; y: number; tam?: number; giro?: number; salto?: number; opacidad?: number }> = ({ x, y, tam = 90, giro = 0, salto = 0, opacidad = 1 }) => {
  const r = tam / 2;
  const ramas = Array.from({ length: 26 }, (_, i) => {
    const a1 = random(`pa${i}`) * Math.PI * 2;
    const a2 = a1 + (random(`pb${i}`) - 0.5) * 2.4;
    const r1 = r * (0.15 + random(`pc${i}`) * 0.4);
    const r2 = r * (0.75 + random(`pd${i}`) * 0.3);
    const c: P2 = [Math.cos((a1 + a2) / 2) * r * 0.9, Math.sin((a1 + a2) / 2) * r * 0.9];
    return `M ${(Math.cos(a1) * r1).toFixed(1)} ${(Math.sin(a1) * r1).toFixed(1)} Q ${c[0].toFixed(1)} ${c[1].toFixed(1)} ${(Math.cos(a2) * r2).toFixed(1)} ${(Math.sin(a2) * r2).toFixed(1)}`;
  });
  return (
    <svg width={tam * 2} height={tam * 2} viewBox={`${-tam} ${-tam} ${tam * 2} ${tam * 2}`} style={{ position: "absolute", left: x - tam, top: y - r - salto - tam, overflow: "visible", opacity: opacidad, pointerEvents: "none" }}>
      <ellipse cx={0} cy={r + salto} rx={r * 0.9 * (1 - Math.min(0.5, salto / (tam * 2)))} ry={r * 0.14} fill="rgba(40,20,5,0.3)" />
      <g transform={`rotate(${giro})`}>
        <circle r={r * 0.92} fill="rgba(120,84,40,0.5)" />
        {ramas.map((d, i) => (
          <path key={i} d={d} stroke={i % 3 ? "#5E3E1C" : "#C79A5C"} strokeWidth={i % 4 ? 5 : 7} fill="none" strokeLinecap="round" />
        ))}
      </g>
    </svg>
  );
};

// ---------- rayo de mirada: fija (roja) → suave (aura azul) ----------
export const RayoMirada: React.FC<{ de: P2; a: P2; tono?: number; o?: number; ancho?: number }> = ({ de, a, tono = 0, o = 1, ancho = 16 }) => {
  const f = useCurrentFrame();
  if (o <= 0) return null;
  const dx = a[0] - de[0], dy = a[1] - de[1];
  const L = Math.hypot(dx, dy) || 1;
  const nx = -dy / L, ny = dx / L;
  const col = (r: number, g: number, b: number, al: number) => `rgba(${r},${g},${b},${al})`;
  const rr = Math.round(lerp(255, 110, tono)), gg = Math.round(lerp(70, 190, tono)), bb = Math.round(lerp(70, 255, tono));
  // fijo: línea recta y tensa; suave: onda que respira
  const N = 40;
  const pts = Array.from({ length: N + 1 }, (_, i) => {
    const u = i / N;
    const onda = tono * Math.sin(u * Math.PI * 5 - f / 5) * 14 * Math.sin(u * Math.PI);
    return `${(de[0] + dx * u + nx * onda).toFixed(1)},${(de[1] + dy * u + ny * onda).toFixed(1)}`;
  }).join(" ");
  const pulsos = [0, 1, 2].map((k) => ((f / 22 + k / 3) % 1));
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: o, pointerEvents: "none", overflow: "visible" }}>
      <polyline points={pts} stroke={col(rr, gg, bb, 0.25)} strokeWidth={ancho * (2.6 + tono)} fill="none" strokeLinecap="round" />
      <polyline points={pts} stroke={col(rr, gg, bb, 0.85)} strokeWidth={ancho * lerp(0.55, 0.35, tono)} fill="none" strokeLinecap="round" strokeDasharray={tono > 0.5 ? "2 18" : undefined} />
      {tono < 0.5 && pulsos.map((u, k) => <circle key={k} cx={de[0] + dx * u} cy={de[1] + dy * u} r={ancho * 0.7} fill={col(255, 220, 220, 0.9 * (1 - tono * 2))} />)}
      {[de, a].map((p, k) => (
        <circle key={k} cx={p[0]} cy={p[1]} r={ancho * (1.6 + 0.3 * Math.sin(f / 4)) * (1 + tono)} fill={col(rr, gg, bb, 0.22)} />
      ))}
    </svg>
  );
};

// ---------- secuencia del parpadeo lento ----------
export type OpcionesParpadeo = { medios?: number; entrecierra?: number; cierra?: number; sostiene?: number; abre?: number };
// Devuelve la apertura del ojo (1 abierto, 0 cerrado) y la fase actual (0 medios parpadeos, 1 entrecerrado, 2 cerrado, 3 apertura, −1 fuera).
export const aperturaParpadeoLento = (f: number, en: number, { medios = 2, entrecierra = 16, cierra = 12, sostiene = 60, abre = 22 }: OpcionesParpadeo = {}): { apertura: number; fase: number } => {
  const t = f - en;
  if (t < 0) return { apertura: 1, fase: -1 };
  const dMedio = 18;
  const tMedios = medios * dMedio;
  if (t < tMedios) {
    const u = (t % dMedio) / dMedio;
    return { apertura: 1 - 0.5 * Math.sin(Math.PI * u) ** 2, fase: 0 };
  }
  const t1 = t - tMedios;
  if (t1 < entrecierra) return { apertura: lerp(1, 0.4, CURVA.suave(t1 / entrecierra)), fase: 1 };
  const t2 = t1 - entrecierra;
  if (t2 < cierra) return { apertura: lerp(0.4, 0, CURVA.suave(t2 / cierra)), fase: 2 };
  const t3 = t2 - cierra;
  if (t3 < sostiene) return { apertura: 0, fase: 2 };
  const t4 = t3 - sostiene;
  if (t4 < abre) return { apertura: lerp(0, 0.85, CURVA.suave(t4 / abre)), fase: 3 };
  return { apertura: 0.85 + 0.15 * limitar((t4 - abre) / 30), fase: t4 - abre < 30 ? 3 : -1 };
};
export const duracionParpadeoLento = ({ medios = 2, entrecierra = 16, cierra = 12, sostiene = 60, abre = 22 }: OpcionesParpadeo = {}) => medios * 18 + entrecierra + cierra + sostiene + abre;

// ---------- ojo en primer plano ----------
export const OjoGrande: React.FC<{
  x: number;
  y: number;
  ancho?: number;
  tipo?: "humano" | "gato";
  apertura?: number; // 1 abierto … 0 cerrado
  sonrisa?: number; // 0..1 sube el párpado de abajo (ojos «felices»)
  pupila?: number; // gato: 0 rendija … 1 redonda; humano: tamaño
  iris?: string;
  piel?: string;
  mirada?: P2;
  espejo?: boolean;
  o?: number;
}> = ({ x, y, ancho = 360, tipo = "humano", apertura = 1, sonrisa = 0, pupila = 0.5, iris, piel, mirada = [0, 0], espejo = false, o = 1 }) => {
  const id = React.useId().replace(/[^a-zA-Z0-9]/g, "");
  const gato = tipo === "gato";
  const w = ancho / 2;
  const h = ancho * (gato ? 0.36 : 0.27);
  const ab = limitar(apertura);
  const bajo = h * (gato ? 0.62 : 0.5) * (1 - 0.55 * sonrisa);
  // párpado superior: de arco alto (abierto) a la línea del inferior (cerrado)
  const sup = lerp(bajo * 0.55, -h, ab);
  const ojo = `M ${-w} 0 C ${-w * 0.5} ${sup} ${w * 0.5} ${sup} ${w} 0 C ${w * 0.5} ${bajo} ${-w * 0.5} ${bajo} ${-w} 0 Z`;
  const linea = `M ${-w} 0 C ${-w * 0.5} ${sup} ${w * 0.5} ${sup} ${w} 0`;
  const colIris = iris ?? (gato ? "#C9B03A" : "#6B4A2E");
  const colPiel = piel ?? (gato ? "#E0913C" : "#E8B48E");
  const rIris = gato ? h * 1.15 : h * 0.78;
  const [mx, my] = [mirada[0] * w * 0.25, mirada[1] * h * 0.3];
  return (
    <svg width={ancho * 1.6} height={ancho * 1.2} viewBox={`${-ancho * 0.8} ${-ancho * 0.6} ${ancho * 1.6} ${ancho * 1.2}`} style={{ position: "absolute", left: x - ancho * 0.8, top: y - ancho * 0.6, overflow: "visible", opacity: o, pointerEvents: "none", transform: espejo ? "scaleX(-1)" : undefined }}>
      <defs>
        <clipPath id={`ojo${id}`}>
          <path d={ojo} />
        </clipPath>
      </defs>
      <ellipse cx={0} cy={h * 0.1} rx={w * 1.3} ry={h * (gato ? 1.3 : 1.65)} fill={colPiel} />
      {gato && [-0.5, 0, 0.5].map((k) => <path key={k} d={`M ${k * w * 0.6} ${-h * 1.3} q ${k * 20} ${h * 0.3} 0 ${h * 0.6}`} stroke="rgba(150,70,20,0.55)" strokeWidth={ancho * 0.03} fill="none" strokeLinecap="round" />)}
      <path d={ojo} fill={gato ? "#1E1408" : "#3A2416"} transform="translate(0 3)" opacity={0.35} />
      <g clipPath={`url(#ojo${id})`}>
        <rect x={-w} y={-h * 1.5} width={ancho} height={h * 3} fill={gato ? colIris : "#F6F1EA"} />
        <circle cx={mx} cy={my} r={rIris} fill={colIris} />
        <circle cx={mx} cy={my} r={rIris} fill="none" stroke="rgba(0,0,0,0.25)" strokeWidth={4} />
        {gato ? (
          <ellipse cx={mx} cy={my} rx={lerp(h * 0.12, h * 0.75, limitar(pupila))} ry={h * 1.05} fill="#0B0705" />
        ) : (
          <circle cx={mx} cy={my} r={rIris * lerp(0.32, 0.55, limitar(pupila))} fill="#0B0705" />
        )}
        <circle cx={mx + rIris * 0.35} cy={my - rIris * 0.35} r={rIris * 0.16} fill="rgba(255,255,255,0.85)" />
        {/* sombra del párpado superior sobre el globo */}
        <path d={linea} stroke="rgba(60,30,10,0.35)" strokeWidth={h * 0.35} fill="none" />
      </g>
      <path d={linea} stroke={gato ? "#2A1A0C" : "#3A2416"} strokeWidth={ancho * (gato ? 0.03 : 0.025)} fill="none" strokeLinecap="round" />
      <path d={`M ${-w} 0 C ${-w * 0.5} ${bajo} ${w * 0.5} ${bajo} ${w} 0`} stroke={gato ? "#2A1A0C" : "rgba(80,40,20,0.5)"} strokeWidth={ancho * (gato ? 0.022 : 0.012)} fill="none" />
      {!gato &&
        [0.15, 0.35, 0.55, 0.75, 0.9].map((u, k) => {
          // pestañas sobre el borde del párpado superior (curva de Bézier evaluada)
          const t = u;
          const bx = (1 - t) ** 3 * -w + 3 * (1 - t) ** 2 * t * (-w * 0.5) + 3 * (1 - t) * t * t * (w * 0.5) + t ** 3 * w;
          const by = 3 * (1 - t) ** 2 * t * sup + 3 * (1 - t) * t * t * sup;
          return <line key={k} x1={bx} y1={by} x2={bx + (u - 0.5) * 30 + 10} y2={by - 26 * (0.4 + 0.6 * ab)} stroke="#3A2416" strokeWidth={5} strokeLinecap="round" />;
        })}
      {!gato && <path d={`M ${-w * 0.9} ${-h * 1.2 - (1 - ab) * h * 0.1} Q 0 ${-h * 1.6} ${w * 0.95} ${-h * 1.1}`} stroke="#5A3A22" strokeWidth={ancho * 0.07} fill="none" strokeLinecap="round" />}
    </svg>
  );
};

// ---------- corazón flotante ----------
export const CorazonFlotante: React.FC<{ x: number; y: number; desde: number; tam?: number; color?: string; sube?: number; dura?: number }> = ({ x, y, desde, tam = 70, color = "#FF6B8A", sube = 160, dura = 70 }) => {
  const f = useCurrentFrame();
  const t = f - desde;
  if (t < 0 || t > dura) return null;
  const u = t / dura;
  const pop = tramoK(f, desde, desde + 10, CURVA.rebote);
  const late = 1 + 0.12 * Math.max(0, Math.sin(t / 3.2)) ** 6;
  const op = Math.min(1, (1 - u) * 3);
  const s = tam * pop * late;
  return (
    <svg width={s * 2} height={s * 2} viewBox="-50 -50 100 100" style={{ position: "absolute", left: x - s + Math.sin(t / 9) * 12, top: y - sube * CURVA.suave(u) - s, opacity: op, overflow: "visible", pointerEvents: "none" }}>
      <path d="M 0 30 C -40 4 -44 -26 -22 -32 C -10 -35 -2 -26 0 -18 C 2 -26 10 -35 22 -32 C 44 -26 40 4 0 30 Z" fill={color} stroke="#FFFFFF" strokeWidth={5} strokeLinejoin="round" />
      <ellipse cx={-16} cy={-18} rx={7} ry={4.5} fill="rgba(255,255,255,0.7)" transform="rotate(-30 -16 -18)" />
    </svg>
  );
};

// ---------- etiqueta de fase (píldora) ----------
export const PildoraTexto: React.FC<{ texto: string; color?: string; tamano?: number; activo?: number }> = ({ texto, color = "#77D4EC", tamano = 34, activo = 1 }) => (
  <div style={{ padding: `${tamano * 0.3}px ${tamano * 0.7}px`, borderRadius: 999, background: `rgba(10,18,32,${0.75 + 0.2 * activo})`, border: `4px solid ${color}`, opacity: 0.4 + 0.6 * activo, transform: `scale(${0.92 + 0.08 * activo})`, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamano, color: activo > 0.5 ? "#FFFFFF" : "#AFC0D8", whiteSpace: "nowrap", textAlign: "center" }}>
    {texto}
  </div>
);
