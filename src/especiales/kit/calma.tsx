// Piezas para escenas serenas y emotivas (duelo, ternura, recuerdo): ventana al atardecer, luz cálida que entra
// y ondas de voz que viajan de una boca a una oreja. Todo por frames y por props; sin textos del guion.
import React from "react";
import { useCurrentFrame } from "remotion";
import { ruido } from "./animacion";

type P2 = [number, number];

// Ventana grande al atardecer: cielo durazno → lila, sol bajo con halo, techos y árboles en silueta,
// pájaros lejanos, visillo que se mueve apenas, marco de madera y alféizar. (x, y) = esquina superior izquierda.
// `sol` 0 = sol en el horizonte … 1 = sol alto; `cortinas` color de las cortinas laterales (null = sin cortinas).
export const VentanaAtardecer: React.FC<{ x: number; y: number; ancho?: number; alto?: number; sol?: number; cortinas?: string | null; visillo?: number; pajaros?: boolean }> = ({
  x,
  y,
  ancho = 520,
  alto = 680,
  sol = 0.35,
  cortinas = "#C98A6B",
  visillo = 0.5,
  pajaros = true,
}) => {
  const f = useCurrentFrame();
  const mueve = ruido(f, 31, 0.35) * 6;
  const hz = alto * 0.7; // línea del horizonte dentro del vidrio
  const solY = hz - 30 - sol * alto * 0.4;
  const solX = ancho * 0.62;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: ancho, height: alto }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 10, overflow: "hidden", border: "16px solid #6B4A36", boxShadow: "0 16px 34px rgba(40,20,10,0.4), inset 0 0 30px rgba(60,30,10,0.35)" }}>
        <svg width={ancho} height={alto} style={{ position: "absolute", left: -16, top: -16 }}>
          <defs>
            <linearGradient id="va-cielo" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#8E7CC3" />
              <stop offset="38%" stopColor="#E9A3A0" />
              <stop offset="68%" stopColor="#FFC08A" />
              <stop offset="100%" stopColor="#FFE2A8" />
            </linearGradient>
            <radialGradient id="va-halo">
              <stop offset="0%" stopColor="#FFF4D6" stopOpacity={0.95} />
              <stop offset="30%" stopColor="#FFD58A" stopOpacity={0.55} />
              <stop offset="100%" stopColor="#FFB070" stopOpacity={0} />
            </radialGradient>
          </defs>
          <rect x={0} y={0} width={ancho} height={alto} fill="url(#va-cielo)" />
          {/* nubes finas teñidas */}
          {[0, 1, 2].map((i) => {
            const nx = ((i * 190 + f * (0.12 + i * 0.04)) % (ancho + 260)) - 130;
            return <ellipse key={i} cx={nx} cy={alto * (0.16 + i * 0.12)} rx={110 - i * 18} ry={12 - i * 2} fill="#FFD9C4" opacity={0.55 - i * 0.1} />;
          })}
          <circle cx={solX} cy={solY} r={ancho * 0.42} fill="url(#va-halo)" />
          <circle cx={solX} cy={solY} r={46} fill="#FFF1C9" />
          {/* árboles y techos en silueta */}
          <path d={`M 0 ${hz + 20} Q ${ancho * 0.1} ${hz - 40} ${ancho * 0.2} ${hz + 10} L ${ancho * 0.26} ${hz - 30} L ${ancho * 0.36} ${hz - 30} L ${ancho * 0.36} ${hz - 6} L ${ancho * 0.48} ${hz - 6} L ${ancho * 0.48} ${hz - 54} L ${ancho * 0.58} ${hz - 54} L ${ancho * 0.58} ${hz - 18} Q ${ancho * 0.72} ${hz - 70} ${ancho * 0.84} ${hz - 10} L ${ancho * 0.9} ${hz - 36} L ${ancho} ${hz - 36} L ${ancho} ${alto} L 0 ${alto} Z`} fill="#8A5A6E" opacity={0.85} />
          <path d={`M 0 ${hz + 60} Q ${ancho * 0.3} ${hz + 20} ${ancho * 0.55} ${hz + 50} T ${ancho} ${hz + 40} L ${ancho} ${alto} L 0 ${alto} Z`} fill="#6E4558" />
          {/* ventanitas encendidas */}
          {[0.5, 0.53, 0.51].map((k, i) => (
            <rect key={i} x={ancho * k + i * 14} y={hz - 44 + i * 12} width={7} height={9} fill="#FFE29A" opacity={0.6 + 0.3 * Math.sin(f / 30 + i)} />
          ))}
          {/* pájaros lejanos */}
          {pajaros &&
            [0, 1, 2].map((i) => {
              const px = ((f * (0.9 + i * 0.2) + i * 120) % (ancho + 200)) - 100;
              const py = alto * (0.22 + i * 0.05) + Math.sin(f / 18 + i) * 6;
              const ala = 5 + 3 * Math.sin(f / 4 + i * 2);
              return <path key={i} d={`M ${px - 9} ${py - ala} Q ${px - 4} ${py} ${px} ${py} Q ${px + 4} ${py} ${px + 9} ${py - ala}`} stroke="#5E3B4C" strokeWidth={2.4} fill="none" opacity={0.7} />;
            })}
          {/* visillo translúcido */}
          {visillo > 0 && (
            <path
              d={`M 0 0 L ${ancho * 0.3 + mueve} 0 Q ${ancho * 0.22 + mueve * 1.6} ${alto * 0.5} ${ancho * 0.28 + mueve * 2.2} ${alto} L 0 ${alto} Z`}
              fill="#FFF6EC"
              opacity={0.28 * visillo}
            />
          )}
        </svg>
        {/* cruz del marco */}
        <div style={{ position: "absolute", left: "50%", top: 0, bottom: 0, width: 14, translate: "-50% 0", background: "#6B4A36" }} />
        <div style={{ position: "absolute", top: "46%", left: 0, right: 0, height: 12, background: "#6B4A36" }} />
        <div style={{ position: "absolute", left: -30, top: -20, width: 80, height: alto * 1.4, rotate: "22deg", background: "rgba(255,255,255,0.08)" }} />
      </div>
      {cortinas && (
        <svg width={ancho + 160} height={alto + 90} viewBox={`-80 -40 ${ancho + 160} ${alto + 90}`} style={{ position: "absolute", left: -80, top: -40, overflow: "visible" }}>
          <rect x={-76} y={-36} width={ancho + 152} height={16} rx={8} fill="#4E3426" />
          <path d={`M -70 -24 L 40 -24 Q ${24 + mueve} ${alto * 0.5} ${4 + mueve * 1.4} ${alto + 40} L -70 ${alto + 40} Z`} fill={cortinas} />
          <path d={`M -40 -24 Q ${-46 + mueve} ${alto * 0.5} -42 ${alto + 40} M 0 -24 Q ${-6 + mueve} ${alto * 0.5} ${-8 + mueve} ${alto + 40}`} stroke="rgba(60,20,10,0.22)" strokeWidth={8} fill="none" />
          <path d={`M ${ancho + 70} -24 L ${ancho - 40} -24 Q ${ancho - 24 - mueve} ${alto * 0.5} ${ancho - 4 - mueve * 1.4} ${alto + 40} L ${ancho + 70} ${alto + 40} Z`} fill={cortinas} />
          <path d={`M ${ancho + 40} -24 Q ${ancho + 46 - mueve} ${alto * 0.5} ${ancho + 42} ${alto + 40} M ${ancho} -24 Q ${ancho + 6 - mueve} ${alto * 0.5} ${ancho + 8 - mueve} ${alto + 40}`} stroke="rgba(60,20,10,0.22)" strokeWidth={8} fill="none" />
        </svg>
      )}
      <div style={{ position: "absolute", left: -30, right: -30, bottom: -26, height: 22, borderRadius: 6, background: "#7A5640", boxShadow: "0 10px 16px rgba(40,20,10,0.35)" }} />
    </div>
  );
};

