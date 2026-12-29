// Kit de clima (serie «Noche de lluvia», reutilizable para cualquier escena con lluvia):
// - Lluvia: cortina de gotas en diagonal (dos velocidades, capas lejos/cerca), determinista por frames.
// - Salpicaduras: coronitas de agua que saltan donde las gotas pegan en el piso (una línea de piso).
// - Charco: charco con reflejos de luces que tiemblan y ondas concéntricas donde caen las gotas.
// - GotasLente: gotas grandes y desenfocadas pegadas al lente de la cámara (algunas resbalan).
// - VinetaNoche: viñeta oscura y fría para escenas nocturnas (más fuerte que la de `Acabado`).
// - GotasCuerpo: gotitas que brillan y resbalan sobre un personaje (orejas, cabeza, lomo) en puntos de pantalla.
// - Relampago: fogonazo azulado doble (rayo) para cortar escenas o hacer un flashback.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";

type P2 = [number, number];
// pseudoazar determinista 0..1
const az = (i: number, s = 0) => {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453;
  return x - Math.floor(x);
};

const Lienzo: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none", ...style }}>
    {children}
  </svg>
);

// Lluvia en diagonal. `capa` "lejos" = gotas finas y lentas (fondo); "cerca" = gotas largas, gruesas y rápidas (delante).
// `angulo` en grados (+ = cae hacia la derecha). `zona` = [x, y, ancho, alto] donde llueve. `velocidad` 1 = normal (0.3 = cámara lenta).
// `brillo` sube la opacidad (gotas iluminadas por un farol). `tiempo` permite congelar la lluvia (pasar un frame fijo).
export const Lluvia: React.FC<{ intensidad?: number; capa?: "lejos" | "cerca"; angulo?: number; zona?: [number, number, number, number]; color?: string; velocidad?: number; semilla?: number; brillo?: number; tiempo?: number; desenfoque?: number; grosor?: number }> = ({ intensidad = 1, capa = "lejos", angulo = 12, zona = [-200, -200, 1480, 2320], color = "200,220,255", velocidad = 1, semilla = 1, brillo = 1, tiempo, desenfoque = 0, grosor: grosorK = 1 }) => {
  const fr = useCurrentFrame();
  const f = tiempo ?? fr;
  const cerca = capa === "cerca";
  const n = Math.round((cerca ? 46 : 150) * intensidad);
  const [x0, y0, w, h] = zona;
  const rad = (angulo * Math.PI) / 180;
  const dx = Math.sin(rad), dy = Math.cos(rad);
  const gotas = Array.from({ length: n }, (_, i) => {
    const v = (cerca ? 70 : 38) * (0.8 + 0.4 * az(i, semilla + 1)) * velocidad;
    const largo = (cerca ? 120 : 46) * (0.7 + 0.6 * az(i, semilla + 2)) * Math.max(0.35, Math.min(1.4, velocidad * 1.1));
    const total = h + largo + 200;
    const fase = az(i, semilla + 3) * total;
    const d = (f * v + fase) % total;
    const yy = y0 - largo + d;
    const xx = x0 + az(i, semilla + 4) * w + (d - total / 2) * Math.tan(rad);
    const op = (cerca ? 0.5 : 0.32) * (0.5 + 0.5 * az(i, semilla + 5)) * brillo;
    const grosor = (cerca ? 2.6 + 2 * az(i, semilla + 6) : 1.1 + 0.8 * az(i, semilla + 6)) * grosorK;
    return { x1: xx, y1: yy, x2: xx + dx * largo, y2: yy + dy * largo, op, grosor };
  });
  return (
    <Lienzo style={desenfoque ? { filter: `blur(${desenfoque}px)` } : undefined}>
      <defs>
        <linearGradient id={`ll-${capa}-${semilla}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={`rgb(${color})`} stopOpacity="0" />
          <stop offset="1" stopColor={`rgb(${color})`} stopOpacity="1" />
        </linearGradient>
      </defs>
      {gotas.map((g, i) => (
        <line key={i} x1={g.x1} y1={g.y1} x2={g.x2} y2={g.y2} stroke={`rgba(${color},${Math.min(1, g.op)})`} strokeWidth={g.grosor} strokeLinecap="round" />
      ))}
    </Lienzo>
  );
};

// Coronitas de agua sobre una línea de piso (x0..x1 a la altura y). `escala` agranda las coronas (primer plano).
export const Salpicaduras: React.FC<{ y: number; x0?: number; x1?: number; cantidad?: number; escala?: number; color?: string; semilla?: number; profundidad?: number; tiempo?: number }> = ({ y, x0 = 0, x1 = 1080, cantidad = 26, escala = 1, color = "210,228,255", semilla = 2, profundidad = 0, tiempo }) => {
  const fr = useCurrentFrame();
  const f = tiempo ?? fr;
  return (
    <Lienzo>
      {Array.from({ length: cantidad }, (_, i) => {
        const per = 14 + Math.floor(az(i, semilla) * 16);
        const fase = Math.floor(az(i, semilla + 1) * per);
        const ciclo = Math.floor((f + fase) / per);
        const u = ((f + fase) % per) / per;
        if (u > 0.55) return null;
        const k = u / 0.55;
        const x = x0 + az(i + ciclo * 31, semilla + 2) * (x1 - x0);
        const yy = y + az(i + ciclo * 17, semilla + 3) * profundidad;
        const s = escala * (0.6 + 0.6 * az(i, semilla + 4)) * (1 + (yy - y) / 400);
        const r = 10 * s * (0.4 + k);
        const op = 0.7 * (1 - k);
        return (
          <g key={i} opacity={op}>
            <ellipse cx={x} cy={yy} rx={r} ry={r * 0.28} fill="none" stroke={`rgba(${color},0.8)`} strokeWidth={1.4 * s} />
            {[-1, -0.4, 0.4, 1].map((d, j) => (
              <circle key={j} cx={x + d * r * 0.9} cy={yy - Math.sin(k * Math.PI) * 12 * s * (1 - Math.abs(d) * 0.3)} r={1.6 * s} fill={`rgba(${color},0.9)`} />
            ))}
          </g>
        );
      })}
    </Lienzo>
  );
};

// Charco en el piso: elipse oscura que espeja luces (`reflejos`: franjas verticales de color que tiemblan) y ondas
// concéntricas donde caen las gotas. `golpe` = frame en que algo lo pisa (onda grande y salpicadura).
export const Charco: React.FC<{ x: number; y: number; ancho: number; alto?: number; reflejos?: { x: number; color: string; ancho?: number; fuerza?: number }[]; ondas?: number; semilla?: number; golpe?: number; tono?: string; tiempo?: number }> = ({ x, y, ancho, alto = ancho * 0.18, reflejos = [], ondas = 5, semilla = 3, golpe, tono = "14,22,44", tiempo }) => {
  const fr = useCurrentFrame();
  const f = tiempo ?? fr;
  const id = `ch-${Math.round(x)}-${Math.round(y)}-${semilla}`;
  const rx = ancho / 2, ry = alto / 2;
  const dg = golpe === undefined ? -1 : f - golpe;
  return (
    <Lienzo>
      <defs>
        <clipPath id={id}>
          <ellipse cx={x} cy={y} rx={rx} ry={ry} />
        </clipPath>
        <radialGradient id={`${id}-g`} cx="0.5" cy="0.45" r="0.6">
          <stop offset="0" stopColor={`rgba(${tono},0.95)`} />
          <stop offset="0.8" stopColor={`rgba(${tono},0.75)`} />
          <stop offset="1" stopColor={`rgba(${tono},0)`} />
        </radialGradient>
        <filter id={`${id}-b`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="4" />
        </filter>
      </defs>
      <ellipse cx={x} cy={y} rx={rx * 1.04} ry={ry * 1.1} fill={`url(#${id}-g)`} />
      <g clipPath={`url(#${id})`}>
        {reflejos.map((r, i) => {
          const temb = Math.sin(f / 3 + i * 2) * 3 + Math.sin(f / 1.7 + i) * 2;
          const w = (r.ancho ?? 40) * (1 + 0.1 * Math.sin(f / 4 + i));
          return (
            <g key={i} filter={`url(#${id}-b)`} opacity={r.fuerza ?? 0.8}>
              <rect x={r.x - w / 2 + temb} y={y - ry} width={w} height={alto} fill={r.color} />
              <rect x={r.x - w / 6 - temb} y={y - ry} width={w / 3} height={alto} fill="#FFFFFF" opacity={0.5} />
            </g>
          );
        })}
        {Array.from({ length: ondas }, (_, i) => {
          const per = 24 + Math.floor(az(i, semilla) * 20);
          const u = ((f + az(i, semilla + 1) * per) % per) / per;
          const ciclo = Math.floor((f + az(i, semilla + 1) * per) / per);
          const cx = x + (az(i + ciclo * 13, semilla + 2) - 0.5) * ancho * 0.8;
          const cy = y + (az(i + ciclo * 7, semilla + 3) - 0.5) * alto * 0.5;
          return (
            <g key={i} opacity={(1 - u) * 0.8}>
              <ellipse cx={cx} cy={cy} rx={6 + u * 46} ry={(6 + u * 46) * 0.3} fill="none" stroke="rgba(220,235,255,0.7)" strokeWidth={1.6} />
              {u > 0.25 && <ellipse cx={cx} cy={cy} rx={3 + (u - 0.25) * 40} ry={(3 + (u - 0.25) * 40) * 0.3} fill="none" stroke="rgba(220,235,255,0.45)" strokeWidth={1.2} />}
            </g>
          );
        })}
        {dg >= 0 && dg < 40 && [0, 1, 2].map((k) => {
          const u = Math.max(0, (dg - k * 5) / 34);
          return u > 0 && u < 1 ? <ellipse key={k} cx={x} cy={y} rx={20 + u * rx * 1.3} ry={(20 + u * rx * 1.3) * (alto / ancho)} fill="none" stroke={`rgba(230,240,255,${0.8 * (1 - u)})`} strokeWidth={3 - k * 0.6} /> : null;
        })}
      </g>
      <ellipse cx={x} cy={y - ry * 0.15} rx={rx * 0.98} ry={ry * 0.92} fill="none" stroke="rgba(200,220,255,0.18)" strokeWidth={2} />
      {/* salpicadura del pisotón: gotas que saltan en arco */}
      {dg >= 0 && dg < 22 &&
        Array.from({ length: 12 }, (_, i) => {
          const a = Math.PI * (0.1 + 0.8 * az(i, semilla + 9));
          const v = 9 + 10 * az(i, semilla + 10);
          const t = dg;
          const px = x + Math.cos(a) * v * t * (az(i, semilla + 11) > 0.5 ? 1 : -1) * 1.4;
          const py = y - Math.sin(a) * v * t + 0.9 * t * t;
          return <circle key={i} cx={px} cy={py} r={3.5 - t * 0.12} fill="rgba(225,238,255,0.9)" opacity={1 - t / 22} />;
        })}
    </Lienzo>
  );
};

// Gotas grandes pegadas al lente (desenfocadas, con brillo), sobre todo en los bordes; algunas resbalan despacio.
export const GotasLente: React.FC<{ cantidad?: number; semilla?: number; opacidad?: number; tinte?: string; tiempo?: number }> = ({ cantidad = 16, semilla = 4, opacidad = 1, tinte = "190,210,255", tiempo }) => {
  const fr = useCurrentFrame();
  const f = tiempo ?? fr;
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: opacidad }}>
      {Array.from({ length: cantidad }, (_, i) => {
        const borde = az(i, semilla) < 0.5;
        const x = borde ? (az(i, semilla + 1) < 0.5 ? 20 + az(i, semilla + 2) * 170 : 890 + az(i, semilla + 2) * 170) : 100 + az(i, semilla + 2) * 880;
        const resbala = az(i, semilla + 3) < 0.35;
        const y0 = 80 + az(i, semilla + 4) * 1700;
        const y = resbala ? (y0 + f * (1.2 + 2 * az(i, semilla + 5))) % 2000 : y0;
        const r = 14 + 34 * az(i, semilla + 6);
        return (
          <div key={i} style={{ position: "absolute", left: x - r, top: y - r * 1.1, width: r * 2, height: r * 2.2, borderRadius: "50% 50% 48% 52% / 44% 44% 56% 56%", background: `radial-gradient(circle at 38% 34%, rgba(255,255,255,0.55) 0 8%, rgba(${tinte},0.18) 22%, rgba(${tinte},0.06) 60%, rgba(0,0,0,0.12) 100%)`, boxShadow: `inset 0 -${r * 0.25}px ${r * 0.4}px rgba(255,255,255,0.12), 0 0 ${r * 0.5}px rgba(${tinte},0.15)`, filter: `blur(${1.5 + 2.5 * az(i, semilla + 7)}px)` }} />
        );
      })}
    </AbsoluteFill>
  );
};

