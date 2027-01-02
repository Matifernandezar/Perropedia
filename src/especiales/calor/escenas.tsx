// «Golpe de calor: enfriá primero, trasladá después». Clips 3D de herramientas/3d/tomas_calor.py + `parque_juego` de la biblioteca.
// Rojo-naranja = señal de alarma o error. Turquesa = paso seguro o dato. Ámbar = vínculo.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { conNivelSfx, useFinDePalabra, useMomento } from "../comun";
import { COLOR } from "../../marca/tema";
import { Aparecer, BordeAlarma, CalloutLuz, ChipLuz, ChipTachado, Contador, CURVA, IconoCompartir, IconoRed, OpcionPildora, Pildora, PlacaFinal, Sacudida, Sello, Tinta, Toma3D, recorrerToma, tramoK } from "../kit";

const { Sfx, SfxBucle } = conNivelSfx(0.5);
const AMBAR = COLOR.lima;
const ACERO = "#5C96C6";
const PASO = COLOR.celeste;
const ALERTA = COLOR.coral;

const CLIPS = {
  gancho: [150, 1], celular: [81, 2], paseo: [162, 1], cara_calor: [180, 1], tambalea: [114, 1], regla: [180, 1], frena: [90, 1], sombra: [120, 1], agua: [204, 1],
  toalla: [132, 1], aire: [192, 1], llama: [117, 1], camilla: [114, 2], camilla_cara: [72, 2], cierre: [150, 1], parque_juego: [120, 1],
} as const;

const vaiven = (t: number, n: number, b = 0) => {
  const [m, a] = [n - 1, n - 1 - b];
  if (t <= m) return t;
  const r = (t - m) % (2 * a);
  return r <= a ? m - r : b + r - a;
};

// Un plano: se ve entre `en` y `hasta`; `c0` = cuadro del clip con el que entra; `tramos` engancha cuadros del clip a palabras;
// `ida` = si la voz dura más que la toma, va y vuelve desde ese cuadro.
const Plano: React.FC<{ clip: keyof typeof CLIPS; en?: number; hasta?: number; c0?: number; ida?: number; zoom?: number; foco?: [number, number]; golpe?: boolean; tramos?: [number, number][] }> = ({ clip, en = 0, hasta = 1e6, c0 = 0, ida, zoom = 1, foco = [540, 800], golpe = true, tramos }) => {
  const f = useCurrentFrame();
  if (f < en || f >= hasta) return null;
  const [n, k] = CLIPS[clip];
  const t = (f - en) / k + c0;
  const z = zoom * (1 + (golpe && en > 0 ? 0.05 * (1 - tramoK(f, en, en + 9, CURVA.entra)) : 0));
  return <Toma3D toma={{ src: `3d/3d-${clip}.mp4`, n, k }} c={tramos ? recorrerToma(f, tramos) : ida !== undefined ? vaiven(t, n, ida) : t} zoom={z} foco={foco} />;
};

const Guardar: React.FC<{ tam?: number; color: string }> = ({ tam = 54, color }) => (
  <svg width={tam * 0.74} height={tam} viewBox="0 0 74 100" style={{ flex: "none" }}>
    <path d="M 12 4 L 62 4 Q 70 4 70 12 L 70 96 L 37 70 L 4 96 L 4 12 Q 4 4 12 4 Z" fill={color} />
  </svg>
);

const fila: React.CSSProperties = { display: "flex", alignItems: "center", gap: 20 };

