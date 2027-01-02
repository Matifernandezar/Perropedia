import type { Caption } from "@remotion/captions";
import type { Acento } from "../marca/tema";
import type { Expresion, Pose } from "../personajes/Lupe";

export type Formato = "short" | "largo";

// `entraEn`: palabra (o frase corta) de la narración de ESA escena que dispara la aparición.
// Si no se encuentra, se usa `entraEnFraccion` (0 a 1 de la escena).
export type Disparador = {
  entraEn?: string;
  entraEnFraccion?: number;
};

export type PersonajeEnEscena = {
  pose?: Pose;
  expresion?: Expresion;
  mirar?: "frente" | "izquierda" | "derecha" | "arriba" | "abajo";
  lado?: "izquierda" | "centro" | "derecha";
  oculto?: boolean;
};

export type Elemento = Disparador & {
  ilustracion: string; // nombre del catálogo (src/ilustraciones/catalogo.json)
  etiqueta?: string;
  acento?: Acento;
};

// Transición con la que ENTRA una escena (la escena anterior sale con la misma, para que se lea como un solo movimiento).
export type Transicion = "corte" | "barrido" | "destello" | "zoom";

export type EscenaBase = {
  id: string;
  transicion?: Transicion; // pisa la transición general del video para la entrada de esta escena
  narracion: string; // texto exacto que se locuta en esta escena
  personaje?: PersonajeEnEscena;
};

export type EscenaGancho = EscenaBase & {
  tipo: "gancho";
  titulo: string; // admite *palabra* destacada
  acento?: Acento;
  ilustracion?: string;
  dato?: string; // cifra o frase corta grande opcional (ej: "8 vasos?")
};

export type EscenaExplicacion = EscenaBase & {
  tipo: "explicacion";
  titulo?: string;
  acento?: Acento;
  pasos: Elemento[]; // 1 a 4 elementos conectados con flechas
  conectar?: boolean; // dibujar flechas entre pasos (por defecto sí)
  acercarA?: Disparador & { paso: number }; // zoom sobre un paso
};

export type LadoComparacion = Disparador & {
  etiqueta: string;
  ilustracion: string;
  valor?: number; // 0 a 100 para la barra
  textoValor?: string; // lo que se muestra (ej: "≈ 95 mg")
  nota?: string;
  tono?: "positivo" | "alerta" | "neutro";
};

export type EscenaComparacion = EscenaBase & {
  tipo: "comparacion";
  titulo?: string;
  izquierda: LadoComparacion;
  derecha: LadoComparacion;
};

export type NivelEvidencia = "demostrado" | "moderado" | "limitado" | "insuficiente";

export type EscenaMatiz = EscenaBase & {
  tipo: "matiz";
  titulo?: string; // por defecto "OJO"
  texto: string; // admite *palabra*
  evidencia: NivelEvidencia;
  fuente?: string; // crédito breve en pantalla (ej: "OMS, 2023")
};

export type EscenaCierre = EscenaBase & {
  tipo: "cierre";
  texto: string; // conclusión, admite *palabra*
  cta?: string;
  mostrarAviso?: boolean;
};

// Escena con animación a medida (personajes actuando, esquemas). `componente` = clave en src/especiales.
export type EscenaAnimada = EscenaBase & {
  tipo: "animada";
  componente: string;
  subtitulos?: "abajo" | "medio" | "ocultos";
};

export type Escena =
  | EscenaAnimada
  | EscenaGancho
  | EscenaExplicacion
  | EscenaComparacion
  | EscenaMatiz
  | EscenaCierre;

export type TipoEscena = Escena["tipo"];

export type Sincronia = {
  hash: string;
  metodo: "transcripcion" | "alineacion-api" | "estimado";
  duracionSeg: number;
  escenas: { id: string; inicioSeg: number; finSeg: number }[];
  subtitulos: Caption[];
};

export type VideoProps = {
  id: string;
  formato: Formato;
  escenas: Escena[];
  sincronia?: Sincronia | null;
  audio?: string | null; // archivo dentro de recursos/ (ej: "narracion.mp3")
  mostrarSubtitulos?: boolean;
  mostrarGuias?: boolean;
  reemplazosSubtitulos?: { de: string; a: string }[]; // ej: "te hache ce" se lee "THC" en pantalla
  pausas?: { enSeg: number; duracionSeg: number }[];
  marcaDeAgua?: boolean; // logo del canal + usuario de config/canal.json arriba a la izquierda durante todo el video
  // Acabado de imagen sobre todo el video (viñeta + grano fino). true = valores por defecto.
  acabado?: boolean | { vineta?: number; grano?: number };
  modoUnificado?: boolean; // película continua: sin placas «PARTE X» ni avisos de cierre de cada episodio
  colorSubtitulo?: string; // color de la palabra activa de los subtítulos (por defecto lima del canal)
  subtitulosBanda?: boolean; // subtítulos sobre banda oscura semitransparente (2–4 palabras por línea)
  // Transición general entre escenas (las escenas pueden pisarla con `transicion`). Sin esto: corte con un leve golpe de cámara.
  transiciones?: boolean | Transicion;
  segmentosAudio?: { desdeSeg: number; hastaSeg: number; enSeg: number }[]; // lo arma construirProps
  musica?: MusicaVideo; // música de fondo continua debajo de la voz (ver MusicaFondo.tsx)
  subtitulosDestacados?: FrasesDestacadas | FrasesDestacadas[]; // frases clave siempre resaltadas en los subtítulos; con una lista, cada grupo lleva su color (alerta, paso seguro…)
};

export type FrasesDestacadas = { frases: string[]; color?: string };

// Música de fondo: `archivo` = recursos/sfx/<archivo>.wav en bucle; `volumen` base (0.08 ≈ −22 dB, debajo de la voz);
// `porEscena` multiplica el volumen por id de escena (1,6 = crece); `silencios` = cortes breves al final de una palabra.
export type MusicaVideo = {
  archivo: string;
  volumen?: number;
  porEscena?: Record<string, number>;
  silencios?: { palabra: string; duracionSeg?: number; desdeSeg?: number }[];
  rampaSeg?: number; // cuánto tarda en pasar del volumen de una escena al de la siguiente (1 s)
  entradaSeg?: number;
  salidaSeg?: number; // fundido final (2,5 s)
};
