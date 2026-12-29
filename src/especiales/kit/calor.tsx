// Calor y frío (estética luminosa, objetos de líneas de luz sin marcas):
// - `TermometroFelino`: termómetro lateral 36–42 °C con zona normal (38–39 °C), línea crítica (40,5 °C) y lectura digital;
//   el color va de cian a ámbar y a rojo. `min`/`max`/`banda`/`critico` sirven para otra especie o para fiebre.
// - `SolTermico`: sol desenfocado con rayos y ondas de calor (verano). `OndasCalor`: hebras de aire caliente que suben.
// - `PisoFrioWire`: piso de baldosas en perspectiva de luz cian, con contacto (`contacto`) donde el cuerpo entrega calor.
// - `BaneraHielo`: bañera con agua helada y cubos (`parte` "atras" → personaje → "frente"); `CuboHieloG` suelto.
// - `CuencoAguaG`: cuenco con agua y ondas; `PanoHumedoG`: paño húmedo doblado con gotitas; `FlujoAireG`: líneas de aire
//   de un ventilador hacia un cuerpo.
import React, { useId } from "react";
import { useCurrentFrame } from "remotion";
import { FUENTE_TEXTO } from "../../marca/fuentes";
import { CURVA, lerp, limitar, tramoK } from "./animacion";

type P2 = [number, number];
const uid = () => useId().replace(/[^a-zA-Z0-9]/g, "");
const azar = (i: number, s: number) => {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453;
  return x - Math.floor(x);
};
const mezcla = (a: number[], b: number[], u: number) => a.map((v, i) => Math.round(v + (b[i] - v) * limitar(u))).join(",");
const CIAN = [77, 230, 255];
const AMBAR = [255, 190, 70];
const ROJO = [255, 70, 50];
export const colorTemperatura = (t: number, normalMax = 39.2, critico = 40.5) => (t <= normalMax ? mezcla(CIAN, AMBAR, (t - (normalMax - 0.4)) / 0.8) : mezcla(AMBAR, ROJO, (t - normalMax) / Math.max(0.1, critico - 0.4 - normalMax)));