// Viñeta oscura y fría (noche). `fuerza` 0..1, `color` "r,g,b".
export const VinetaNoche: React.FC<{ fuerza?: number; color?: string }> = ({ fuerza = 0.7, color = "4,8,20" }) => (
  <AbsoluteFill style={{ pointerEvents: "none", background: `radial-gradient(ellipse 72% 58% at 50% 46%, rgba(${color},0) 55%, rgba(${color},${0.55 * fuerza}) 82%, rgba(${color},${0.92 * fuerza}) 100%)` }} />
);

// Gotitas que brillan y resbalan sobre un personaje (en px de pantalla): una por punto, cada una con su ritmo.
export const GotasCuerpo: React.FC<{ puntos: P2[]; caida?: number; tam?: number; semilla?: number; color?: string }> = ({ puntos, caida = 26, tam = 1, semilla = 5, color = "225,238,255" }) => {
  const f = useCurrentFrame();
  return (
    <Lienzo>
      {puntos.map((p, i) => {
        const per = 40 + Math.floor(az(i, semilla) * 40);
        const u = ((f + az(i, semilla + 1) * per) % per) / per;
        const y = p[1] + Math.pow(u, 2.2) * caida;
        const r = (3 + 2.4 * az(i, semilla + 2)) * tam * (u < 0.85 ? 1 : 1 - (u - 0.85) / 0.15);
        return (
          <g key={i}>
            <ellipse cx={p[0]} cy={y} rx={r * 0.8} ry={r} fill={`rgba(${color},0.55)`} stroke={`rgba(255,255,255,0.7)`} strokeWidth={0.8} />
            <circle cx={p[0] - r * 0.3} cy={y - r * 0.35} r={r * 0.32} fill="#FFFFFF" opacity={0.9} />
            {u > 0.2 && <line x1={p[0]} y1={p[1]} x2={p[0]} y2={y - r} stroke={`rgba(${color},0.35)`} strokeWidth={r * 0.6} strokeLinecap="round" />}
          </g>
        );
      })}
    </Lienzo>
  );
};