// ---------- 1. gancho ----------
export const Gancho: React.FC = () => {
  const [no, guarda, enfria] = [useMomento("no vas", 0.4), useMomento("Guardá", 0.68), useMomento("enfriar", 0.86)];
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Plano clip="gancho" hasta={no} />
      <Plano clip="celular" en={no} hasta={enfria} tramos={[[no, 0], [guarda, 45], [guarda + 60, 75]]} />
      <Plano clip="agua" en={enfria} c0={50} zoom={1.12} foco={[620, 760]} />
      <BordeAlarma fuerza={0.6 * tramoK(f, 6, 30) * (1 - tramoK(f, guarda - 6, guarda))} color="240,83,45" />
      <CalloutLuz de={[900, 1330]} a={[790, 1165]} texto="CALOR EN EL PISO" color={ALERTA} desde={10} hasta={no - 10} tamano={44} />
      <ChipLuz texto={<span style={fila}><Guardar color={PASO} />GUARDÁ <Tinta c={PASO}>ESTE VIDEO</Tinta></span>} y={290} desde={guarda + 2} hasta={enfria - 6} color={PASO} tamano={60} />
      <ChipLuz texto={<><Tinta c={PASO}>ENFRIÁ</Tinta> PRIMERO</>} y={285} desde={enfria + 2} color={PASO} tamano={66} />
      <ChipLuz texto="TRASLADÁ DESPUÉS" y={405} desde={enfria + 12} color={ACERO} tamano={48} />
      <SfxBucle archivo="jadeo-perro" en={0} hasta={no} largo={60} volumen={0.15} />
      <Sfx archivo="unas-piso" en={2} volumen={0.18} duracion={22} />
      <Sfx archivo="teclado" en={no + 4} volumen={0.16} duracion={34} />
      <Sfx archivo="clic" en={guarda + 2} volumen={0.45} />
      <Sfx archivo="agua-canilla" en={enfria} volumen={0.22} duracion={50} />
    </AbsoluteFill>
  );
};

// ---------- 2. dónde pasa ----------
export const Contexto: React.FC = () => {
  const [extremo, auto, mayoria, jugando, humedad] = [useFinDePalabra("extremo", 0.22), useFinDePalabra("cerrado", 0.38), useMomento("mayoría", 0.43), useMomento("jugando", 0.73), useMomento("humedad", 0.92)];
  return (
    <AbsoluteFill>
      <Plano clip="paseo" hasta={jugando - 4} ida={40} />
      <Plano clip="parque_juego" en={jugando - 4} ida={20} />
      <ChipTachado texto="DÍA EXTREMO" y={290} desde={6} tacha={extremo} hasta={mayoria - 8} color={AMBAR} tamano={66} />
      <ChipTachado texto="AUTO CERRADO" y={430} desde={extremo + 4} tacha={auto} hasta={mayoria - 8} color={AMBAR} tamano={66} />
      <Aparecer desde={mayoria} hasta={humedad - 8} x={540} y={300} tipo="pop">
        <Pildora color={PASO} tamano={72} texto={<><Contador valor={74} desde={mayoria} duracion={16} estilo={{ color: PASO }} /><Tinta c={PASO}> %</Tinta> EN MOVIMIENTO</>} />
      </Aparecer>
      <ChipLuz texto="879 casos · Reino Unido, 2020" y={415} desde={mayoria + 10} hasta={humedad - 8} color={PASO} tamano={36} />
      <ChipLuz texto={<>+ HUMEDAD <Tinta c={ALERTA}>= + RIESGO</Tinta></>} y={300} desde={humedad - 2} color={ALERTA} tamano={60} />
      <Sfx archivo="lija" en={extremo} volumen={0.16} duracion={14} />
      <Sfx archivo="lija" en={auto} volumen={0.16} duracion={14} />
      <Sfx archivo="ding" en={mayoria + 14} volumen={0.2} />
      <Sfx archivo="pasos-pasto" en={jugando - 2} volumen={0.16} duracion={34} />
    </AbsoluteFill>
  );
};

