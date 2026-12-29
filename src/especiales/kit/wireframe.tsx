// Objetos «wireframe» (estética luminosa: líneas finas de luz, sin marcas ni detalles feos). Todos en px de pantalla con
// `x` centro y `y` = piso (donde se apoyan), `escala` 1 ≈ tamaño real al lado de un <Gato escala 1>, `color` "r,g,b".
// - `PasilloWire`: pasillo de noche visto de costado (piso con fuga, zócalo, marcos de puertas y un cuadro); `ancho` largo.
// - `SillonWire`: sillón de perfil (respaldo, brazo, almohadón, patas). `hunde` 0..1 = el almohadón se hunde (aterrizaje).
// - `BandejaWire`: bandeja sanitaria genérica en tres cuartos con piedritas de luz (sin marcas ni contenido).
// - `PlatoWire`: plato de comida de perfil que se llena de luz cálida con `llenado` 0..1.
// - `VaritaWire`: varita con hilo y pluma de luz; `punta`/`pluma` en px (la pluma cuelga del hilo) y `trayectoria` punteada.
import React from "react";
import { useCurrentFrame } from "remotion";
import { limitar } from "./animacion";

type P2 = [number, number];
type BaseWire = { x: number; y: number; escala?: number; color?: string; o?: number; brillo?: number };
const Svg: React.FC<{ children: React.ReactNode; o?: number }> = ({ children, o = 1 }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", opacity: o }}>
    {children}
  </svg>
);
// Trazo de luz: halo ancho + línea + núcleo blanco.
const Luz: React.FC<{ d: string; color: string; w?: number; o?: number; relleno?: string }> = ({ d, color, w = 3, o = 1, relleno }) => (
  <g opacity={o}>
    {relleno && <path d={d} fill={relleno} />}
    <path d={d} stroke={`rgba(${color},0.22)`} strokeWidth={w * 4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    <path d={d} stroke={`rgba(${color},0.9)`} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    <path d={d} stroke="rgba(255,255,255,0.55)" strokeWidth={w * 0.35} fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </g>
);

// ---------- pasillo ----------
export const PasilloWire: React.FC<{ x0?: number; ancho?: number; piso?: number; alto?: number; puertas?: number[]; cuadros?: number[]; color?: string; o?: number }> = ({
  x0 = 0,
  ancho = 2600,
  piso = 1300,
  alto = 760,
  puertas = [520, 1700],
  cuadros = [1100, 2200],
  color = "120,170,255",
  o = 1,
}) => {
  const techo = piso - alto;
  return (
    <Svg o={o}>
      <rect x={x0} y={techo} width={ancho} height={alto} fill="rgba(20,30,60,0.18)" />
      <Luz d={`M ${x0} ${piso} L ${x0 + ancho} ${piso}`} color={color} w={3.5} />
      <Luz d={`M ${x0} ${piso - 26} L ${x0 + ancho} ${piso - 26}`} color={color} w={1.6} o={0.6} />
      {/* piso en perspectiva hacia el espectador */}
      {Array.from({ length: Math.ceil(ancho / 160) + 1 }, (_, i) => {
        const px = x0 + i * 160;
        return <path key={i} d={`M ${px} ${piso} L ${px - 70} ${piso + 160}`} stroke={`rgba(${color},0.22)`} strokeWidth={2} />;
      })}
      {[60, 130].map((dy, i) => (
        <path key={`h${i}`} d={`M ${x0} ${piso + dy} L ${x0 + ancho} ${piso + dy}`} stroke={`rgba(${color},${0.16 - i * 0.05})`} strokeWidth={2} />
      ))}
      <Luz d={`M ${x0} ${techo} L ${x0 + ancho} ${techo}`} color={color} w={2} o={0.45} />
      {puertas.map((px, i) => (
        <g key={`p${i}`}>
          <Luz d={`M ${px - 130} ${piso} L ${px - 130} ${piso - 520} L ${px + 130} ${piso - 520} L ${px + 130} ${piso}`} color={color} w={3} o={0.75} />
          <Luz d={`M ${px - 105} ${piso} L ${px - 105} ${piso - 495} L ${px + 105} ${piso - 495} L ${px + 105} ${piso}`} color={color} w={1.5} o={0.4} />
          <circle cx={px + 80} cy={piso - 250} r={7} fill={`rgba(${color},0.8)`} />
        </g>
      ))}
      {cuadros.map((px, i) => (
        <g key={`c${i}`}>
          <Luz d={`M ${px - 110} ${piso - 560} L ${px + 110} ${piso - 560} L ${px + 110} ${piso - 400} L ${px - 110} ${piso - 400} Z`} color={color} w={2.5} o={0.6} />
          <Luz d={`M ${px - 80} ${piso - 430} L ${px - 20} ${piso - 500} L ${px + 20} ${piso - 460} L ${px + 50} ${piso - 490} L ${px + 85} ${piso - 430}`} color={color} w={1.6} o={0.45} />
        </g>
      ))}
    </Svg>
  );
};

// ---------- sillón ----------
export const SillonWire: React.FC<BaseWire & { hunde?: number; voltear?: boolean }> = ({ x, y, escala = 1, color = "120,170,255", o = 1, hunde = 0, voltear = false }) => {
  const s = escala;
  const h = hunde * 14;
  const d = [
    // patas
    `M -150 0 L -146 -28 M 150 0 L 146 -28`,
    // base y asiento
    `M -170 -28 L 170 -28 L 172 -118 L -172 -118 Z`,
    `M -128 ${-118 - 10 + h} Q 0 ${-148 + h * 1.5} 128 ${-118 - 10 + h}`,
    // respaldo
    `M -172 -118 L -190 -330 Q -186 -352 -160 -352 L -120 -350 Q -100 -340 -104 -300 L -128 -128`,
    // brazos
    `M -172 -118 L -176 -210 Q -170 -236 -140 -232 L -128 -128`,
    `M 172 -118 L 176 -210 Q 170 -236 140 -232 L 128 -128`,
  ];
  return (
    <Svg o={o}>
      <g transform={`translate(${x} ${y}) scale(${voltear ? -s : s} ${s})`}>
        <path d="M -172 -118 L 172 -118 L 170 -28 L -170 -28 Z" fill="rgba(30,50,100,0.22)" />
        {d.map((p, i) => (
          <Luz key={i} d={p} color={color} w={3.2 / Math.max(0.5, s)} />
        ))}
        {[-80, 0, 80].map((cx) => (
          <path key={cx} d={`M ${cx} -40 L ${cx} -110`} stroke={`rgba(${color},0.25)`} strokeWidth={1.5} />
        ))}
      </g>
    </Svg>
  );
};

// ---------- bandeja sanitaria ----------
export const BandejaWire: React.FC<BaseWire & { piedras?: number }> = ({ x, y, escala = 1, color = "120,220,255", o = 1, piedras = 1 }) => {
  const f = useCurrentFrame();
  const s = escala;
  // caja en tres cuartos: frente (rectángulo) y tapa en perspectiva
  const W = 300, H = 110, P = 70;
  const frente = `M ${-W / 2} 0 L ${W / 2} 0 L ${W / 2 + 6} ${-H} L ${-W / 2 - 6} ${-H} Z`;
  const tapa = `M ${-W / 2 - 6} ${-H} L ${-W / 2 + P * 0.6} ${-H - P} L ${W / 2 + P * 0.6} ${-H - P} L ${W / 2 + 6} ${-H}`;
  const fondo = `M ${W / 2 + 6} ${-H} L ${W / 2 + P * 0.6 + 4} ${-H - P + 10} L ${W / 2 + P * 0.6 + 4} ${-P * 0.15}  L ${W / 2} 0`;
  return (
    <Svg o={o}>
      <g transform={`translate(${x} ${y}) scale(${s})`}>
        <path d={frente} fill="rgba(30,60,110,0.22)" />
        <Luz d={fondo} color={color} w={2.4} o={0.7} />
        <Luz d={frente} color={color} w={3.2} />
        <Luz d={tapa} color={color} w={2.6} o={0.85} />
        <Luz d={`M ${-W / 2 + 4} ${-H + 18} L ${W / 2 - 4} ${-H + 18}`} color={color} w={1.4} o={0.4} />
        {Array.from({ length: 40 }, (_, i) => {
          const u = (Math.sin(i * 12.9898) * 43758.5453) % 1;
          const v = (Math.sin(i * 78.233) * 12345.678) % 1;
          const px = -W / 2 + 20 + Math.abs(u) * (W - 10) + Math.abs(v) * P * 0.5;
          const py = -H - 8 - Math.abs(v) * (P - 18);
          return <circle key={i} cx={px} cy={py} r={2.4} fill={`rgba(${color},${(0.35 + 0.35 * Math.sin(f / 9 + i)) * piedras})`} />;
        })}
      </g>
    </Svg>
  );
};

// ---------- plato ----------
export const PlatoWire: React.FC<BaseWire & { llenado?: number; colorComida?: string }> = ({ x, y, escala = 1, color = "255,200,120", o = 1, llenado = 0, colorComida = "255,180,80" }) => {
  const f = useCurrentFrame();
  const s = escala;
  const ll = limitar(llenado);
  const late = 0.85 + 0.15 * Math.sin(f / 8);
  return (
    <Svg o={o}>
      <g transform={`translate(${x} ${y}) scale(${s})`}>
        {ll > 0 && (
          <>
            <ellipse cx={0} cy={-62} rx={150} ry={60 * ll} fill={`rgba(${colorComida},${(0.25 * ll * late).toFixed(3)})`} style={{ filter: "blur(12px)" }} />
            <path d={`M -104 -58 Q 0 ${-58 - 34 * ll} 104 -58 Z`} fill={`rgba(${colorComida},${(0.75 * ll).toFixed(3)})`} />
            {Array.from({ length: 9 }, (_, i) => (
              <circle key={i} cx={-80 + i * 20} cy={-62 - 18 * ll * Math.sin((i / 8) * Math.PI)} r={7} fill={`rgba(255,230,170,${(0.8 * ll).toFixed(3)})`} />
            ))}
          </>
        )}
        <Luz d="M -130 -58 L -96 0 L 96 0 L 130 -58" color={color} w={3.2} relleno="rgba(60,40,20,0.25)" />
        <Luz d="M -130 -58 Q 0 -86 130 -58 Q 0 -36 -130 -58" color={color} w={2.6} />
        <Luz d="M -86 -12 L 86 -12" color={color} w={1.2} o={0.4} />
      </g>
    </Svg>
  );
};

// ---------- varita con pluma ----------
// `mango` = punta de abajo del palo (en la mano o fuera de cuadro), `punta` = punta del palo; la pluma cuelga `hilo` px.
export const VaritaWire: React.FC<{ mango: P2; punta: P2; pluma: P2; color?: string; colorPluma?: string; trayectoria?: P2[]; o?: number }> = ({ mango, punta, pluma, color = "200,220,255", colorPluma = "255,190,70", trayectoria, o = 1 }) => {
  const ang = (Math.atan2(pluma[1] - punta[1], pluma[0] - punta[0]) * 180) / Math.PI;
  const mid: P2 = [(punta[0] + pluma[0]) / 2, Math.max(punta[1], pluma[1]) + 20];
  return (
    <Svg o={o}>
      {trayectoria && trayectoria.length > 1 && (
        <path d={trayectoria.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ")} stroke={`rgba(${colorPluma},0.55)`} strokeWidth={4} strokeDasharray="4 14" strokeLinecap="round" fill="none" />
      )}
      <Luz d={`M ${mango[0]} ${mango[1]} L ${punta[0]} ${punta[1]}`} color={color} w={4} />
      <path d={`M ${punta[0]} ${punta[1]} Q ${mid[0]} ${mid[1]} ${pluma[0]} ${pluma[1]}`} stroke={`rgba(${color},0.6)`} strokeWidth={2} fill="none" />
      <g transform={`translate(${pluma[0]} ${pluma[1]}) rotate(${ang - 90})`} style={{ filter: `drop-shadow(0 0 12px rgb(${colorPluma}))` }}>
        <path d="M 0 0 C -22 18 -26 52 0 86 C 26 52 22 18 0 0 Z" fill={`rgba(${colorPluma},0.55)`} stroke={`rgb(${colorPluma})`} strokeWidth={3} />
        <path d="M 0 4 L 0 84" stroke="#FFF4DA" strokeWidth={2} />
        {[20, 36, 52, 66].map((yy) => (
          <path key={yy} d={`M 0 ${yy} l -14 10 M 0 ${yy} l 14 10`} stroke="rgba(255,244,218,0.7)" strokeWidth={1.4} />
        ))}
      </g>
    </Svg>
  );
};

// ---------- íconos finos monocromos (para tarjetas y nodos; `<g>` centrado en 0,0, tamaño ≈ 2·tam) ----------
export type TipoIconoFino = "reloj" | "rayo" | "bandeja" | "cohete" | "ojo" | "pared" | "luna" | "pluma" | "plato" | "ovillo";
export const IconoFino: React.FC<{ tipo: TipoIconoFino; tam?: number; color?: string; grosor?: number }> = ({ tipo, tam = 40, color = "#F4F7FB", grosor = 4 }) => {
  const k = tam / 40;
  const st = { stroke: color, strokeWidth: grosor / k, fill: "none", strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
  const dibujo: Record<TipoIconoFino, React.ReactNode> = {
    reloj: (
      <>
        <circle r={32} {...st} />
        <path d="M 0 -20 L 0 0 L 14 10" {...st} />
      </>
    ),
    rayo: <path d="M 8 -36 L -14 4 L 4 4 L -6 36 L 18 -8 L 0 -8 Z" {...st} />,
    bandeja: (
      <>
        <path d="M -34 -6 L 34 -6 L 28 24 L -28 24 Z" {...st} />
        <path d="M -34 -6 L -26 -20 L 26 -20 L 34 -6" {...st} />
        {[-16, -2, 12].map((x) => <circle key={x} cx={x} cy={-12} r={2} fill={color} />)}
      </>
    ),
    cohete: (
      <>
        <path d="M 0 -36 C 16 -20 16 6 10 18 L -10 18 C -16 6 -16 -20 0 -36 Z" {...st} />
        <circle cx={0} cy={-8} r={6} {...st} />
        <path d="M -10 18 L -18 30 M 10 18 L 18 30 M 0 22 L 0 36" {...st} />
      </>
    ),
    ojo: (
      <>
        <path d="M -36 0 Q 0 -30 36 0 Q 0 30 -36 0 Z" {...st} />
        <ellipse rx={5} ry={16} fill={color} />
      </>
    ),
    pared: (
      <>
        <path d="M -34 -30 L 34 -30 L 34 30 L -34 30 Z" {...st} />
        <path d="M -34 -10 L 34 -10 M -34 10 L 34 10 M 0 -30 L 0 -10 M -18 -10 L -18 10 M 18 -10 L 18 10 M 0 10 L 0 30" {...st} strokeWidth={(grosor * 0.6) / k} />
      </>
    ),
    luna: <path d="M 10 -32 A 32 32 0 1 0 22 26 A 24 24 0 1 1 10 -32 Z" {...st} />,
    pluma: (
      <>
        <path d="M -30 34 L 30 -34" {...st} />
        <path d="M 30 -34 C 6 -30 -10 -8 -14 18 C 10 12 28 -8 30 -34 Z" {...st} />
      </>
    ),
    plato: (
      <>
        <path d="M -36 -4 L -26 20 L 26 20 L 36 -4 Z" {...st} />
        <path d="M -30 -4 Q 0 -22 30 -4" {...st} />
      </>
    ),
    ovillo: (
      <>
        <path d="M -30 16 C -34 -18 4 -34 26 -14 C 40 0 26 22 2 20 C -14 18 -16 2 -4 -2" {...st} />
        <path d="M -30 16 Q 0 28 30 12" {...st} />
      </>
    ),
  };
  return <g transform={`scale(${k})`}>{dibujo[tipo]}</g>;
};
