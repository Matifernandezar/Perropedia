// Vibración y frecuencias: piezas genéricas para hablar de sonido grave, Hz, ondas y terapias de vibración.
// - `Osciloscopio`: pantalla de fósforo con grilla y una onda que corre (`ciclos` visibles → 25 Hz vs 50 Hz), lectura grande.
// - `OndaExpansiva`: onda de choque (anillo brillante + halo) que sale de un punto; una sola o en tren (`cada`).
// - `Chispas`: chispas de soldadura con gravedad que salen de un punto (con destello en el origen).
// - `Subwoofer`: bafle con cono que bombea (`bombeo`, `hz`) y aro de luz.
// - `EspectroHz`: eje de 0 a `maxHz` con picos (25, 50 Hz…), banda de rango sombreada y revelado con `avance`.
// - `PlataformaVibracion`: plataforma médica de vibración de cuerpo entero (de perfil) con pantalla (`lectura`).
// - `Temblor`: micro-temblor de 2–3 px sincronizado a una frecuencia (envuelve cualquier cosa).
// Todo en px de pantalla (1080×1920); lo que es <g> se puede usar dentro de otro SVG.
import React, { useId } from "react";
import { useCurrentFrame } from "remotion";
import { FUENTE_TEXTO } from "../../marca/fuentes";
import { CURVA, lerp, limitar, ruido, tramoK } from "./animacion";

type P2 = [number, number];
const azar = (n: number) => {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};