// ---------- 3. señales ----------
export const Senales: React.FC = () => {
  const f = useCurrentFrame();
  const [jad, baba, enc, tam, echa] = [useMomento("jadeo", 0.3), useMomento("baba", 0.47), useMomento("encías", 0.58), useMomento("tambaleo", 0.74), useMomento("echa", 0.82)];
  const corte = tam - 3;
  return (
    <AbsoluteFill>
      <Plano clip="cara_calor" hasta={corte} tramos={[[0, 0], [baba, 92], [enc + 4, 134], [Math.max(enc + 30, corte), 172]]} />
      <Plano clip="tambalea" en={corte} tramos={[[corte, 14], [echa - 6, 40], [echa + 24, 82], [echa + 60, 113]]} />
      <BordeAlarma fuerza={0.55 * tramoK(f, jad - 6, jad + 4)} color="240,83,45" />
      <CalloutLuz de={[700, 1180]} a={[812, 300]} numero={1} texto="JADEO FUERTE" color={ALERTA} desde={jad} hasta={baba - 4} tamano={48} />
      <CalloutLuz de={[510, 1165]} a={[262, 1290]} numero={2} texto="BABA ESPESA" color={ALERTA} desde={baba} hasta={enc - 4} tamano={48} />
      <CalloutLuz de={[655, 880]} a={[765, 300]} numero={3} texto="ENCÍAS MUY ROJAS" color={ALERTA} desde={enc} hasta={corte - 8} tamano={48} />
      <ChipLuz texto={<><Tinta c={ALERTA}>4</Tinta> · TAMBALEO / SE ECHA</>} y={320} desde={tam} color={ALERTA} tamano={56} />
      {[jad, baba, enc, tam].map((d) => (
        <Sfx key={d} archivo="radar" en={d} volumen={0.2} duracion={20} />
      ))}
    </AbsoluteFill>
  );
};

// ---------- 4. la regla ----------
export const Regla: React.FC = () => {
  const [enf, tras] = [useMomento("enfriá", 0.55), useMomento("trasladá", 0.82)];
  return (
    <AbsoluteFill>
      <Plano clip="regla" tramos={[[0, Math.max(0, 74 - enf)], [enf - 6, 71], [enf + 8, 84], [enf + 18, 106], [tras + 10, 141], [tras + 48, 179]]} />
      <Aparecer desde={2} hasta={enf - 20} x={540} y={300} tipo="pop">
        <Pildora color={PASO} tamano={60} texto={<>CASOS LEVES: <Contador valor={97} desde={2} duracion={16} estilo={{ color: PASO }} /><Tinta c={PASO}> %</Tinta></>} />
      </Aparecer>
      <ChipLuz texto="SOBREVIVE · actuá temprano" y={410} desde={12} hasta={enf - 20} color={PASO} tamano={42} />
      <ChipLuz texto={<><Tinta c={PASO}>1°</Tinta> ENFRIÁ</>} x={290} y={300} desde={enf + 2} color={PASO} tamano={56} />
      <ChipLuz texto={<><Tinta c={ACERO}>2°</Tinta> TRASLADÁ</>} x={726} y={300} desde={tras + 2} color={ACERO} tamano={56} />
      <Sfx archivo="gota-blip" en={enf} volumen={0.34} />
      <Sfx archivo="motor" en={enf + 18} volumen={0.1} duracion={34} />
    </AbsoluteFill>
  );
};

// ---------- 5. pasos uno y dos ----------
export const Pasos: React.FC = () => {
  const [dos, sombra, fresco] = [useMomento("Dos", 0.38), useMomento("sombra", 0.62), useMomento("cuarto", 0.82)];
  return (
    <AbsoluteFill>
      <Plano clip="frena" hasta={dos} />
      <Plano clip="sombra" en={dos} tramos={[[dos, 22], [sombra, 58], [fresco, 84], [fresco + 36, 119]]} />
      <ChipLuz texto={<><Tinta c={PASO}>1</Tinta> · FRENÁ</>} y={300} desde={8} hasta={dos - 8} color={PASO} tamano={88} />
      <ChipLuz texto={<><Tinta c={PASO}>2</Tinta> · SOMBRA</>} y={300} desde={sombra} color={PASO} tamano={88} />
      <Sfx archivo="golpeblando" en={20} volumen={0.36} />
      <Sfx archivo="unas-piso" en={dos + 4} volumen={0.16} duracion={40} />
      <Sfx archivo="golpeblando" en={sombra + 12} volumen={0.32} />
    </AbsoluteFill>
  );
};