// Luz de atardecer que entra por una ventana: tinte cálido general, haz oblicuo hacia el piso y mancha de sol
// en el piso (donde suele echarse el gato). `ventana` = [x, y, ancho, alto]; `piso` = y del piso; `mancha` = centro x de
// la mancha de sol; `fuerza` 0..1 (0 = sin luz: sirve para que la luz se apague o baje).
export const LuzAtardecer: React.FC<{ ventana: [number, number, number, number]; piso: number; mancha?: number; fuerza?: number; color?: string }> = ({
  ventana,
  piso,
  mancha,
  fuerza = 1,
  color = "255,186,120",
}) => {
  const f = useCurrentFrame();
  const [vx, vy, vw, vh] = ventana;
  const k = fuerza * (1 + ruido(f, 13, 0.5) * 0.05);
  const mx = mancha ?? vx + vw * 0.5 + 220;
  const id = `luzat-${Math.round(vx)}-${Math.round(vy)}`;
  if (k <= 0.001) return null;
  return (
    <>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, pointerEvents: "none", mixBlendMode: "screen" }}>
        <defs>
          <linearGradient id={`${id}-h`} gradientUnits="userSpaceOnUse" x1={vx + vw / 2} y1={vy} x2={mx} y2={piso + 60}>
            <stop offset="0%" stopColor={`rgba(${color},${(0.34 * k).toFixed(3)})`} />
            <stop offset="100%" stopColor={`rgba(${color},${(0.08 * k).toFixed(3)})`} />
          </linearGradient>
          <radialGradient id={`${id}-m`}>
            <stop offset="0%" stopColor={`rgba(${color},${(0.42 * k).toFixed(3)})`} />
            <stop offset="100%" stopColor={`rgba(${color},0)`} />
          </radialGradient>
          <filter id={`${id}-b`} x="-30%" y="-30%" width="160%" height="160%">
            <feGaussianBlur stdDeviation="22" />
          </filter>
        </defs>
        {/* haz oblicuo desde el vidrio hasta el piso */}
        <path d={`M ${vx + 20} ${vy + 20} L ${vx + vw - 20} ${vy + 20} L ${mx + 300} ${piso + 50} L ${mx - 260} ${piso + 50} Z`} fill={`url(#${id}-h)`} filter={`url(#${id}-b)`} />
        {/* mancha de sol en el piso */}
        <ellipse cx={mx} cy={piso + 30} rx={340} ry={70} fill={`url(#${id}-m)`} />
      </svg>
      {/* tinte cálido de toda la escena */}
      <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: `radial-gradient(circle at ${vx + vw / 2}px ${vy + vh / 2}px, rgba(${color},${(0.22 * k).toFixed(3)}) 0%, rgba(${color},${(0.08 * k).toFixed(3)}) 45%, rgba(80,40,60,${(0.12 * k).toFixed(3)}) 100%)`, mixBlendMode: "soft-light" }} />
    </>
  );
};