// ---------------------------------------------------------------------------------------------
// Osciloscopio
// ---------------------------------------------------------------------------------------------
export const Osciloscopio: React.FC<{
  x: number;
  y: number; // centro
  ancho?: number;
  alto?: number;
  ciclos?: number; // ondas completas visibles (p. ej. 3 = 25 Hz, 6 = 50 Hz)
  velocidad?: number; // avance de la onda por cuadro (rad)
  amplitud?: number; // 0..1
  color?: string;
  lectura?: string; // texto grande (arriba a la derecha)
  titulo?: string; // texto chico (arriba a la izquierda)
  encendido?: number; // 0..1 la traza se dibuja de izquierda a derecha
  ruidoSenal?: number; // 0..1 imperfección de la traza
  o?: number;
}> = ({ x, y, ancho = 760, alto = 340, ciclos = 3, velocidad = 0.55, amplitud = 0.8, color = "#FFC53D", lectura, titulo, encendido = 1, ruidoSenal = 0.15, o = 1 }) => {
  const f = useCurrentFrame();
  const id = useId().replace(/:/g, "");
  const m = 26; // marco
  const W = ancho - 2 * m, H = alto - 2 * m;
  const N = 160;
  const traza = (fase: number) =>
    Array.from({ length: Math.max(2, Math.round(N * encendido)) }, (_, i) => {
      const u = i / (N - 1);
      const v = Math.sin(u * ciclos * Math.PI * 2 - fase) + ruidoSenal * 0.18 * Math.sin(u * 53 + f * 0.9) * Math.sin(u * 17 - f * 0.4);
      return `${(u * W).toFixed(1)},${(H / 2 - v * amplitud * H * 0.4).toFixed(1)}`;
    }).join(" ");
  const fase = f * velocidad;
  return (
    <div style={{ position: "absolute", left: x - ancho / 2, top: y - alto / 2, width: ancho, height: alto, opacity: o, pointerEvents: "none" }}>
      <svg width={ancho} height={alto} style={{ overflow: "visible" }}>
        <defs>
          <linearGradient id={`${id}-m`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#3A4356" />
            <stop offset="100%" stopColor="#151A25" />
          </linearGradient>
          <radialGradient id={`${id}-p`} cx="50%" cy="50%" r="70%">
            <stop offset="0%" stopColor="#0B2A22" />
            <stop offset="100%" stopColor="#030C0A" />
          </radialGradient>
          <filter id={`${id}-g`} x="-20%" y="-50%" width="140%" height="200%">
            <feGaussianBlur stdDeviation="7" />
          </filter>
        </defs>
        <rect x={0} y={0} width={ancho} height={alto} rx={34} fill={`url(#${id}-m)`} stroke="#7C879C" strokeWidth={3} />
        <rect x={m - 6} y={m - 6} width={W + 12} height={H + 12} rx={20} fill="#05070C" />
        <g transform={`translate(${m} ${m})`}>
          <rect width={W} height={H} rx={16} fill={`url(#${id}-p)`} />
          {Array.from({ length: 11 }, (_, i) => (
            <line key={`v${i}`} x1={(W * i) / 10} y1={0} x2={(W * i) / 10} y2={H} stroke="#2E7A62" strokeWidth={i === 5 ? 2.5 : 1.2} opacity={i === 5 ? 0.55 : 0.3} />
          ))}
          {Array.from({ length: 7 }, (_, i) => (
            <line key={`h${i}`} x1={0} y1={(H * i) / 6} x2={W} y2={(H * i) / 6} stroke="#2E7A62" strokeWidth={i === 3 ? 2.5 : 1.2} opacity={i === 3 ? 0.55 : 0.3} />
          ))}
          {/* persistencia del fósforo */}
          <polyline points={traza(fase - 0.9)} fill="none" stroke={color} strokeWidth={3} opacity={0.12} />
          <polyline points={traza(fase - 0.45)} fill="none" stroke={color} strokeWidth={3} opacity={0.22} />
          <polyline points={traza(fase)} fill="none" stroke={color} strokeWidth={16} opacity={0.55} filter={`url(#${id}-g)`} />
          <polyline points={traza(fase)} fill="none" stroke={color} strokeWidth={6} strokeLinejoin="round" />
          <polyline points={traza(fase)} fill="none" stroke="#FFFBEA" strokeWidth={2} strokeLinejoin="round" opacity={0.9} />
          <rect width={W} height={H} rx={16} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth={2} />
          <path d={`M 12 12 Q ${W * 0.4} 0 ${W - 12} 18`} stroke="rgba(255,255,255,0.10)" strokeWidth={10} fill="none" strokeLinecap="round" />
        </g>
        {/* perillas */}
        {[0.16, 0.5, 0.84].map((u) => (
          <g key={u} transform={`translate(${ancho * u} ${alto - 8})`}>
            <circle r={9} fill="#20242F" stroke="#8C96AA" strokeWidth={2} />
          </g>
        ))}
      </svg>
      {titulo && (
        <div style={{ position: "absolute", left: m + 18, top: m + 10, fontFamily: FUENTE_TEXTO, fontWeight: 800, fontSize: 26, color: "#7FE8C0", letterSpacing: 2 }}>{titulo}</div>
      )}
      {lectura && (
        <div style={{ position: "absolute", right: m + 18, top: m + 6, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 54, color, textShadow: `0 0 18px ${color}`, fontVariantNumeric: "tabular-nums" }}>{lectura}</div>
      )}
    </div>
  );
};

// ---------------------------------------------------------------------------------------------
// Onda expansiva (onda de choque) — una sola (`cada` = 0) o un tren de ondas
// ---------------------------------------------------------------------------------------------
export const OndaExpansiva: React.FC<{
  x: number;
  y: number;
  desde: number;
  hasta?: number; // deja de emitir
  cada?: number; // frames entre ondas (0 = una sola)
  duracion?: number; // frames que vive cada onda
  radio?: number;
  color?: string; // "r,g,b"
  grosor?: number;
  achatado?: number; // 1 = círculo; < 1 = elipse (en perspectiva)
}> = ({ x, y, desde, hasta = 1e9, cada = 0, duracion = 26, radio = 900, color = "255,197,61", grosor = 22, achatado = 1 }) => {
  const f = useCurrentFrame();
  const id = useId().replace(/:/g, "");
  if (f < desde) return null;
  const nacimientos: number[] = [];
  if (cada <= 0) nacimientos.push(desde);
  else for (let k = Math.max(0, Math.floor((f - desde - duracion) / cada)); desde + k * cada <= Math.min(f, hasta); k++) nacimientos.push(desde + k * cada);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none" }}>
      <defs>
        <filter id={`${id}-b`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="14" />
        </filter>
      </defs>
      {nacimientos.map((n) => {
        const t = (f - n) / duracion;
        if (t < 0 || t > 1) return null;
        const r = radio * CURVA.entra(t);
        const a = Math.pow(1 - t, 1.4);
        const g = grosor * (1 - 0.6 * t);
        return (
          <g key={n} transform={`translate(${x} ${y}) scale(1 ${achatado})`}>
            <circle r={r} fill="none" stroke={`rgba(${color},${0.55 * a})`} strokeWidth={g * 2.6} filter={`url(#${id}-b)`} />
            <circle r={r} fill="none" stroke={`rgba(${color},${0.95 * a})`} strokeWidth={g} />
            <circle r={r} fill="none" stroke={`rgba(255,250,230,${0.85 * a})`} strokeWidth={g * 0.25} />
            <circle r={r * 0.82} fill="none" stroke={`rgba(${color},${0.35 * a})`} strokeWidth={g * 0.3} />
          </g>
        );
      })}
    </svg>
  );
};

// ---------------------------------------------------------------------------------------------
// Chispas de soldadura
// ---------------------------------------------------------------------------------------------
export const Chispas: React.FC<{
  x: number;
  y: number;
  desde: number;
  hasta: number;
  porCuadro?: number;
  vida?: number;
  velocidad?: number;
  gravedad?: number;
  angulo?: [number, number]; // grados (0 = derecha, −90 = arriba)
  color?: string;
  destello?: number; // tamaño del destello en el origen (0 = sin)
  semilla?: number;
}> = ({ x, y, desde, hasta, porCuadro = 5, vida = 16, velocidad = 24, gravedad = 1.7, angulo = [-170, -10], color = "#FFB52E", destello = 60, semilla = 1 }) => {
  const f = useCurrentFrame();
  const id = useId().replace(/:/g, "");
  if (f < desde || f > hasta + vida) return null;
  const items: React.ReactNode[] = [];
  const k0 = Math.max(0, Math.floor((f - desde - vida) * porCuadro));
  const k1 = Math.floor((Math.min(f, hasta) - desde) * porCuadro);
  for (let k = k0; k <= k1; k++) {
    const nace = desde + k / porCuadro;
    const edad = f - nace;
    if (edad < 0 || edad > vida) continue;
    const r1 = azar(k * 3.1 + semilla), r2 = azar(k * 7.7 + semilla * 2), r3 = azar(k * 1.3 + semilla * 5);
    const ang = ((angulo[0] + (angulo[1] - angulo[0]) * r1) * Math.PI) / 180;
    const v = velocidad * (0.35 + 0.9 * r2);
    const pos = (a: number): P2 => [x + Math.cos(ang) * v * a, y + Math.sin(ang) * v * a + 0.5 * gravedad * a * a];
    const p = pos(edad), q = pos(Math.max(0, edad - 1.6));
    const vivo = 1 - edad / vida;
    items.push(
      <g key={k} opacity={vivo}>
        <line x1={q[0]} y1={q[1]} x2={p[0]} y2={p[1]} stroke={color} strokeWidth={5 + 3 * r3} strokeLinecap="round" />
        <line x1={q[0]} y1={q[1]} x2={p[0]} y2={p[1]} stroke="#FFFBE6" strokeWidth={2} strokeLinecap="round" />
      </g>,
    );
  }
  const brilla = f <= hasta ? 0.75 + 0.25 * Math.sin(f * 2.3) : Math.max(0, 1 - (f - hasta) / 6);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none" }}>
      <defs>
        <radialGradient id={`${id}-d`}>
          <stop offset="0%" stopColor="#FFFFFF" stopOpacity={1} />
          <stop offset="25%" stopColor="#FFF1B8" stopOpacity={0.9} />
          <stop offset="60%" stopColor={color} stopOpacity={0.35} />
          <stop offset="100%" stopColor={color} stopOpacity={0} />
        </radialGradient>
      </defs>
      {destello > 0 && <circle cx={x} cy={y} r={destello * brilla} fill={`url(#${id}-d)`} />}
      <g style={{ filter: `drop-shadow(0 0 6px ${color})` }}>{items}</g>
    </svg>
  );
};

