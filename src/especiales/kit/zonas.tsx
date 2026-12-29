// Zonas y trayectorias sobre la escena (px de pantalla 1080×1920; todo por frame).
// - HumoCohete: estela de bocanadas de humo que deja algo que sale disparado (`pos(f)` da dónde está la fuente en cada
//   cuadro; las bocanadas nacen ahí, crecen, suben un poco y se desvanecen). Para saltos cómicos «tipo cohete».
// - ConoVision: cono de luz desde un ojo (`origen`, `angulo` en grados, `apertura`, `largo`) y, opcional, la zona ciega
//   opuesta oscurecida con su etiqueta. Para explicar campo visual o punto ciego.
// - EscudoZona: cúpula luminosa que protege un lugar (comedero, cama, refugio) con etiqueta; `entra` 0..1, `rota` 0..1
//   la quiebra en chispas (zona segura invadida).
import React from "react";
import { random, useCurrentFrame } from "remotion";
import { CURVA, tramoK } from "./animacion";
import { FUENTE_TEXTO } from "../../marca/fuentes";

type P2 = [number, number];

export const HumoCohete: React.FC<{ pos: (f: number) => P2; desde: number; hasta: number; cada?: number; vida?: number; tam?: number; color?: string; fuego?: boolean; semilla?: string }> = ({ pos, desde, hasta, cada = 2, vida = 34, tam = 46, color = "236,236,240", fuego = true, semilla = "humo" }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const nacidas: number[] = [];
  for (let n = desde; n <= Math.min(f, hasta); n += cada) if (f - n < vida) nacidas.push(n);
  const [fx, fy] = pos(f);
  const activo = f <= hasta;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, pointerEvents: "none", overflow: "visible" }}>
      {nacidas.map((n) => {
        const [x, y] = pos(n);
        const u = (f - n) / vida;
        const dx = (random(`${semilla}-x-${n}`) - 0.5) * 60 * u;
        const r = tam * (0.45 + 1.1 * Math.sqrt(u)) * (0.8 + 0.4 * random(`${semilla}-r-${n}`));
        return <circle key={n} cx={x + dx} cy={y + 18 * u} r={r} fill={`rgba(${color},${0.75 * (1 - u)})`} stroke={`rgba(160,160,170,${0.35 * (1 - u)})`} strokeWidth={3} />;
      })}
      {fuego && activo && (
        <g transform={`translate(${fx} ${fy})`}>
          <path d={`M -22 0 Q 0 ${70 + 14 * Math.sin(f * 1.7)} 22 0 Z`} fill="#FFB347" opacity={0.9} />
          <path d={`M -11 0 Q 0 ${40 + 8 * Math.sin(f * 2.3)} 11 0 Z`} fill="#FFF3B0" />
        </g>
      )}
    </svg>
  );
};

export const ConoVision: React.FC<{ origen: P2; angulo: number; apertura?: number; largo?: number; entra: number; color?: string; ciega?: { centro: P2; rx: number; ry: number; etiqueta?: string; entra: number }; etiqueta?: string }> = ({ origen, angulo, apertura = 70, largo = 520, entra, color = "255,236,150", ciega, etiqueta }) => {
  const f = useCurrentFrame();
  if (entra <= 0.001 && (!ciega || ciega.entra <= 0.001)) return null;
  const a0 = ((angulo - apertura / 2) * Math.PI) / 180;
  const a1 = ((angulo + apertura / 2) * Math.PI) / 180;
  const L = largo * (0.3 + 0.7 * entra);
  const p0: P2 = [origen[0] + Math.cos(a0) * L, origen[1] + Math.sin(a0) * L];
  const p1: P2 = [origen[0] + Math.cos(a1) * L, origen[1] + Math.sin(a1) * L];
  const id = `cono-${Math.round(origen[0])}-${Math.round(origen[1])}`;
  const brillo = 0.4 + 0.08 * Math.sin(f / 6);
  const am = ((angulo * Math.PI) / 180);
  return (
    <>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, pointerEvents: "none", overflow: "visible" }}>
        <defs>
          {ciega && (
            <radialGradient id={`${id}-c`}>
              <stop offset="0%" stopColor={`rgba(6,10,24,${0.78 * ciega.entra})`} />
              <stop offset="75%" stopColor={`rgba(6,10,24,${0.6 * ciega.entra})`} />
              <stop offset="100%" stopColor="rgba(6,10,24,0)" />
            </radialGradient>
          )}
        </defs>
        {ciega && ciega.entra > 0.001 && <ellipse cx={ciega.centro[0]} cy={ciega.centro[1]} rx={ciega.rx} ry={ciega.ry} fill={`url(#${id}-c)`} />}
        {ciega && ciega.entra > 0.001 && <ellipse cx={ciega.centro[0]} cy={ciega.centro[1]} rx={ciega.rx * 0.82} ry={ciega.ry * 0.82} fill="none" stroke={`rgba(255,94,91,${0.8 * ciega.entra})`} strokeWidth={5} strokeDasharray="18 14" strokeDashoffset={-f * 1.5} />}
        {entra > 0.001 && <path d={`M ${origen[0]} ${origen[1]} L ${p0[0]} ${p0[1]} A ${L} ${L} 0 0 1 ${p1[0]} ${p1[1]} Z`} fill={`rgb(${color})`} fillOpacity={brillo * entra} stroke={`rgb(${color})`} strokeOpacity={0.8 * entra} strokeWidth={4} />}
      </svg>
      {etiqueta && entra > 0.3 && (
        <div style={{ position: "absolute", left: origen[0] + Math.cos(am) * L * 0.62, top: origen[1] + Math.sin(am) * L * 0.62, translate: "-50% -50%", opacity: tramoK(entra, 0.3, 0.8), fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 34, color: "#0A1220", background: `rgba(${color},0.92)`, padding: "6px 18px", borderRadius: 999, whiteSpace: "nowrap" }}>{etiqueta}</div>
      )}
      {ciega?.etiqueta && ciega.entra > 0.3 && (
        <div style={{ position: "absolute", left: ciega.centro[0], top: ciega.centro[1] - ciega.ry - 30, translate: "-50% -50%", opacity: Math.min(1, (ciega.entra - 0.3) * 2), fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 42, color: "#fff", background: "rgba(140,20,30,0.92)", border: "4px solid #FF5E5B", padding: "8px 22px", borderRadius: 999, whiteSpace: "nowrap", boxShadow: "0 10px 26px rgba(0,0,0,0.45)" }}>{ciega.etiqueta}</div>
      )}
    </>
  );
};

