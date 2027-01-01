// «Mueve la cola, pero no quiere que lo toques». Clips 3D de herramientas/3d/tomas_cola.py + dos de la biblioteca.
// Derecha e izquierda son las del perro; visto de atrás coinciden con las de la pantalla.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import canal from "../../../config/canal.json";
import { conNivelSfx, useMomento } from "../comun";
import { useEscena } from "../../video/contexto";
import { COLOR } from "../../marca/tema";
import { ArcoCola, BordeAlarma, CalloutLuz, ChipLuz, ChipTachado, CorazonLatido, Contador, CURVA, Pildora, Aparecer, PlacaFinal, Sacudida, SoloAca, TarjetaVotoLado, Tinta, recorrerToma, Toma3D, faseAcelerada, tramoK } from "../kit";

const { Sfx, SfxBucle } = conNivelSfx(0.5);
const AMBAR = COLOR.lima;
const ACERO = "#5C96C6"; // azul acero aclarado: se lee sobre fondo claro y oscuro
const DATO = COLOR.celeste;
const ALERTA = COLOR.coral;

const CLIPS = {
  gancho: [111, 1], detalle: [78, 1], tieso: [96, 1], retira: [117, 1], saludo: [90, 1], cuerpo: [72, 1], lado: [228, 1], llega: [78, 1], bari: [81, 1],
  bhumano: [129, 1], bperro: [129, 1], cerebro: [84, 2], pantalla: [195, 1], ansioso: [114, 1], colas: [114, 1],
  cola_amistosa: [63, 1], cola_alerta: [72, 1], parque_retrato: [90, 1],
} as const;

// Va y vuelve entre `b` y el final del clip cuando la voz dura más que la toma (vibraciones y meneos: el cambio de sentido no se nota).
const vaiven = (t: number, n: number, b = 0) => {
  const [m, a] = [n - 1, n - 1 - b];
  if (t <= m) return t;
  const r = (t - m) % (2 * a);
  return r <= a ? m - r : b + r - a;
};

// Un plano: se ve entre `en` y `hasta`; `c0` = cuadro del clip con el que entra (corre a velocidad real); `bucle` lo repite; `ida` lo hace ir y volver desde ese cuadro.
const Plano: React.FC<{ clip: keyof typeof CLIPS; en?: number; hasta?: number; c0?: number; velocidad?: number; bucle?: boolean; ida?: number; zoom?: number; foco?: [number, number]; golpe?: boolean; tramos?: [number, number][] }> = ({ clip, en = 0, hasta = 1e6, c0 = 0, velocidad = 1, bucle = false, ida, zoom = 1, foco = [540, 800], golpe = true, tramos }) => {
  const f = useCurrentFrame();
  if (f < en || f >= hasta) return null;
  const [n, k] = CLIPS[clip];
  const t = ((f - en) * velocidad) / k + c0;
  const z = zoom * (1 + (golpe && en > 0 ? 0.05 * (1 - tramoK(f, en, en + 9, CURVA.entra)) : 0));
  return <Toma3D toma={{ src: `3d/3d-${clip}.mp4`, n, k }} c={tramos ? recorrerToma(f, tramos) : bucle ? t % (n - 1) : ida !== undefined ? vaiven(t, n, ida) : t} zoom={z} foco={foco} />;
};

// ---------- 1. gancho ----------
export const Gancho: React.FC = () => {
  const f = useCurrentFrame();
  const no = useMomento("no quiere", 0.55);
  const z = 1 + 0.09 * tramoK(f, no + 1, no + 7, CURVA.entra) + 0.03 * tramoK(f, no + 7, no + 60);
  return (
    <AbsoluteFill>
      <Sacudida golpes={[no + 2]} fuerza={12}>
        <Plano clip="gancho" tramos={[[0, Math.max(0, 50 - no)], [no, 50], [no + 60, 110]]} zoom={z} foco={[520, 800]} />
      </Sacudida>
      <BordeAlarma fuerza={tramoK(f, no, no + 8) * 0.75} color="240,83,45" />
      <ChipTachado texto="¿SALUDA?" y={330} desde={-12} tacha={no + 1} color={AMBAR} />
      <Sfx archivo="unas-piso" en={2} volumen={0.16} duracion={26} />
      <Sfx archivo="freno" en={no} volumen={0.3} duracion={20} />
      <Sfx archivo="golpeblando" en={no + 2} volumen={0.4} />
    </AbsoluteFill>
  );
};