// ---------------------------------------------------------------------------------------------
// Subwoofer
// ---------------------------------------------------------------------------------------------
export const SubwooferG: React.FC<{ tam?: number; bombeo?: number; hz?: number; luz?: number; colorLuz?: string; f: number }> = ({ tam = 300, bombeo = 0, hz = 25, luz = 0, colorLuz = "#FFC53D", f }) => {
  const id = useId().replace(/:/g, "");
  const w = tam, h = tam * 1.18;
  const R = tam * 0.38;
  // a 30 fps una onda de 25–50 Hz no se ve: se representa un bombeo lento pero marcado (≈ hz/10 por segundo)
  const ciclo = Math.sin((f / 30) * (hz / 10) * Math.PI * 2);
  const empuje = bombeo * ciclo;
  const s = 1 + 0.07 * empuje;
  const cy = -h * 0.08;
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-c`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#2E3340" />
          <stop offset="100%" stopColor="#12151C" />
        </linearGradient>
        <radialGradient id={`${id}-k`} cx="45%" cy="40%" r="65%">
          <stop offset="0%" stopColor="#5A6172" />
          <stop offset="70%" stopColor="#262B36" />
          <stop offset="100%" stopColor="#14171E" />
        </radialGradient>
        <radialGradient id={`${id}-d`} cx="40%" cy="35%" r="70%">
          <stop offset="0%" stopColor="#8A93A6" />
          <stop offset="100%" stopColor="#2A2F3A" />
        </radialGradient>
      </defs>
      <ellipse cx={0} cy={h / 2 + 8} rx={w * 0.55} ry={14} fill="rgba(0,0,0,0.45)" />
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={tam * 0.06} fill={`url(#${id}-c)`} stroke="#4A5164" strokeWidth={4} />
      {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => (
        <circle key={i} cx={a * (w / 2 - tam * 0.07)} cy={b * (h / 2 - tam * 0.07)} r={tam * 0.018} fill="#7A8296" />
      ))}
      {/* aro de luz */}
      {luz > 0.01 && <circle cx={0} cy={cy} r={R * 1.12} fill="none" stroke={colorLuz} strokeWidth={tam * 0.025} opacity={luz} style={{ filter: `drop-shadow(0 0 ${12 * luz}px ${colorLuz})` }} />}
      <circle cx={0} cy={cy} r={R * 1.06} fill="#0B0D12" />
      <g transform={`translate(0 ${cy}) scale(${s})`}>
        <circle r={R} fill="#1A1D24" stroke="#3A404E" strokeWidth={tam * 0.03} />
        <circle r={R * 0.86} fill={`url(#${id}-k)`} />
        {[0.7, 0.55].map((k) => (
          <circle key={k} r={R * k} fill="none" stroke="rgba(255,255,255,0.07)" strokeWidth={2} />
        ))}
        <circle r={R * 0.3} fill={`url(#${id}-d)`} />
        <ellipse cx={-R * 0.08} cy={-R * 0.1} rx={R * 0.12} ry={R * 0.07} fill="rgba(255,255,255,0.25)" />
      </g>
      {/* puerto de graves */}
      <rect x={-w * 0.3} y={h * 0.32} width={w * 0.6} height={h * 0.07} rx={h * 0.035} fill="#07080B" stroke="#3A404E" strokeWidth={2} />
    </g>
  );
};
export const Subwoofer: React.FC<{ x: number; y: number; tam?: number; bombeo?: number; hz?: number; luz?: number; colorLuz?: string }> = ({ x, y, tam = 300, ...p }) => {
  const f = useCurrentFrame();
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none" }}>
      <g transform={`translate(${x} ${y})`}>
        <SubwooferG tam={tam} f={f} {...p} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------------------------------------
// Espectro en Hz
// ---------------------------------------------------------------------------------------------
export type PicoHz = { hz: number; alto: number; color?: string; etiqueta?: string; aparece?: number; dx?: number; dy?: number };
export const EspectroHz: React.FC<{
  x: number;
  y: number; // esquina superior izquierda del gráfico
  ancho?: number;
  alto?: number;
  maxHz?: number;
  marcas?: number[];
  picos: PicoHz[];
  rango?: [number, number] | null;
  rangoO?: number; // 0..1 sombreado del rango
  rangoTexto?: string;
  avance?: number;
  color?: string;
  o?: number;
}> = ({ x, y, ancho = 900, alto = 420, maxHz = 200, marcas = [0, 25, 50, 100, 150, 200], picos, rango = null, rangoO = 0, rangoTexto, avance = 1, color = "#FFC53D", o = 1 }) => {
  const f = useCurrentFrame();
  const id = useId().replace(/:/g, "");
  const pl = 30, pb = 70; // margen izquierdo y de abajo (eje)
  const W = ancho - pl - 20, H = alto - pb - 20;
  const X = (hz: number) => pl + (hz / maxHz) * W;
  const N = 220;
  const valor = (hz: number) => {
    let v = 0.05 + 0.03 * Math.abs(Math.sin(hz * 0.9 + f * 0.3));
    for (const p of picos) {
      const a = (p.aparece ?? 1) * p.alto * (0.94 + 0.06 * Math.sin(f * 0.8 + p.hz));
      v += a * Math.exp(-Math.pow((hz - p.hz) / 4.5, 2)) + a * 0.18 * Math.exp(-Math.pow((hz - 2 * p.hz) / 6, 2));
    }
    return Math.min(1, v);
  };
  const hasta = maxHz * limitar(avance);
  const pts: string[] = [];
  for (let i = 0; i <= N; i++) {
    const hz = (i / N) * hasta;
    pts.push(`${X(hz).toFixed(1)},${(20 + H - valor(hz) * H).toFixed(1)}`);
  }
  const area = `M ${X(0)} ${20 + H} L ${pts.join(" L ")} L ${X(hasta)} ${20 + H} Z`;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: ancho, height: alto, opacity: o, pointerEvents: "none" }}>
      <svg width={ancho} height={alto} style={{ overflow: "visible" }}>
        <defs>
          <linearGradient id={`${id}-a`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={color} stopOpacity={0.75} />
            <stop offset="100%" stopColor={color} stopOpacity={0.05} />
          </linearGradient>
        </defs>
        <rect x={0} y={0} width={ancho} height={alto} rx={28} fill="rgba(8,14,28,0.88)" stroke="rgba(143,227,255,0.35)" strokeWidth={3} />
        {rango && rangoO > 0.01 && (
          <g opacity={rangoO}>
            <rect x={X(rango[0])} y={20} width={(X(rango[1]) - X(rango[0])) * Math.min(1, rangoO * 1.4)} height={H} fill="rgba(143,227,255,0.13)" stroke="rgba(143,227,255,0.6)" strokeWidth={3} strokeDasharray="10 8" />
          </g>
        )}
        {marcas.map((m) => (
          <g key={m}>
            <line x1={X(m)} y1={20} x2={X(m)} y2={20 + H} stroke="rgba(255,255,255,0.08)" strokeWidth={2} />
            <line x1={X(m)} y1={20 + H} x2={X(m)} y2={20 + H + 12} stroke="#AFC0D8" strokeWidth={3} />
          </g>
        ))}
        <line x1={pl} y1={20 + H} x2={pl + W} y2={20 + H} stroke="#AFC0D8" strokeWidth={4} />
        <path d={area} fill={`url(#${id}-a)`} />
        <polyline points={pts.join(" ")} fill="none" stroke={color} strokeWidth={5} strokeLinejoin="round" style={{ filter: `drop-shadow(0 0 8px ${color})` }} />
      </svg>
      {marcas.map((m) => (
        <div key={m} style={{ position: "absolute", left: X(m), top: 20 + H + 16, translate: "-50% 0", fontFamily: FUENTE_TEXTO, fontWeight: 800, fontSize: 28, color: "#C9D6EA" }}>{m}</div>
      ))}
      <div style={{ position: "absolute", left: pl + W + 8, top: 20 + H - 20, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 28, color: "#8FE3FF" }}>Hz</div>
      {picos.map((p) =>
        p.etiqueta && (p.aparece ?? 1) > 0.05 ? (
          <div key={p.hz} style={{ position: "absolute", left: X(p.hz) + (p.dx ?? 0), top: 20 + H - valor(p.hz) * H - 16 + (p.dy ?? 0), translate: "-50% -100%", opacity: limitar((p.aparece ?? 1) * 1.5), scale: String(0.7 + 0.3 * limitar(p.aparece ?? 1)), fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 40, color: "#0A1220", background: p.color ?? color, padding: "4px 16px", borderRadius: 999, whiteSpace: "nowrap", boxShadow: `0 0 22px ${p.color ?? color}` }}>
            {p.etiqueta}
          </div>
        ) : null,
      )}
      {rango && rangoTexto && rangoO > 0.05 && (
        <div style={{ position: "absolute", left: (X(rango[0]) + X(rango[1])) / 2, top: 34, translate: "-50% 0", opacity: rangoO, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 32, color: "#8FE3FF", whiteSpace: "nowrap", textShadow: "0 3px 10px rgba(0,0,0,0.8)" }}>{rangoTexto}</div>
      )}
    </div>
  );
};