export const EscudoZona: React.FC<{ x: number; y: number; ancho: number; alto?: number; entra: number; rota?: number; color?: string; etiqueta?: string; tamano?: number }> = ({ x, y, ancho, alto = ancho * 0.6, entra, rota = 0, color = "120,230,140", etiqueta, tamano = 40 }) => {
  const f = useCurrentFrame();
  if (entra <= 0.001) return null;
  const s = tramoK(entra, 0, 1, CURVA.rebote);
  const late = 0.5 + 0.5 * Math.sin(f / 8);
  const o = entra * (1 - rota);
  const rx = (ancho / 2) * s, ry = alto * s;
  return (
    <>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, pointerEvents: "none", overflow: "visible" }}>
        <path d={`M ${x - rx} ${y} A ${rx} ${ry} 0 0 1 ${x + rx} ${y} Z`} fill={`rgba(${color},${0.16 * o + 0.06 * late * o})`} stroke={`rgba(${color},${0.9 * o})`} strokeWidth={6} />
        {/* hexágonos sutiles del escudo */}
        {Array.from({ length: 7 }, (_, i) => {
          const a = Math.PI * (0.12 + (i / 6) * 0.76);
          return <circle key={i} cx={x - Math.cos(a) * rx * 0.72} cy={y - Math.sin(a) * ry * 0.72} r={10} fill="none" stroke={`rgba(${color},${0.4 * o * late})`} strokeWidth={3} />;
        })}
        <ellipse cx={x} cy={y} rx={rx} ry={ry * 0.12} fill={`rgba(${color},${0.25 * o})`} />
        {rota > 0 &&
          Array.from({ length: 14 }, (_, i) => {
            const a = Math.PI * (i / 13);
            const d = rota * 160;
            return <rect key={i} x={x - Math.cos(a) * (rx + d)} y={y - Math.sin(a) * (ry + d)} width={18} height={8} fill={`rgba(${color},${0.9 * (1 - rota)})`} transform={`rotate(${i * 40 + rota * 200} ${x - Math.cos(a) * (rx + d)} ${y - Math.sin(a) * (ry + d)})`} />;
          })}
      </svg>
      {etiqueta && o > 0.05 && (
        <div style={{ position: "absolute", left: x, top: y - ry - tamano * 0.9, translate: "-50% -50%", opacity: o, scale: String(0.7 + 0.3 * s), fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: tamano, color: `rgb(${color})`, background: "rgba(10,18,32,0.9)", border: `4px solid rgb(${color})`, padding: `${tamano * 0.18}px ${tamano * 0.5}px`, borderRadius: 999, whiteSpace: "nowrap", boxShadow: `0 0 26px rgba(${color},0.5)` }}>{etiqueta}</div>
      )}
    </>
  );
};