export const TermometroFelino: React.FC<{
  x: number; // centro del tubo
  y: number; // arriba del tubo
  alto?: number;
  valor: number;
  min?: number;
  max?: number;
  banda?: [number, number] | null; // zona normal
  bandaO?: number;
  critico?: number | null;
  criticoO?: number;
  desde?: number;
  lectura?: boolean;
  o?: number;
}> = ({ x, y, alto = 560, valor, min = 37, max = 41.5, banda = [38, 39], bandaO = 1, critico = 40.5, criticoO = 0, desde = 0, lectura = true, o = 1 }) => {
  const f = useCurrentFrame();
  const id = uid();
  const e = tramoK(f, desde, desde + 14, CURVA.rebote);
  if (f < desde || o <= 0.01) return null;
  const aY = (v: number) => alto - ((limitar(v, min, max) - min) / (max - min)) * alto;
  const c = colorTemperatura(valor);
  const pasado = critico !== null && valor >= critico - 0.03;
  const late = pasado ? 0.6 + 0.4 * Math.sin(f / 2.4) : 0.85 + 0.15 * Math.sin(f / 10);
  const n = aY(valor);
  const W = 46;
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: Math.min(1, e * 1.3) * o, scale: String(0.85 + 0.15 * e), transformOrigin: `0px ${alto}px`, pointerEvents: "none", fontFamily: FUENTE_TEXTO }}>
      <svg width={420} height={alto + 160} viewBox={`-250 -40 420 ${alto + 160}`} style={{ position: "absolute", left: -250, top: -40, overflow: "visible" }}>
        <defs>
          <linearGradient id={`${id}-t`} x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="rgba(255,255,255,0.28)" />
            <stop offset="0.3" stopColor="rgba(255,255,255,0.05)" />
            <stop offset="1" stopColor="rgba(255,255,255,0.18)" />
          </linearGradient>
        </defs>
        {banda && bandaO > 0.01 && (
          <g opacity={bandaO}>
            <rect x={-W / 2 - 10} y={aY(banda[1])} width={W + 20} height={aY(banda[0]) - aY(banda[1])} rx={10} fill={`rgba(${CIAN.join(",")},0.22)`} stroke={`rgba(${CIAN.join(",")},0.95)`} strokeWidth={3.5} />
          </g>
        )}
        <rect x={-W / 2} y={-14} width={W} height={alto + 30} rx={W / 2} fill="rgba(8,16,30,0.75)" stroke="rgba(232,242,255,0.8)" strokeWidth={3.5} />
        <rect x={-W / 2 + 10} y={n} width={W - 20} height={alto - n + 40} rx={(W - 20) / 2} fill={`rgb(${c})`} style={{ filter: `drop-shadow(0 0 ${(16 * late).toFixed(1)}px rgb(${c}))` }} />
        <circle cx={0} cy={alto + 46} r={42} fill={`rgb(${c})`} stroke="rgba(232,242,255,0.85)" strokeWidth={3.5} style={{ filter: `drop-shadow(0 0 ${(26 * late).toFixed(1)}px rgb(${c}))` }} />
        <circle cx={-13} cy={alto + 33} r={11} fill="rgba(255,255,255,0.55)" />
        <rect x={-W / 2} y={-14} width={W} height={alto + 30} rx={W / 2} fill={`url(#${id}-t)`} />
        {Array.from({ length: Math.floor((max - min) * 2) + 1 }, (_, i) => min + i * 0.5).map((v) => {
          const ent = Math.abs(v - Math.round(v)) < 0.01;
          return (
            <g key={v}>
              <line x1={-W / 2 - 8} y1={aY(v)} x2={-W / 2 - (ent ? 28 : 18)} y2={aY(v)} stroke="rgba(232,242,255,0.75)" strokeWidth={3} strokeLinecap="round" />
              {ent && (
                <text x={-W / 2 - 38} y={aY(v) + 11} textAnchor="end" fontWeight={800} fontSize={31} fill={banda && v >= banda[0] && v <= banda[1] ? "#A9F2FF" : "rgba(232,242,255,0.85)"}>
                  {v}°
                </text>
              )}
            </g>
          );
        })}
        {critico !== null && criticoO > 0.01 && (
          <g opacity={criticoO}>
            <line x1={-W / 2 - 92} y1={aY(critico)} x2={W / 2 + 22} y2={aY(critico)} stroke={`rgba(255,80,60,${pasado ? late : 0.95})`} strokeWidth={6} strokeDasharray="14 8" style={{ filter: "drop-shadow(0 0 10px rgba(255,70,50,0.9))" }} />
          </g>
        )}
      </svg>
      {lectura && (
        <div style={{ position: "absolute", left: 0, top: -92, translate: "-50% 0", padding: "6px 20px", borderRadius: 20, background: "rgba(8,16,30,0.92)", border: `4px solid rgb(${c})`, boxShadow: `0 0 ${24 * late}px rgba(${c},0.6)`, color: "#F4F7FB", fontWeight: 900, fontSize: 42, whiteSpace: "nowrap", fontVariantNumeric: "tabular-nums" }}>{valor.toFixed(1).replace(".", ",")} °C</div>
      )}
    </div>
  );
};

export const OndasCalor: React.FC<{ x0?: number; x1?: number; y: number; alto?: number; cantidad?: number; fuerza?: number; color?: string }> = ({ x0 = 60, x1 = 1020, y, alto = 420, cantidad = 9, fuerza = 1, color = "255,140,60" }) => {
  const f = useCurrentFrame();
  if (fuerza <= 0.01) return null;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
      {Array.from({ length: cantidad }, (_, i) => {
        const vida = 78 + (i % 4) * 12;
        const t = ((f + azar(i, 1) * vida) % vida) / vida;
        const x = lerp(x0, x1, (i + 0.5) / cantidad) + (azar(i, 2) - 0.5) * 60;
        const yb = y - alto * t * 0.8;
        const L = 70 + 40 * azar(i, 3);
        const a = Math.sin(Math.PI * t) * fuerza;
        const w = 15 * Math.sin(f / 11 + i);
        return <path key={i} d={`M ${x} ${yb} q ${18 + w} ${-L * 0.25} 0 ${-L * 0.5} q ${-18 - w} ${-L * 0.25} 0 ${-L * 0.5} q ${18 + w} ${-L * 0.25} 0 ${-L * 0.5}`} stroke={`rgba(${color},${(0.42 * a).toFixed(3)})`} strokeWidth={9} fill="none" strokeLinecap="round" style={{ filter: "blur(2px)" }} />;
      })}
    </svg>
  );
};