// ---------- 2. tensión ----------
export const Tension: React.FC = () => {
  const f = useCurrentFrame();
  const [alta, dura, vibra, eso] = [useMomento("alta", 0.2), useMomento("dura", 0.3), useMomento("vibra", 0.45), useMomento("Eso", 0.7)];
  return (
    <AbsoluteFill>
      <Plano clip="detalle" hasta={eso} ida={40} />
      <Plano clip="tieso" en={eso} c0={12} />
      <BordeAlarma fuerza={0.55 * tramoK(f, 0, 8)} color="240,83,45" />
      {([["ALTA", alta, 420], ["DURA", dura, 560], ["CORTITA", vibra, 700]] as const).map(([t, d, y]) => (
        <ChipLuz key={t} texto={t} x={745} y={y} desde={d} hasta={eso - 10} color={ALERTA} tamano={64} />
      ))}
      <ChipLuz texto="TENSIÓN" y={330} desde={eso + 4} color={ALERTA} tamano={88} />
      <Sfx archivo="pop" en={alta} volumen={0.3} />
      <Sfx archivo="pop" en={dura} volumen={0.3} />
      <Sfx archivo="vibracion" en={vibra} volumen={0.3} duracion={18} />
      <Sfx archivo="suspenso" en={eso} volumen={0.17} />
    </AbsoluteFill>
  );
};

// ---------- 3. la cola amistosa ----------
export const Amistosa: React.FC = () => {
  const [suelta, media, barre, todo] = [useMomento("suelta", 0.3), useMomento("media", 0.42), useMomento("barre", 0.55), useMomento("mueve", 0.78)];
  return (
    <AbsoluteFill>
      <Plano clip="saludo" hasta={suelta - 2} />
      <Plano clip="cola_amistosa" en={suelta - 2} hasta={todo - 1} bucle />
      <Plano clip="cuerpo" en={todo - 1} />
      <ChipLuz texto="SUELTA" y={300} desde={suelta} hasta={todo - 10} color={AMBAR} tamano={84} />
      <ChipLuz texto="A MEDIA ALTURA" y={425} desde={media} hasta={todo - 10} color={AMBAR} tamano={50} />
      <ArcoCola centro={[610, 850]} rx={270} ry={74} de={205} a={-25} punta="ambas" desde={barre} hasta={todo - 10} color={AMBAR} />
      <ChipLuz texto={<>MUEVE <Tinta c={AMBAR}>TODO EL CUERPO</Tinta></>} y={330} desde={todo + 6} color={AMBAR} tamano={54} />
      <Sfx archivo="calidez" en={0} volumen={0.13} />
      <Sfx archivo="pop" en={suelta} volumen={0.28} />
      <Sfx archivo="whoosh" en={barre} volumen={0.18} />
      {[0, 14, 28].map((d) => (
        <Sfx key={d} archivo="golpeblando" en={todo + d} volumen={0.13} />
      ))}
    </AbsoluteFill>
  );
};

// ---------- 4. la pista ----------
export const Lado: React.FC = () => {
  const [pista, que] = [useMomento("pista", 0.25), useMomento("qué lado", 0.8)];
  return (
    <AbsoluteFill>
      <Plano clip="lado" />
      <ChipLuz texto={<>LA <Tinta c={DATO}>PISTA</Tinta></>} y={320} desde={pista} color={DATO} tamano={84} />
      <ArcoCola centro={[540, 1010]} rx={400} ry={150} de={168} a={12} punta="ambas" desde={que - 10} color={DATO} />
      <ChipLuz texto="IZQUIERDA" x={255} y={1255} desde={que} color={DATO} tamano={46} />
      <ChipLuz texto="DERECHA" x={835} y={1255} desde={que + 5} color={DATO} tamano={46} />
      <ChipLuz texto="?" x={540} y={1255} desde={que + 9} color={DATO} tamano={60} />
      <Sfx archivo="duda" en={pista} volumen={0.22} />
      <Sfx archivo="clic" en={que} volumen={0.4} />
      <Sfx archivo="clic" en={que + 5} volumen={0.4} />
    </AbsoluteFill>
  );
};

