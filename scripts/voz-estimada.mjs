// Voz ESTIMADA para un borrador mudo: escribe `recursos/palabras.json` con tiempos por palabra calculados con el ritmo real de la
// voz del canal (medido en videos ya narrados) y un `recursos/narracion.mp3` en silencio de la misma duración.
// Son MARCADORES: no commitearlos y borrarlos antes de generar la voz (`narrar-api`).
// Uso: node scripts/voz-estimada.mjs <video> [--ritmo=1]     después: node scripts/sincronizar.mjs <video>
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { argumentos, fallar, leerJSON, resolverProduccion, rutasVideo } from "./lib/comun.mjs";

const { opciones, sueltos } = argumentos();
const rutas = rutasVideo(resolverProduccion(sueltos[0]));
const meta = path.join(path.dirname(rutas.audio), "narracion.meta.json");
if (fs.existsSync(meta)) fallar("Este video ya tiene voz real (narracion.meta.json): no la piso con una estimada.");
const ritmo = Number(opciones.ritmo ?? 1);
const video = leerJSON(rutas.video);
const palabras = [];
let t = 0;
const r2 = (n) => Math.round(n * 100) / 100;
for (const e of video.escenas) {
  for (const texto of e.narracion.split(/\s+/).filter(Boolean)) {
    const letras = texto.replace(/[^\p{L}\p{N}]/gu, "").length;
    const dur = Math.max(0.09, 0.078 * letras - 0.08) * ritmo;
    palabras.push({ texto, inicio: r2(t), fin: r2(t + dur) });
    t += dur + (/[.?!]["»]?$/.test(texto) ? 0.2 : /[,:;]$/.test(texto) ? 0.1 : 0.083) * ritmo;
  }
}
const total = palabras.at(-1).fin + 0.15;
fs.writeFileSync(rutas.palabras, JSON.stringify({ origen: "estimado", palabras }, null, 1));
execFileSync("ffmpeg", ["-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", total.toFixed(2), "-b:a", "48k", rutas.audio]);
console.log(`✔ Voz estimada: ${palabras.length} palabras · ${total.toFixed(1)} s (marcadores: no commitear)`);