// ---------- 6. paso tres: agua sí, toalla no ----------
export const Agua: React.FC = () => {
  const f = useCurrentFrame();
  const [cuello, tronco, panza, cara, tapes, toalla, retiene] = [useMomento("cuello", 0.32), useMomento("tronco", 0.38), useMomento("panza", 0.44), useMomento("evitando", 0.5), useMomento("no lo", 0.62), useMomento("toalla", 0.76), useMomento("retiene", 0.9)];
  const corte = tapes - 4;
  const golpe = toalla + 6;
  return (
    <AbsoluteFill>
      <Plano clip="agua" hasta={corte} tramos={[[0, 0], [cuello, 76], [tronco + 4, 106], [panza + 6, 146], [Math.max(panza + 40, corte), 200]]} />
      <Sacudida golpes={[golpe + 5]} fuerza={13}>
        <Plano clip="toalla" en={corte} tramos={[[corte, 0], [golpe, 48], [retiene + 20, 104], [retiene + 50, 131]]} />
      </Sacudida>
      <BordeAlarma fuerza={0.75 * tramoK(f, golpe, golpe + 8)} color="240,83,45" />
      <ChipLuz texto={<><Tinta c={PASO}>3</Tinta> · AGUA DE CANILLA</>} y={285} desde={6} hasta={corte - 8} color={PASO} tamano={64} />
      {([["CUELLO", cuello, 220], ["TRONCO", tronco, 530], ["PANZA", panza, 825]] as const).map(([t, d, x]) => (
        <ChipLuz key={t} texto={t} x={x} y={1290} desde={d} hasta={corte - 8} color={PASO} tamano={48} />
      ))}
      <ChipLuz texto={<>CARA <Tinta c={ALERTA}>NO</Tinta></>} x={820} y={430} desde={cara} hasta={corte - 8} color={ALERTA} tamano={50} />
      <Sello texto={"NO TAPAR\nCON TOALLA ✕"} x={540} y={355} desde={golpe} color={ALERTA} tamano={92} rot={-4} />
      <ChipLuz texto={<Tinta c={ALERTA}>ATRAPA CALOR</Tinta>} y={1265} desde={retiene} color={ALERTA} tamano={50} />
      <SfxBucle archivo="agua-canilla" en={4} hasta={corte} largo={90} volumen={0.3} solape={10} />
      <Sfx archivo="roce" en={corte + 8} volumen={0.22} />
      <Sfx archivo="golpe" en={golpe + 4} volumen={0.42} />
    </AbsoluteFill>
  );
};

// Vapor que sube del lomo y se pierde: manchas muy suaves, no alambres.
const Vapor: React.FC<{ desde: number; hasta: number }> = ({ desde, hasta }) => {
  const f = useCurrentFrame();
  const o = tramoK(f, desde, desde + 15) * (1 - tramoK(f, hasta, hasta + 30));
  if (o < 0.01) return null;
  return (
    <AbsoluteFill style={{ filter: "blur(22px)", opacity: o, pointerEvents: "none" }}>
      {Array.from({ length: 9 }, (_, i) => {
        const u = ((f - desde) / (62 + ((i * 17) % 23)) + i * 0.31) % 1;
        const x = 250 + ((i * 97) % 430) - 130 * u + 26 * Math.sin(u * 7 + i);
        return <div key={i} style={{ position: "absolute", left: x, top: 800 - 330 * u, width: 70 + 90 * u, height: 110 + 110 * u, borderRadius: "50%", translate: "-50% -50%", background: "#F2FBFF", opacity: 0.34 * Math.sin(Math.PI * u) }} />;
      })}
    </AbsoluteFill>
  );
};