// ---------- 5. el experimento de Bari ----------
export const Experimento: React.FC = () => {
  const [treinta, cuando, carga, der, ante, izq] = [useMomento("treinta", 0.13), useMomento("Cuando", 0.25), useMomento("cargaba", 0.46), useMomento("derecha", 0.58), useMomento("Ante", 0.63), useMomento("izquierda", 0.93)];
  const hum = useMomento("humano", 0.35);
  const giraP = Math.max(ante + 60, izq - 16);
  return (
    <AbsoluteFill>
      <Plano clip="bari" hasta={cuando - 2} />
      <Plano clip="bhumano" en={cuando - 2} hasta={ante - 2} c0={Math.max(0, 66 - (carga - cuando + 2))} />
      <Plano clip="bperro" en={ante - 2} c0={Math.max(0, 78 - (giraP - ante + 2))} />
      <Aparecer desde={treinta} hasta={cuando - 10} x={540} y={330} tipo="pop">
        <Pildora color={DATO} tamano={84} texto={<><Contador valor={30} desde={treinta} duracion={14} estilo={{ color: DATO }} /> PERROS</>} />
      </Aparecer>
      <ChipLuz texto="Univ. de Bari, 2007" y={450} desde={treinta + 8} hasta={cuando - 10} color={DATO} tamano={42} />
      <ChipLuz texto="SU HUMANO" y={320} desde={hum} hasta={ante - 10} color={AMBAR} tamano={64} />
      <ArcoCola centro={[560, 1180]} rx={420} ry={150} de={92} a={14} desde={carga + 8} hasta={ante - 10} color={AMBAR} />
      <ChipLuz texto={<>A LA <Tinta c={AMBAR}>DERECHA</Tinta></>} x={770} y={910} desde={der} hasta={ante - 10} color={AMBAR} tamano={50} />
      <ChipLuz texto="PERRO DESCONOCIDO" y={205} desde={ante + 14} color={ACERO} tamano={56} />
      <ArcoCola centro={[560, 1180]} rx={420} ry={150} de={88} a={166} desde={giraP + 8} color={ACERO} />
      <ChipLuz texto={<>A LA <Tinta c={ACERO}>IZQUIERDA</Tinta></>} x={300} y={910} desde={izq} color={ACERO} tamano={50} />
      <Sfx archivo="ding" en={treinta} volumen={0.22} />
      <Sfx archivo="pop" en={hum} volumen={0.3} />
      <Sfx archivo="whoosh" en={carga + 4} volumen={0.18} />
      <Sfx archivo="unas-piso" en={ante} volumen={0.2} duracion={28} />
      <Sfx archivo="golpeblando" en={ante + 14} volumen={0.3} />
      <Sfx archivo="whoosh" en={giraP + 4} volumen={0.18} />
    </AbsoluteFill>
  );
};

// ---------- 6. por qué ----------
export const Cerebro: React.FC = () => {
  const [mitad, contra] = [useMomento("mitad", 0.3), useMomento("lado contrario", 0.68)];
  return (
    <AbsoluteFill>
      <Plano clip="cerebro" c0={Math.max(0, 47 - contra / 2)} />
      <CalloutLuz de={[395, 470]} a={[260, 300]} texto={<>MITAD <Tinta c={AMBAR}>IZQUIERDA</Tinta></>} color={AMBAR} desde={mitad} tamano={42} punto={false} />
      <ArcoCola centro={[500, 1130]} rx={260} ry={130} de={95} a={25} desde={contra + 4} color={AMBAR} />
      <ChipLuz texto={<>COLA A LA <Tinta c={AMBAR}>DERECHA</Tinta></>} x={300} y={1225} desde={contra + 8} color={AMBAR} tamano={46} />
      <Sfx archivo="clic" en={mitad} volumen={0.35} />
      <Sfx archivo="roce" en={contra} volumen={0.3} />
      <Sfx archivo="resorte" en={contra + 3} volumen={0.18} />
    </AbsoluteFill>
  );
};

