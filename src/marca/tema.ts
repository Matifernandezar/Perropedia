// Identidad visual del canal. Cambiá acá colores y nombre; todo el sistema los toma de este archivo.
import canal from "../../config/canal.json";

export const MARCA = {
  nombre: canal.nombre,
  usuario: canal.usuario,
  personaje: canal.personaje.nombre,
  lema: canal.lema,
  redes: ((canal as { redes?: { red: "facebook" | "instagram" | "youtube" | "tiktok"; nombre: string; usuario: string }[] }).redes ?? []),
};

export const COLOR = {
  // Los NOMBRES vienen del canal hermano y los usa todo el kit: cambiá los valores, no los nombres.
  // Ámbar/dorado = vínculo, energía y juego · turquesa/azul acero = datos, calma y prevención · rojo-naranja = solo alertas o errores.
  // Fondos (tinta azulada)
  fondo: "#17222E",
  fondoAlto: "#24384A",
  fondoMatiz: "#2E2A26",
  panel: "rgba(255,255,255,0.06)",
  panelFuerte: "rgba(23,34,46,0.78)",
  borde: "rgba(255,255,255,0.14)",
  // Texto
  tinta: "#FFF6E8",
  tintaSuave: "#C6D2DC",
  tintaOscura: "#17222E",
  // Acentos semánticos
  lima: "#F5A524", // ámbar: vínculo, energía, palabra destacada
  coral: "#F0532D", // rojo-naranja: SOLO alerta de salud o error a evitar
  ambar: "#FFD27A", // dorado claro: juego, ternura
  celeste: "#27B5B0", // turquesa: dato, calma, prevención
  turquesa: "#4A7FA7", // azul acero: dato científico
  violeta: "#8FB3CC", // celeste acero suave: apoyo
} as const;

export type Acento = "lima" | "coral" | "ambar" | "celeste" | "turquesa" | "violeta";

export const colorAcento = (a: Acento | undefined, porDefecto: Acento = "lima"): string =>
  COLOR[a ?? porDefecto];

export const SOMBRA_TEXTO =
  "0 6px 0 rgba(0,0,0,0.35), 0 0 28px rgba(0,0,0,0.55)";

// Zonas seguras. En Shorts la interfaz de YouTube tapa la franja inferior y el lateral derecho.
export const zonas = (ancho: number, alto: number) => {
  const vertical = alto > ancho;
  if (vertical) {
    const k = ancho / 1080;
    return {
      vertical,
      k,
      lateral: Math.round(80 * k),
      lateralDerechoUI: Math.round(150 * k), // botones de me gusta / comentar
      superior: Math.round(170 * k),
      tituloAlto: Math.round(470 * k),
      escenarioArriba: Math.round(640 * k),
      escenarioAbajo: Math.round(1500 * k),
      subtitulosCentroY: Math.round(1330 * k),
      inferiorUI: Math.round(400 * k), // franja con título/canal de YouTube
    };
  }
  const k = alto / 1080;
  return {
    vertical,
    k,
    lateral: Math.round(110 * k),
    lateralDerechoUI: Math.round(110 * k),
    superior: Math.round(80 * k),
    tituloAlto: Math.round(200 * k),
    escenarioArriba: Math.round(260 * k),
    escenarioAbajo: Math.round(860 * k),
    subtitulosCentroY: Math.round(930 * k),
    inferiorUI: Math.round(60 * k),
  };
};

// Tamaños mínimos de texto (escala con el ancho/alto de la composición).
export const TIPO = {
  titulo: 104,
  tituloMin: 84,
  subtitulo: 64,
  etiqueta: 46,
  apoyo: 44,
  nota: 34,
};