// ---------- 7. paso cuatro: aire ----------
export const Aire: React.FC = () => {
  const [venti, aire, acel, evap] = [useMomento("ventilador", 0.3), useMomento("acondicionado", 0.5), useMomento("acelerar", 0.7), useMomento("evaporación", 0.82)];
  const fin = useFinDePalabra("evaporación", 0.97);
  return (
    <AbsoluteFill>
      <Plano clip="aire" ida={120} />
      <Vapor desde={venti} hasta={evap} />
      <ChipLuz texto={<><Tinta c={PASO}>4</Tinta> · SUMÁ AIRE</>} y={285} desde={6} hasta={acel - 8} color={PASO} tamano={76} />
      <ChipLuz texto="ventilador o aire acondicionado" y={405} desde={aire - 6} hasta={acel - 8} color={ACERO} tamano={40} />
      <ChipLuz texto={<>EVAPORACIÓN <Tinta c={PASO}>ACTIVA ✓</Tinta></>} y={300} desde={evap} color={PASO} tamano={60} />
      <SfxBucle archivo="brisa" en={4} hasta={fin + 8} largo={76} volumen={0.3} solape={24} />
      <Sfx archivo="descenso" en={evap} volumen={0.1} />
    </AbsoluteFill>
  );
};

// Órganos en riesgo: escudo con signo de alerta, de trazo fino.
const IconoInterno: React.FC<{ tam?: number; color: string }> = ({ tam = 62, color }) => (
  <svg width={tam} height={tam} viewBox="0 0 64 64" fill="none" stroke={color} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" style={{ flex: "none" }}>
    <path d="M 32 5 L 55 14 L 55 32 Q 55 50 32 59 Q 9 50 9 32 L 9 14 Z" />
    <path d="M 32 20 L 32 35" />
    <path d="M 32 45 L 32 45.5" strokeWidth={7} />
  </svg>
);

const PildoraAviso: React.FC<{ desde: number }> = ({ desde }) => <ChipLuz texto="VIDEO INFORMATIVO · CONSULTÁ A TU VETERINARIO" y={185} desde={desde} color={ACERO} tamano={31} />;

// ---------- 8. paso cinco: clínica ----------
export const Clinica: React.FC = () => {
  const f = useCurrentFrame();
  const [lleva, aunque, dentro, org] = [useMomento("llevalo", 0.33), useMomento("aunque", 0.42), useMomento("dentro", 0.62), useMomento("órganos", 0.93)];
  const corte = lleva - 5;
  const z = 1 + 0.16 * tramoK(f, dentro - 6, dentro + 12) + 0.05 * tramoK(f, dentro + 12, dentro + 120);
  return (
    <AbsoluteFill>
      <Plano clip="llama" hasta={corte} ida={30} />
      <Plano clip="camilla" en={corte} ida={60} zoom={z} foco={[470, 900]} />
      <BordeAlarma fuerza={0.4 * tramoK(f, dentro, dentro + 10)} color="240,83,45" />
      <ChipLuz texto={<><Tinta c={PASO}>5</Tinta> · LLAMÁ Y SEGUÍ ENFRIANDO</>} y={300} desde={8} hasta={corte - 8} color={PASO} tamano={50} />
      <ChipLuz texto={<>A URGENCIAS <Tinta c={PASO}>✓</Tinta></>} y={300} desde={lleva} hasta={dentro - 8} color={PASO} tamano={74} />
      <ChipLuz texto="AUNQUE SE VEA BIEN" y={425} desde={aunque + 4} hasta={dentro - 8} color={PASO} tamano={46} />
      <ChipLuz texto={<span style={fila}><IconoInterno color={ALERTA} />DAÑO INTERNO <Tinta c={ALERTA}>SILENCIOSO</Tinta></span>} y={315} desde={dentro} color={ALERTA} tamano={46} />
      <ChipLuz texto="puede aparecer horas después" y={430} desde={Math.min(dentro + 34, org)} color={ALERTA} tamano={38} />
      <PildoraAviso desde={lleva + 10} />
      <Sfx archivo="timbre" en={10} volumen={0.12} duracion={26} />
      <Sfx archivo="pop" en={lleva} volumen={0.26} />
      <Sfx archivo="subgrave" en={dentro} volumen={0.12} />
    </AbsoluteFill>
  );
};