// ---------------------------------------------------------------------------------------------
// Plataforma de vibración (terapia de vibración de cuerpo entero), de perfil. (x, y) = centro de la base en el piso.
// ---------------------------------------------------------------------------------------------
export const PlataformaVibracionG: React.FC<{ f: number; vibra?: number; lectura?: string; encendida?: number; color?: string }> = ({ f, vibra = 0, lectura = "", encendida = 1, color = "#8FE3FF" }) => {
  const id = useId().replace(/:/g, "");
  const dy = vibra * 3 * Math.sin(f * 2.1);
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-b`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#E9EEF6" />
          <stop offset="100%" stopColor="#9AA6BA" />
        </linearGradient>
        <linearGradient id={`${id}-c`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#C7D0DE" />
          <stop offset="100%" stopColor="#7D889C" />
        </linearGradient>
      </defs>
      <ellipse cx={0} cy={4} rx={250} ry={16} fill="rgba(0,0,0,0.35)" />
      {/* columna y consola */}
      <path d="M 150 -70 L 205 -470 L 232 -466 L 182 -70 Z" fill={`url(#${id}-c)`} stroke="#5E6A80" strokeWidth={3} />
      <g transform="translate(222 -500) rotate(-12)">
        <rect x={-95} y={-52} width={190} height={104} rx={20} fill="#2B3242" stroke="#8C98AE" strokeWidth={4} />
        <rect x={-78} y={-36} width={156} height={72} rx={10} fill="#04121A" />
        <rect x={-78} y={-36} width={156} height={72} rx={10} fill={color} opacity={0.12 * encendida} />
        <text x={0} y={12} textAnchor="middle" fontFamily={FUENTE_TEXTO} fontWeight={900} fontSize={34} fill={color} opacity={encendida} style={{ filter: `drop-shadow(0 0 8px ${color})` }}>
          {lectura}
        </text>
        <path d="M -150 -40 Q -170 -80 -130 -86 L 130 -86 Q 170 -80 150 -40" fill="none" stroke="#8C98AE" strokeWidth={14} strokeLinecap="round" />
      </g>
      {/* base */}
      <rect x={-240} y={-62} width={480} height={58} rx={26} fill="#3C4558" stroke="#1E2431" strokeWidth={3} />
      <rect x={-224} y={-8} width={60} height={12} rx={6} fill="#1E2431" />
      <rect x={164} y={-8} width={60} height={12} rx={6} fill="#1E2431" />
      {/* plancha que vibra */}
      <g transform={`translate(0 ${dy})`}>
        <rect x={-230} y={-92} width={420} height={34} rx={14} fill={`url(#${id}-b)`} stroke="#6E7A90" strokeWidth={3} />
        <rect x={-200} y={-86} width={360} height={8} rx={4} fill="rgba(0,0,0,0.12)" />
      </g>
      {vibra > 0.05 &&
        [-1, 1].map((l) => (
          <g key={l} opacity={vibra * (0.5 + 0.5 * Math.sin(f * 1.3))} stroke={color} strokeWidth={4} strokeLinecap="round" fill="none">
            <path d={`M ${l * 262} -95 q ${l * 10} 14 0 28 q ${-l * 10} 14 0 28`} />
            <path d={`M ${l * 286} -100 q ${l * 12} 18 0 36 q ${-l * 12} 18 0 36`} opacity={0.6} />
          </g>
        ))}
    </g>
  );
};
export const PlataformaVibracion: React.FC<{ x: number; y: number; escala?: number; vibra?: number; lectura?: string; encendida?: number; color?: string }> = ({ x, y, escala = 1, ...p }) => {
  const f = useCurrentFrame();
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none" }}>
      <g transform={`translate(${x} ${y}) scale(${escala})`}>
        <PlataformaVibracionG f={f} {...p} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------------------------------------
// Micro-temblor sincronizado al grave (2–3 px)
// ---------------------------------------------------------------------------------------------
export const Temblor: React.FC<{ amplitud?: number; hz?: number; activo?: number; semilla?: number; children: React.ReactNode }> = ({ amplitud = 3, hz = 25, activo = 1, semilla = 2, children }) => {
  const f = useCurrentFrame();
  // a 30 fps se muestrea el seno de la frecuencia: queda un temblor nervioso, no un vaivén
  const dy = activo * amplitud * Math.sin(f * (hz / 30) * Math.PI * 2 + 0.7);
  const dx = activo * amplitud * 0.6 * ruido(f, semilla, 9);
  return <div style={{ position: "absolute", inset: 0, translate: `${dx.toFixed(2)}px ${dy.toFixed(2)}px` }}>{children}</div>;
};

// Alterna con suavidad entre dos valores cada `periodo` cuadros (p. ej. 25 ↔ 50 Hz en el osciloscopio).
export const alternar = (f: number, a: number, b: number, periodo = 24, transicion = 6) => {
  const fase = ((f % (2 * periodo)) + 2 * periodo) % (2 * periodo);
  const u = fase < periodo ? tramoK(fase, periodo - transicion, periodo) : 1 - tramoK(fase, 2 * periodo - transicion, 2 * periodo);
  return { valor: lerp(a, b, u), u, enB: u > 0.5 };
};