// ---------- 7. otros perros lo notan ----------
export const Notan: React.FC = () => {
  const f = useCurrentFrame();
  const [raro, carg, pus, ans, cor] = [useMomento("otros", 0.17), useMomento("cargadas", 0.48), useMomento("pusieron", 0.68), useMomento("ansiosos", 0.76), useMomento("corazón", 0.86)];
  const { duracion } = useEscena();
  const fase = faseAcelerada(f, cor, duracion - 6, 1 / 24, 1 / 11);
  const late = Math.pow(Math.max(0, Math.sin(fase * Math.PI)), 6);
  // La cola de la silueta se carga a la izquierda (cuadro 129) en «cargadas»: lo que sobra antes se gana yendo y volviendo desde un extremo del vaivén (98).
  const d = Math.max(0, carg - 129) / 2;
  const tramos: [number, number][] = [[0, Math.max(0, 129 - carg)], ...(d > 0 ? ([[98, 98], [98 + d, 98 - d]] as [number, number][]) : []), [carg, 129], [carg + 65, 194]];
  return (
    <AbsoluteFill>
      <Plano clip="pantalla" hasta={pus - 2} tramos={tramos} />
      <Plano clip="ansioso" en={pus - 2} c0={2} />
      <ChipLuz texto={<>OTROS PERROS <Tinta c={DATO}>LO NOTAN</Tinta></>} y={255} desde={raro} hasta={carg - 8} color={DATO} tamano={54} />
      <ChipLuz texto={<>COLA A LA <Tinta c={ACERO}>IZQUIERDA</Tinta></>} y={255} desde={carg} hasta={pus - 10} color={ACERO} tamano={54} />
      <ChipLuz texto="43 PERROS · 2013" y={300} desde={pus + 4} color={DATO} tamano={54} />
      <ChipLuz texto="MÁS ANSIOSOS" y={420} desde={ans} color={ACERO} tamano={54} />
      {f >= cor && (
        <Aparecer desde={cor} x={235} y={670} tipo="pop">
          <div style={{ position: "relative", width: 0, height: 0, scale: String(1 + 0.1 * late) }}>
            <CorazonLatido x={0} y={0} tam={210} periodo={1e9} color={ALERTA} />
          </div>
        </Aparecer>
      )}
      <Sfx archivo="misterio" en={0} volumen={0.2} />
      <Sfx archivo="interruptor" en={raro + 20} volumen={0.3} />
      <Sfx archivo="whoosh" en={carg} volumen={0.16} />
      <Sfx archivo="gemido-perro" en={ans + 2} volumen={0.16} duracion={26} />
      {[0, 20, 36, 49].map((d) => (
        <Sfx key={d} archivo="latido" en={cor + d} volumen={0.28} duracion={14} />
      ))}
    </AbsoluteFill>
  );
};

// ---------- 8. el error ----------
export const ErrorCola: React.FC = () => {
  const f = useCurrentFrame();
  const [error, solo, razas, enr, casi] = [useMomento("error", 0.1), useMomento("solo", 0.24), useMomento("razas", 0.44), useMomento("enroscada", 0.68), useMomento("casi", 0.84)];
  const corte = razas - 6;
  return (
    <AbsoluteFill>
      <Sacudida golpes={[error + 3]} fuerza={9}>
        <Plano clip="cola_alerta" hasta={corte} ida={0} zoom={1 + 0.1 * tramoK(f, error, corte)} foco={[230, 620]} />
      </Sacudida>
      {f < corte && <SoloAca centro={[205, 625]} rx={190} ry={235} fuerza={tramoK(f, solo - 6, solo + 4)} color={ALERTA} />}
      <Plano clip="colas" en={corte} c0={Math.max(0, 41 - (enr - corte))} />
      <ChipLuz texto={<><Tinta c={ALERTA}>ERROR:</Tinta> MIRAR SOLO LA COLA</>} y={330} desde={error} hasta={corte - 10} color={ALERTA} tamano={52} />
      <ChipLuz texto="ENROSCADA" y={420} desde={enr} hasta={casi - 8} color={DATO} tamano={76} />
      <ChipLuz texto="CASI SIN COLA" y={420} desde={casi + 4} color={DATO} tamano={76} />
      <Sfx archivo="golpe" en={error + 2} volumen={0.3} />
      <Sfx archivo="whoosh" en={corte + 12} volumen={0.16} />
      <Sfx archivo="pop" en={enr} volumen={0.3} />
      <Sfx archivo="pop" en={casi + 4} volumen={0.3} />
    </AbsoluteFill>
  );
};