// ---------- 9. aviso ----------
export const Aviso: React.FC = () => (
  <AbsoluteFill>
    <Plano clip="camilla_cara" ida={45} />
    <PildoraAviso desde={-20} />
    <Sfx archivo="acorde-sereno" en={4} volumen={0.13} />
  </AbsoluteFill>
);

const Botella: React.FC<{ color: string; llena?: boolean }> = ({ color, llena = true }) => (
  <g fill="none" stroke={color} strokeWidth={6} strokeLinejoin="round">
    <path d="M -9 -40 L 9 -40 L 9 -26 Q 20 -18 20 -6 L 20 34 Q 20 40 14 40 L -14 40 Q -20 40 -20 34 L -20 -6 Q -20 -18 -9 -26 Z" />
    {llena ? <path d="M -14 0 L 14 0 L 14 34 L -14 34 Z" fill={color} stroke="none" /> : null}
  </g>
);

// ---------- 10. cierre: pregunta y placa ----------
export const Cierre: React.FC = () => {
  const f = useCurrentFrame();
  const [agua, con] = [useMomento("agua", 0.3), useMomento("Contanos", 0.5)];
  return (
    <AbsoluteFill>
      <AbsoluteFill style={f >= con ? { filter: `blur(${14 * tramoK(f, con, con + 8)}px)`, scale: String(1 + 0.06 * tramoK(f, con, con + 8)) } : undefined}>
        <Plano clip="cierre" golpe={false} tramos={[[0, 36], [agua, 76], [con, 114], [con + 130, 149]]} />
      </AbsoluteFill>
      {f < con + 8 ? (
        <AbsoluteFill style={{ opacity: 1 - tramoK(f, con, con + 8) }}>
          <OpcionPildora x={540} y={225} desde={Math.max(0, agua - 28)} texto="SIEMPRE LLEVO AGUA" color={PASO} ancho={760} icono={<Botella color={PASO} />} />
          <OpcionPildora x={540} y={358} desde={Math.max(6, agua - 12)} texto="A VECES ME OLVIDO" color={AMBAR} ancho={760} icono={<Botella color={AMBAR} llena={false} />} />
        </AbsoluteFill>
      ) : null}
      <PlacaFinal desde={con} titulo="¿Salís a pasear con *agua fresca*?" tamanoTitulo={70} bajada="Comentá y compartilo" aviso="Contenido informativo · No reemplaza la consulta veterinaria" fondo={0.84} />
      {f >= con ? (
        <>
          <Aparecer desde={con + 20} x={868} y={682} tipo="pop">
            <IconoCompartir tam={88} color={AMBAR} />
          </Aparecer>
          <Aparecer desde={con + 34} x={540} y={1215} tipo="sube">
            <div style={{ display: "flex", gap: 28 }}>
              <IconoRed red="tiktok" tam={72} />
              <IconoRed red="facebook" tam={72} />
            </div>
          </Aparecer>
        </>
      ) : null}
      <Sfx archivo="toma-agua-perro" en={4} volumen={0.2} duracion={50} />
      <Sfx archivo="pop" en={Math.max(0, agua - 28)} volumen={0.26} />
      <Sfx archivo="pop" en={Math.max(6, agua - 12)} volumen={0.26} />
      <Sfx archivo="logro" en={con + 6} volumen={0.16} />
    </AbsoluteFill>
  );
};