// Ondas de voz que viajan de `de` (boca) a `a` (oreja): arcos «)))» que nacen en la boca, avanzan y se apagan al
// llegar. `calida` true = arcos gruesos de color con brillo (voz conocida); false = arcos grises y finos (voz extraña).
// `desde`/`hasta` = frames en que habla; `cada` = frames entre arcos; `apertura` = medio ángulo del arco (grados).
export const OndasVoz: React.FC<{ de: P2; a: P2; desde: number; hasta?: number; color?: string; calida?: boolean; cada?: number; viaje?: number; apertura?: number; grosor?: number; opacidad?: number }> = ({
  de,
  a,
  desde,
  hasta = 1e9,
  color,
  calida = true,
  cada = 9,
  viaje = 30,
  apertura = 32,
  grosor,
  opacidad = 1,
}) => {
  const f = useCurrentFrame();
  if (f < desde) return null;
  const col = color ?? (calida ? "255,196,140" : "175,188,206");
  const g = grosor ?? (calida ? 7 : 4);
  const dx = a[0] - de[0], dy = a[1] - de[1];
  const L = Math.hypot(dx, dy);
  const ang = (Math.atan2(dy, dx) * 180) / Math.PI;
  const arcos: React.ReactNode[] = [];
  const ultimo = Math.min(f, hasta);
  for (let n = Math.floor((ultimo - desde) / cada); n >= 0; n--) {
    const nace = desde + n * cada;
    const u = (f - nace) / viaje;
    if (u < 0 || u > 1) continue;
    const r = 24 + u * (L - 24);
    const o = Math.min(1, u * 5) * (1 - Math.max(0, (u - 0.75) / 0.25)) * opacidad;
    const t = (apertura * Math.PI) / 180;
    const p1: P2 = [r * Math.cos(-t), r * Math.sin(-t)];
    const p2: P2 = [r * Math.cos(t), r * Math.sin(t)];
    arcos.push(<path key={n} d={`M ${p1[0]} ${p1[1]} A ${r} ${r} 0 0 1 ${p2[0]} ${p2[1]}`} stroke={`rgba(${col},${o.toFixed(3)})`} strokeWidth={g * (1 - u * 0.35)} fill="none" strokeLinecap="round" />);
  }
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", filter: calida ? `drop-shadow(0 0 8px rgba(${col},0.7))` : undefined }}>
      <g transform={`translate(${de[0]} ${de[1]}) rotate(${ang})`}>{arcos}</g>
    </svg>
  );
};