// Relámpago: fogonazo doble azulado que se apaga (en = frame del rayo).
export const Relampago: React.FC<{ en: number; fuerza?: number; color?: string }> = ({ en, fuerza = 0.8, color = "200,220,255" }) => {
  const f = useCurrentFrame();
  const d = f - en;
  if (d < 0 || d > 16) return null;
  const k = d < 2 ? 1 : d < 4 ? 0.3 : d < 6 ? 0.85 : Math.max(0, 1 - (d - 6) / 10) * 0.6;
  return <AbsoluteFill style={{ background: `rgba(${color},${k * fuerza})`, mixBlendMode: "screen", pointerEvents: "none" }} />;
};

// Gotas que saltan de las pisadas en el agua (un gato o una persona que corre por un charco): una tanda cada `cada`
// frames entre `desde` y `hasta`, en arco con gravedad y hacia atrás (`dir` −1 = hacia la izquierda). `pos(frame)` da el
// punto de la pisada en ese frame (así las gotas quedan donde se pisó aunque el personaje siga corriendo).
export const GotasPisada: React.FC<{ pos: (frame: number) => [number, number]; desde: number; hasta?: number; cada?: number; dir?: 1 | -1; cantidad?: number; tam?: number; color?: string; semilla?: number }> = ({ pos, desde, hasta = desde + 1, cada = 6, dir = -1, cantidad = 7, tam = 1, color = "215,232,255", semilla = 5 }) => {
  const f = useCurrentFrame();
  const vida = 16;
  const golpes: number[] = [];
  for (let g = desde; g < hasta; g += cada) if (f >= g && f < g + vida) golpes.push(g);
  if (!golpes.length) return null;
  return (
    <Lienzo>
      {golpes.map((g) => {
        const [x, y] = pos(g);
        return Array.from({ length: cantidad }, (_, i) => {
          const t = f - g;
          const s = semilla + g * 0.37;
          const a = (Math.PI / 180) * (35 + 70 * az(i, s));
          const v = (5 + 7 * az(i, s + 1)) * tam;
          const vx = Math.cos(a) * v * dir * (0.4 + az(i, s + 2));
          const vy = -Math.sin(a) * v;
          const px = x + vx * t;
          const py = y + vy * t + 0.7 * tam * t * t;
          const ang = (Math.atan2(vy + 1.4 * tam * t, vx) * 180) / Math.PI;
          return <ellipse key={`${g}-${i}`} cx={px} cy={py} rx={(4 + 3 * az(i, s + 3)) * tam} ry={1.8 * tam} transform={`rotate(${ang} ${px} ${py})`} fill={`rgba(${color},${0.85 * (1 - t / vida)})`} />;
        });
      })}
    </Lienzo>
  );
};