export const SolTermico: React.FC<{ x: number; y: number; r?: number; fuerza?: number }> = ({ x, y, r = 130, fuerza = 1 }) => {
  const f = useCurrentFrame();
  const id = uid();
  if (fuerza <= 0.01) return null;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: fuerza }}>
      <defs>
        <radialGradient id={`${id}-s`}>
          <stop offset="0" stopColor="rgba(255,250,226,1)" />
          <stop offset="0.24" stopColor="rgba(255,224,130,0.95)" />
          <stop offset="0.4" stopColor="rgba(255,160,60,0.45)" />
          <stop offset="1" stopColor="rgba(255,90,30,0)" />
        </radialGradient>
      </defs>
      <g transform={`translate(${x} ${y})`}>
        <g transform={`rotate(${f * 0.25})`}>
          {Array.from({ length: 16 }, (_, i) => {
            const l = r * (2.1 + 0.5 * Math.sin(f / 13 + i * 1.7));
            return <path key={i} transform={`rotate(${i * 22.5})`} d={`M ${-r * 0.1} ${-r * 0.9} L 0 ${-l} L ${r * 0.1} ${-r * 0.9} Z`} fill="rgba(255,196,96,0.28)" />;
          })}
        </g>
        <circle r={r * 2.6} fill={`url(#${id}-s)`} />
        {[0, 1, 2].map((k) => {
          const t = ((f + k * 26) % 78) / 78;
          return <circle key={k} r={r * (1 + 3.4 * t)} fill="none" stroke={`rgba(255,150,70,${(0.4 * (1 - t)).toFixed(3)})`} strokeWidth={6} />;
        })}
      </g>
    </svg>
  );
};