// ---------- deformar: squash & stretch o «giro» de un personaje plano ----------
// Envuelve lo que se dibuja en pantalla y lo escala alrededor de `origen` (los pies). `sx`/`sy` 1 = normal.
// Para un giro de 180° de un dibujo de perfil: `giroPlano(f, enCuadro)` da `sx` (se achica a 0.1 y vuelve) y `vuelto`
// (true desde la mitad del giro: pasárselo a `voltear`).
export const Deformar: React.FC<{ origen: P2; sx?: number; sy?: number; children: React.ReactNode }> = ({ origen, sx = 1, sy = 1, children }) => (
  <div style={{ position: "absolute", inset: 0, transformOrigin: `${origen[0]}px ${origen[1]}px`, transform: `scale(${sx}, ${sy})`, pointerEvents: "none" }}>{children}</div>
);
export const giroPlano = (f: number, en: number, dur = 8) => {
  const u = Math.min(1, Math.max(0, (f - en) / dur));
  return { sx: f < en || u >= 1 ? 1 : 0.1 + 0.9 * Math.abs(Math.cos(u * Math.PI)), vuelto: u >= 0.5 };
};

// Zona marcada en el mundo: elipse con contorno punteado que camina («hormiguitas»), relleno suave y brillo; entra con
// rebote en `desde` y se apaga en `hasta`. `activa` 0..1 la hace latir (resaltar una de varias). Con `numero` lleva una
// insignia redonda y con `etiqueta` un cartel encima (`etiquetaDy` px sobre la elipse; si está lejos, una guía punteada
// la une con la zona). Va en coordenadas de pantalla
// (svg propio de 1080×1920 sin recorte), así que se puede meter dentro de una cámara. Color "r,g,b".
export const ZonaPunteada: React.FC<{
  x: number;
  y: number;
  rx: number;
  ry: number;
  desde: number;
  hasta?: number;
  color?: string;
  numero?: number | string;
  etiqueta?: string;
  etiquetaDy?: number;
  tamano?: number;
  activa?: number;
  atenuada?: number;
}> = ({ x, y, rx, ry, desde, hasta, color = "182,242,62", numero, etiqueta, etiquetaDy = 40, tamano = 40, activa = 0, atenuada = 0 }) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const e = tramoK(f, desde, desde + 14, CURVA.rebote);
  const sale = hasta === undefined ? 1 : 1 - tramoK(f, hasta, hasta + 10, CURVA.sale);
  const o = Math.min(1, (f - desde) / 6) * sale * (1 - 0.6 * atenuada);
  if (o <= 0.01) return null;
  const late = 1 + 0.06 * activa * Math.sin(f / 4);
  const k = (0.6 + 0.4 * e) * late;
  const anchoTxt = etiqueta ? etiqueta.length * tamano * 0.66 + tamano * 1.3 : 0;
  const yEt = y - ry - etiquetaDy;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none", opacity: o }}>
      <g transform={`translate(${x} ${y}) scale(${k})`}>
        <ellipse rx={rx} ry={ry} fill={`rgba(${color},${0.1 + 0.1 * activa})`} />
        <ellipse rx={rx} ry={ry} fill="none" stroke={`rgba(${color},0.35)`} strokeWidth={16} style={{ filter: "blur(6px)" }} />
        <ellipse rx={rx} ry={ry} fill="none" stroke={`rgb(${color})`} strokeWidth={6} strokeDasharray="16 12" strokeDashoffset={-f * 1.6} strokeLinecap="round" />
      </g>
      {numero !== undefined && (
        <g transform={`translate(${x - rx * 0.78 * k} ${y - ry * 0.78 * k}) scale(${e})`}>
          <circle r={tamano * 0.72} fill={`rgb(${color})`} stroke="#0A1220" strokeWidth={5} />
          <text y={tamano * 0.27} textAnchor="middle" fontFamily={FUENTE_TEXTO} fontWeight={900} fontSize={tamano * 0.82} fill="#0A1220">
            {numero}
          </text>
        </g>
      )}
      {etiqueta && etiquetaDy > 60 && (
        <line x1={x} y1={yEt + tamano * 0.7} x2={x} y2={y - ry * k - 4} stroke={`rgb(${color})`} strokeWidth={4} strokeDasharray="4 9" strokeLinecap="round" opacity={e} />
      )}
      {etiqueta && (
        <g transform={`translate(${x} ${yEt}) scale(${e})`}>
          <rect x={-anchoTxt / 2} y={-tamano * 0.85} width={anchoTxt} height={tamano * 1.5} rx={tamano * 0.75} fill="rgba(10,18,32,0.92)" stroke={`rgb(${color})`} strokeWidth={4} />
          <text y={tamano * 0.25} textAnchor="middle" fontFamily={FUENTE_TEXTO} fontWeight={900} fontSize={tamano} fill="#F4F7FB" letterSpacing={1}>
            {etiqueta}
          </text>
        </g>
      )}
    </svg>
  );
};
