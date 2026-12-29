// MosquitoShield (reutilizable): mosquitos estilizados (tipo Aedes, con rayas blancas) que vuelan hacia un punto y
// rebotan contra un escudo/halo brillante. `activo` 0..1 enciende el escudo: con 0 los mosquitos llegan hasta la cabeza;
// con 1 rebotan en el borde con chispa y onda. Sirve para repelentes, defensas químicas, burbujas protectoras.
// Todo en px de pantalla; determinista por cuadro.
import React from "react";
import { useCurrentFrame } from "remotion";
import { FUENTE_TEXTO } from "../../marca/fuentes";
import { CURVA, lerp } from "./animacion";

type P2 = [number, number];

// Mosquito de perfil, mirando a la derecha (rot gira). `aleteo` = fase de las alas.
export const Mosquito: React.FC<{ x: number; y: number; tam?: number; rot?: number; aleteo: number; o?: number; voltear?: boolean }> = ({ x, y, tam = 1, rot = 0, aleteo, o = 1, voltear = false }) => {
  const ala = 0.35 + 0.65 * Math.abs(Math.sin(aleteo));
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${tam * (voltear ? -1 : 1)} ${tam})`} opacity={o}>
      {/* patas largas */}
      <g stroke="#2A2A30" strokeWidth={1.6} fill="none" strokeLinecap="round">
        <path d="M -2 4 l -10 12 l -6 10 M 2 5 l -2 14 l -4 12 M 6 4 l 8 12 l 10 8" />
      </g>
      {/* alas translúcidas */}
      <ellipse cx={-6} cy={-9 * ala} rx={16} ry={6 * ala} transform={`rotate(-18 -6 ${-9 * ala})`} fill="rgba(210,235,255,0.55)" stroke="rgba(160,190,220,0.9)" strokeWidth={1} />
      <ellipse cx={-2} cy={-7 * ala} rx={13} ry={5 * ala} transform={`rotate(-8 -2 ${-7 * ala})`} fill="rgba(225,242,255,0.45)" stroke="rgba(160,190,220,0.8)" strokeWidth={1} />
      {/* abdomen con bandas blancas */}
      <path d="M -4 0 C -14 -2 -28 0 -34 6 C -28 8 -14 6 -4 4 Z" fill="#26262C" />
      <path d="M -12 -1 l 0 6 M -20 -1 l 1 7 M -27 1 l 1 6" stroke="#EDEDF2" strokeWidth={1.8} />
      {/* tórax y cabeza */}
      <ellipse cx={2} cy={1} rx={7} ry={5.5} fill="#2E2E35" />
      <path d="M -1 -3 l 5 0" stroke="#F4F4F8" strokeWidth={1.6} strokeLinecap="round" />
      <circle cx={10} cy={2} r={3.6} fill="#1E1E24" />
      {/* trompa */}
      <path d="M 13 3 L 26 8" stroke="#1E1E24" strokeWidth={1.6} strokeLinecap="round" />
    </g>
  );
};

export const MosquitoShield: React.FC<{
  centro: P2; // centro del escudo (cara/cabeza)
  radio: number; // radio horizontal del escudo (px)
  achatado?: number; // ry = radio·achatado
  activo: number; // 0..1 escudo encendido
  desde?: number; // cuadro en que empiezan a llegar mosquitos
  cantidad?: number;
  color?: string; // "r,g,b"
  etiqueta?: string; // cartel sobre el escudo (aparece con el escudo)
  tamMosquito?: number;
  semilla?: number;
}> = ({ centro, radio, achatado = 0.9, activo, desde = 0, cantidad = 7, color = "120,240,120", etiqueta, tamMosquito = 1.5, semilla = 1 }) => {
  const f = useCurrentFrame();
  const t = f - desde;
  const ry = radio * achatado;
  const act = Math.max(0, Math.min(1, activo));
  const impactos: { p: P2; edad: number }[] = [];
  const bichos: React.ReactNode[] = [];
  for (let i = 0; i < cantidad; i++) {
    const T = 46 + ((i * 17 + semilla * 7) % 26);
    const inicio = i * 9;
    if (t < inicio) continue;
    const ciclo = (t - inicio) / T;
    const u = ciclo % 1;
    const th = (-150 + ((i * 97 + semilla * 31) % 300)) * (Math.PI / 180); // ángulo de llegada (evita la franja de abajo)
    const lejos = radio * 2.6;
    const choque = lerp(0.42, 1.02, act); // con escudo, rebotan en el borde; sin escudo, llegan a la cabeza
    let r: number, desvio = 0, giro = 0;
    if (u < 0.55) {
      r = lerp(lejos, choque * radio, CURVA.entra(u / 0.55));
      desvio = Math.sin(u * 20 + i) * 0.08;
    } else {
      const v = (u - 0.55) / 0.45;
      r = lerp(choque * radio, lejos, CURVA.sale(v));
      desvio = (i % 2 ? 1 : -1) * 0.55 * CURVA.sale(v) * act;
      giro = act * v * 540 * (i % 2 ? 1 : -1);
    }
    const a = th + desvio;
    const x = centro[0] + Math.cos(a) * r, y = centro[1] + Math.sin(a) * r * achatado + Math.sin(t / 3 + i) * 4;
    const haciaCentro = (Math.atan2(centro[1] - y, centro[0] - x) * 180) / Math.PI;
    const voltear = Math.cos((haciaCentro * Math.PI) / 180) < 0;
    const rot = voltear ? haciaCentro - 180 : haciaCentro;
    const edadChoque = (u - 0.55) * T;
    if (act > 0.3 && edadChoque >= 0 && edadChoque < 12) impactos.push({ p: [centro[0] + Math.cos(th) * radio, centro[1] + Math.sin(th) * ry], edad: edadChoque });
    const aparece = Math.min(1, (t - inicio) / 6);
    bichos.push(<Mosquito key={i} x={x} y={y} tam={tamMosquito} rot={rot * (voltear ? -1 : 1) + giro} aleteo={f * 2.6 + i} voltear={voltear} o={aparece} />);
  }
  const pul = 0.5 + 0.5 * Math.sin(f / 7);
  return (
    <>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}>
        <defs>
          <radialGradient id={`escudo-${semilla}`} cx="50%" cy="50%" r="50%">
            <stop offset="55%" stopColor={`rgba(${color},0)`} />
            <stop offset="88%" stopColor={`rgba(${color},${0.22 + 0.08 * pul})`} />
            <stop offset="100%" stopColor={`rgba(${color},${0.5 + 0.1 * pul})`} />
          </radialGradient>
          <filter id={`escudo-blur-${semilla}`}><feGaussianBlur stdDeviation="6" /></filter>
        </defs>
        {act > 0.01 && (
          <g opacity={act} style={{ mixBlendMode: "screen" }}>
            <ellipse cx={centro[0]} cy={centro[1]} rx={radio * (0.96 + 0.04 * act)} ry={ry * (0.96 + 0.04 * act)} fill={`url(#escudo-${semilla})`} />
            <ellipse cx={centro[0]} cy={centro[1]} rx={radio} ry={ry} fill="none" stroke={`rgba(${color},0.9)`} strokeWidth={10} filter={`url(#escudo-blur-${semilla})`} />
            <ellipse cx={centro[0]} cy={centro[1]} rx={radio} ry={ry} fill="none" stroke={`rgba(235,255,225,0.95)`} strokeWidth={3} strokeDasharray="26 16" strokeDashoffset={-f * 3} />
            <ellipse cx={centro[0]} cy={centro[1]} rx={radio * (0.8 + 0.06 * pul)} ry={ry * (0.8 + 0.06 * pul)} fill="none" stroke={`rgba(${color},0.35)`} strokeWidth={3} />
          </g>
        )}
        {impactos.map((im, k) => {
          const e = im.edad / 12;
          return (
            <g key={k} opacity={1 - e}>
              <circle cx={im.p[0]} cy={im.p[1]} r={10 + 50 * e} fill="none" stroke={`rgba(${color},0.9)`} strokeWidth={5 * (1 - e) + 1} />
              {[0, 60, 120, 180, 240, 300].map((g) => (
                <line key={g} x1={im.p[0] + Math.cos((g * Math.PI) / 180) * (8 + 26 * e)} y1={im.p[1] + Math.sin((g * Math.PI) / 180) * (8 + 26 * e)} x2={im.p[0] + Math.cos((g * Math.PI) / 180) * (16 + 40 * e)} y2={im.p[1] + Math.sin((g * Math.PI) / 180) * (16 + 40 * e)} stroke="#F4FFE8" strokeWidth={4} strokeLinecap="round" />
              ))}
            </g>
          );
        })}
        {bichos}
      </svg>
      {etiqueta && act > 0.05 && (
        <div style={{ position: "absolute", left: centro[0], top: centro[1] - ry - 70, translate: "-50% -50%", scale: String(0.7 + 0.3 * CURVA.rebote(Math.min(1, act))), opacity: Math.min(1, act * 1.5), padding: "12px 30px", borderRadius: 999, background: "rgba(10,18,32,0.92)", border: `5px solid rgb(${color})`, boxShadow: `0 0 34px rgba(${color},0.6)`, fontFamily: FUENTE_TEXTO, fontWeight: 900, fontSize: 46, color: "#F4FFE8", whiteSpace: "nowrap" }}>
          {etiqueta}
        </div>
      )}
    </>
  );
};