// Piso de baldosas en perspectiva: `y` = línea donde apoya el cuerpo; se extiende de `y − fondo` a `y + frente`.
export const PisoFrioWire: React.FC<{ y: number; fondo?: number; frente?: number; cx?: number; o?: number; brillo?: number; color?: string; contacto?: { x: number; ancho: number; calor?: number } }> = ({ y, fondo = 70, frente = 150, cx = 540, o = 1, brillo = 1, color = "77,210,255", contacto }) => {
  const f = useCurrentFrame();
  const id = uid();
  if (o <= 0.01) return null;
  const y0 = y - fondo;
  const y1 = y + frente;
  const esc = (yy: number) => 1 + ((yy - y0) / (y1 - y0)) * 0.9; // las líneas se abren hacia adelante
  const xs = Array.from({ length: 17 }, (_, i) => (i - 8) * 105);
  const filas = [0, 0.13, 0.31, 0.56, 0.88, 1.25].map((k) => y0 + (y1 - y0) * k).filter((v) => v <= y1 + 60);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: o }}>
      <defs>
        <linearGradient id={`${id}-p`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={`rgba(${color},0.05)`} />
          <stop offset="0.45" stopColor={`rgba(${color},${0.24 * brillo})`} />
          <stop offset="1" stopColor={`rgba(${color},0.04)`} />
        </linearGradient>
        <linearGradient id={`${id}-l`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={`rgba(${color},0.35)`} />
          <stop offset="0.5" stopColor={`rgba(${color},0.8)`} />
          <stop offset="1" stopColor={`rgba(${color},0.05)`} />
        </linearGradient>
        <radialGradient id={`${id}-c`}>
          <stop offset="0" stopColor={`rgba(${contacto ? mezcla([120, 235, 255], [255, 150, 70], contacto.calor ?? 0) : color},0.75)`} />
          <stop offset="1" stopColor={`rgba(${color},0)`} />
        </radialGradient>
      </defs>
      <rect x={-600} y={y0} width={2280} height={y1 - y0 + 60} fill={`url(#${id}-p)`} />
      {xs.map((x, i) => (
        <path key={i} d={`M ${cx + x * esc(y0)} ${y0} L ${cx + x * esc(y1 + 60)} ${y1 + 60} L ${cx + x * esc(y1 + 60) + 3} ${y1 + 60} L ${cx + x * esc(y0) + 2} ${y0} Z`} fill={`url(#${id}-l)`} />
      ))}
      {filas.map((v, i) => (
        <line key={i} x1={-600} y1={v} x2={1680} y2={v} stroke={`rgba(${color},${(0.6 - 0.09 * i).toFixed(2)})`} strokeWidth={2 + i * 0.4} />
      ))}
      {/* reflejo que recorre las baldosas */}
      <ellipse cx={((f * 5) % 1900) - 400} cy={y + 30} rx={170} ry={24} fill={`rgba(220,250,255,${0.2 * brillo})`} style={{ filter: "blur(10px)" }} />
      {contacto && (
        <g>
          <ellipse cx={contacto.x} cy={y + 10} rx={contacto.ancho * 0.62} ry={36} fill={`url(#${id}-c)`} />
          {[0, 1, 2].map((k) => {
            const t = ((f + k * 20) % 60) / 60;
            return <ellipse key={k} cx={contacto.x} cy={y + 14 + 30 * t} rx={contacto.ancho * (0.4 + 0.45 * t)} ry={16 + 34 * t} fill="none" stroke={`rgba(${mezcla([255, 170, 90], CIAN, 0.25 + t)},${(0.75 * (1 - t)).toFixed(3)})`} strokeWidth={4} />;
          })}
        </g>
      )}
    </svg>
  );
};