// ---------- 9. leer al perro entero ----------
export const Leer: React.FC = () => {
  const [ore, boca, cue, pone, ace, dale] = [useMomento("orejas", 0.2), useMomento("boca", 0.3), useMomento("cuerpo", 0.37), useMomento("pone", 0.48), useMomento("no acerques", 0.62), useMomento("dale", 0.86)];
  const corte = pone - 4;
  return (
    <AbsoluteFill>
      <Plano clip="tieso" hasta={corte} ida={0} />
      <Plano clip="retira" en={corte} c0={Math.max(0, 16 - Math.max(0, ace - corte - 6))} />
      <CalloutLuz de={[565, 600]} a={[330, 380]} numero={1} texto="OREJAS" color={DATO} desde={ore} hasta={corte - 10} tamano={52} />
      <CalloutLuz de={[735, 775]} a={[860, 960]} numero={2} texto="BOCA" color={DATO} desde={boca} hasta={corte - 10} tamano={52} />
      <CalloutLuz de={[330, 905]} a={[235, 1130]} numero={3} texto="CUERPO" color={DATO} desde={cue} hasta={corte - 10} tamano={52} />
      <ChipLuz texto={<><Tinta c={ALERTA}>NO</Tinta> ACERQUES LA MANO</>} y={320} desde={ace} hasta={dale - 8} color={ALERTA} tamano={54} />
      <ChipLuz texto="DALE ESPACIO" y={320} desde={dale} color={ACERO} tamano={80} />
      <Sfx archivo="pop" en={ore} volumen={0.28} />
      <Sfx archivo="pop" en={boca} volumen={0.28} />
      <Sfx archivo="pop" en={cue} volumen={0.28} />
      <Sfx archivo="whoosh" en={ace + 6} volumen={0.16} />
      <Sfx archivo="unas-piso" en={dale - 4} volumen={0.13} duracion={24} />
      <Sfx archivo="acorde-sereno" en={dale} volumen={0.12} />
    </AbsoluteFill>
  );
};

const Flecha: React.FC<{ color: string; izquierda?: boolean }> = ({ color, izquierda = false }) => (
  <svg width={150} height={84} viewBox="-75 -42 150 84" style={{ scale: izquierda ? "-1 1" : undefined }}>
    <path d="M -62 0 L 24 0" stroke={color} strokeWidth={18} strokeLinecap="round" />
    <path d="M 62 0 L 18 -30 L 18 30 Z" fill={color} stroke={color} strokeWidth={8} strokeLinejoin="round" />
  </svg>
);

// ---------- 10. cierre: votación y placa ----------
export const Cierre: React.FC = () => {
  const f = useCurrentFrame();
  const [llegues, mira, der, izq, con] = [useMomento("llegues", 0.06), useMomento("miralo", 0.18), useMomento("derecha", 0.4), useMomento("izquierda", 0.48), useMomento("Contanos", 0.56)];
  // La cola llega a la derecha justo en «derecha» (cuadro 152 del clip) y a la izquierda justo en «izquierda» (164 + 24 por vaivén).
  const vueltas = 24 * Math.max(0, Math.round((izq - der - 18) / 24));
  const tramos: [number, number][] = [[der - 72, 78], [der + 2, 150], [der + 8, 154], [izq + 3, 162 + vueltas], [izq + 20, 167 + vueltas], [izq + 20 + 60 - vueltas, 227]];
  return (
    <AbsoluteFill>
      <Plano clip="llega" hasta={mira} c0={Math.max(0, 66 - mira)} />
      <Plano clip="lado" en={mira} hasta={con + 10} tramos={tramos} />
      <TarjetaVotoLado letra="A" texto="DERECHA" icono={<Flecha color={AMBAR} />} color={AMBAR} borde={AMBAR} desde={der} x={795} y={400} ancho={400} alto={300} elegida={tramoK(f, der, der + 6) * (1 - tramoK(f, izq, izq + 6))} />
      <TarjetaVotoLado letra="B" texto="IZQUIERDA" icono={<Flecha color={ACERO} izquierda />} color={ACERO} borde={ACERO} desde={izq} x={285} y={400} ancho={400} alto={300} elegida={tramoK(f, izq, izq + 6)} />
      {f >= con && <div style={{ position: "absolute", inset: 0, opacity: tramoK(f, con, con + 10) }}><AbsoluteFill style={{ filter: "blur(16px)", scale: "1.08" }}><Plano clip="parque_retrato" en={con} ida={0} golpe={false} /></AbsoluteFill></div>}
      <PlacaFinal desde={con} titulo="¿A la *derecha* o a la *izquierda*?" tamanoTitulo={70} bajada="¿A o B? Contanos abajo" aviso={canal.aviso} fondo={0.8} />
      <Sfx archivo="llaves" en={Math.max(0, llegues - 8)} volumen={0.26} duracion={40} />
      <SfxBucle archivo="unas-piso" en={llegues + 6} hasta={mira} largo={24} volumen={0.16} />
      <Sfx archivo="pop" en={der} volumen={0.32} />
      <Sfx archivo="pop" en={izq} volumen={0.32} />
      <Sfx archivo="logro" en={con + 6} volumen={0.18} />
      <Sfx archivo="jadeo-perro" en={con + 34} volumen={0.14} duracion={60} />
    </AbsoluteFill>
  );
};