export const CuboHieloG: React.FC<{ x: number; y: number; r?: number; rot?: number; color?: string; o?: number }> = ({ x, y, r = 34, rot = 0, color = "150,225,255", o = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`} opacity={o}>
    <circle r={r * 1.7} fill={`rgba(${color},0.12)`} />
    <path d={`M 0 ${-r} L ${r * 0.9} ${-r * 0.5} L ${r * 0.9} ${r * 0.5} L 0 ${r} L ${-r * 0.9} ${r * 0.5} L ${-r * 0.9} ${-r * 0.5} Z`} fill={`rgba(${color},0.34)`} stroke="rgba(236,251,255,0.95)" strokeWidth={Math.max(2, r * 0.08)} strokeLinejoin="round" />
    <path d={`M 0 ${-r} L ${r * 0.9} ${-r * 0.5} L 0 0 L ${-r * 0.9} ${-r * 0.5} Z`} fill="rgba(255,255,255,0.5)" />
    <path d={`M 0 0 L 0 ${r} M 0 0 L ${r * 0.9} ${-r * 0.5} M 0 0 L ${-r * 0.9} ${-r * 0.5}`} stroke="rgba(236,251,255,0.85)" strokeWidth={Math.max(1.6, r * 0.06)} fill="none" />
    <path d={`M ${-r * 0.55} ${r * 0.05} l ${r * 0.22} ${r * 0.3}`} stroke="rgba(255,255,255,0.8)" strokeWidth={r * 0.09} strokeLinecap="round" />
  </g>
);

// Bañera de líneas de luz: `x` centro, `y` piso, ancho ≈ 620·escala; `agua` 0..1 nivel, `cubos` 0..1 cuántos cayeron.
export const BaneraHielo: React.FC<{ x: number; y: number; escala?: number; agua?: number; cubos?: number; parte: "atras" | "frente"; tiembla?: number }> = ({ x, y, escala = 1, agua = 1, cubos = 0, parte, tiembla = 0 }) => {
  const f = useCurrentFrame();
  const lin = "rgba(190,232,255,0.95)";
  const nivel = -60 - 118 * limitar(agua);
  const ola = (k: number) => Math.sin(f / 7 + k) * (4 + 10 * tiembla);
  const dx = tiembla * Math.sin(f * 1.9) * 4;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
      <g transform={`translate(${x + dx} ${y}) scale(${escala})`}>
        {parte === "atras" ? (
          <>
            <ellipse cx={0} cy={4} rx={320} ry={20} fill="rgba(70,170,255,0.25)" style={{ filter: "blur(10px)" }} />
            <ellipse cx={0} cy={-210} rx={310} ry={40} fill="rgba(20,60,110,0.75)" stroke={lin} strokeWidth={5} />
            <ellipse cx={0} cy={nivel - 6} rx={272} ry={30} fill="rgba(80,190,255,0.55)" />
          </>
        ) : (
          <>
            <path d={`M -286 ${nivel + ola(0)} Q -140 ${nivel + 26 + ola(1)} 0 ${nivel + 16 + ola(2)} T 286 ${nivel + ola(3)} L 238 -40 Q 226 -14 180 -14 L -180 -14 Q -226 -14 -238 -40 Z`} fill="rgba(60,170,255,0.5)" />
            <path d={`M -286 ${nivel + ola(0)} Q -140 ${nivel + 26 + ola(1)} 0 ${nivel + 16 + ola(2)} T 286 ${nivel + ola(3)}`} stroke="rgba(225,248,255,0.95)" strokeWidth={5} fill="none" />
            {/* cubos flotando (caen de a uno) */}
            {[[-206, 0, 30], [-92, 1, 34], [44, 2, 30], [150, 3, 36], [222, 4, 26]].map(([cx, i, r]) => {
              const u = limitar(cubos * 5 - i);
              if (u <= 0) return null;
              const cae = CURVA.entra(u);
              return <CuboHieloG key={i} x={cx} y={lerp(-520, nivel + 4 + Math.sin(f / 8 + i) * 6, cae)} r={r} rot={(1 - cae) * 90 + Math.sin(f / 13 + i * 2) * 14} o={Math.min(1, u * 4)} />;
            })}
            <path d="M -310 -210 C -300 -60 -262 0 -190 0 L 190 0 C 262 0 300 -60 310 -210" fill="rgba(110,190,255,0.12)" stroke={lin} strokeWidth={5} />
            <path d="M -310 -210 A 310 40 0 0 0 310 -210" fill="none" stroke={lin} strokeWidth={9} strokeLinecap="round" />
            <path d="M -258 -128 C -248 -70 -226 -40 -190 -34" stroke="rgba(255,255,255,0.55)" strokeWidth={7} fill="none" strokeLinecap="round" />
            {[-200, 200].map((p) => (
              <path key={p} d={`M ${p - 22} 0 q 6 22 22 22 q 16 0 22 -22`} fill="rgba(110,190,255,0.3)" stroke={lin} strokeWidth={4} />
            ))}
          </>
        )}
      </g>
    </svg>
  );
};

export const CuencoAguaG: React.FC<{ x: number; y: number; escala?: number; llenado?: number; color?: string }> = ({ x, y, escala = 1, llenado = 1, color = "77,230,255" }) => {
  const f = useCurrentFrame();
  const L = limitar(llenado);
  return (
    <g transform={`translate(${x} ${y}) scale(${escala})`}>
      <ellipse cx={0} cy={2} rx={84} ry={12} fill={`rgba(${color},0.25)`} style={{ filter: "blur(6px)" }} />
      <path d="M -92 -52 C -84 -10 -58 0 -40 0 L 40 0 C 58 0 84 -10 92 -52" fill="rgba(20,60,100,0.6)" stroke="rgba(206,242,255,0.95)" strokeWidth={4} />
      <ellipse cx={0} cy={-52} rx={92} ry={20} fill="rgba(12,36,64,0.9)" stroke="rgba(206,242,255,0.95)" strokeWidth={4} />
      {L > 0.02 && <ellipse cx={0} cy={-50} rx={82 * (0.6 + 0.4 * L)} ry={15 * (0.6 + 0.4 * L)} fill={`rgba(${color},${0.7 * L})`} />}
      {L > 0.4 &&
        [0, 1].map((k) => {
          const t = ((f + k * 24) % 48) / 48;
          return <ellipse key={k} cx={0} cy={-50} rx={70 * t} ry={13 * t} fill="none" stroke={`rgba(240,254,255,${(0.9 * (1 - t)).toFixed(3)})`} strokeWidth={2.4} />;
        })}
    </g>
  );
};

export const PanoHumedoG: React.FC<{ x: number; y: number; escala?: number; rot?: number; gotas?: number; color?: string }> = ({ x, y, escala = 1, rot = 0, gotas = 1, color = "150,225,245" }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${escala})`}>
      <ellipse cx={0} cy={16} rx={104} ry={34} fill="rgba(77,230,255,0.25)" style={{ filter: "blur(10px)" }} />
      <path d="M -92 -18 Q -50 -34 0 -28 T 92 -20 Q 104 4 92 24 Q 50 36 0 30 T -92 26 Q -104 4 -92 -18 Z" fill={`rgb(${color})`} stroke="rgba(240,253,255,0.95)" strokeWidth={3.5} />
      <path d="M -90 2 Q -40 -10 4 -4 T 96 0" stroke="rgba(40,110,150,0.45)" strokeWidth={4} fill="none" />
      <path d="M -84 14 Q -40 4 4 10 T 90 12" stroke="rgba(255,255,255,0.6)" strokeWidth={3} strokeDasharray="8 8" fill="none" />
      {gotas > 0.01 &&
        Array.from({ length: 5 }, (_, i) => {
          const t = ((f + i * 13) % 44) / 44;
          return <ellipse key={i} cx={-68 + i * 34} cy={30 + 46 * t * t} rx={4.6} ry={7.5} fill={`rgba(77,230,255,${(gotas * (1 - t)).toFixed(3)})`} stroke={`rgba(240,254,255,${(gotas * (1 - t)).toFixed(3)})`} strokeWidth={1.2} />;
        })}
    </g>
  );
};

// Aire de un ventilador: hebras onduladas de `de` hacia `a` (con `ancho` de abanico), con destellos que avanzan.
export const FlujoAireG: React.FC<{ de: P2; a: P2; ancho?: number; cantidad?: number; fuerza?: number; color?: string }> = ({ de, a, ancho = 220, cantidad = 6, fuerza = 1, color = "110,232,255" }) => {
  const f = useCurrentFrame();
  if (fuerza <= 0.01) return null;
  const dx = a[0] - de[0], dy = a[1] - de[1];
  const L = Math.hypot(dx, dy);
  const ang = (Math.atan2(dy, dx) * 180) / Math.PI;
  return (
    <g transform={`translate(${de[0]} ${de[1]}) rotate(${ang})`} fill="none" strokeLinecap="round">
      {Array.from({ length: cantidad }, (_, i) => {
        const q = cantidad === 1 ? 0 : i / (cantidad - 1) - 0.5;
        const w = 12 * Math.sin(f / 9 + i * 1.4);
        const y0 = q * ancho * 0.55, y1 = q * ancho;
        const d = `M 0 ${y0} C ${L * 0.3} ${y0 + w} ${L * 0.45} ${lerp(y0, y1, 0.5) - w} ${L * 0.65} ${lerp(y0, y1, 0.75)} S ${L * 0.9} ${y1 + w * 0.6} ${L} ${y1}`;
        return (
          <g key={i}>
            <path d={d} stroke={`rgba(${color},${0.22 * fuerza})`} strokeWidth={9} />
            <path d={d} stroke={`rgba(226,252,255,${0.9 * fuerza})`} strokeWidth={4} strokeDasharray="70 60" strokeDashoffset={-f * 9 - i * 37} />
          </g>
        );
      })}
    </g>
  );
};
