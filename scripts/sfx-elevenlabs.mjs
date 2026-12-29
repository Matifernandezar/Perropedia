// Genera efectos de sonido con la API de efectos de ElevenLabs y los guarda en la plantilla (WAV 44,1 kHz mono).
// Uso: NODE_USE_ENV_PROXY=1 node scripts/sfx-elevenlabs.mjs [nombre …]   (sin nombres: los que falten de scripts/datos/sfx-elevenlabs.json)
//      --forzar regenera aunque exista. La clave la pone el proxy del entorno (secreto de red de api.elevenlabs.io): no se lee acá.
// Cada sonido queda anotado en producciones/_plantilla/recursos/sfx/CATALOGO.md (nombre, qué suena, duración, origen y pedido).
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const raiz = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const carpeta = path.join(raiz, "producciones/_plantilla/recursos/sfx");
const lista = JSON.parse(fs.readFileSync(path.join(raiz, "scripts/datos/sfx-elevenlabs.json"), "utf8"));
const args = process.argv.slice(2);
const forzar = args.includes("--forzar");
const pedidos = args.filter((a) => !a.startsWith("--"));
const elegidos = lista.filter((s) => (pedidos.length ? pedidos.includes(s.archivo) : forzar || !fs.existsSync(path.join(carpeta, `${s.archivo}.wav`))));

for (const s of elegidos) {
  const r = await fetch("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128", {
    method: "POST",
    headers: { "Content-Type": "application/json", "xi-api-key": process.env.ELEVENLABS_API_KEY || "proxy-injected" },
    body: JSON.stringify({ text: s.texto, duration_seconds: s.seg, prompt_influence: 0.6 }),
  });
  if (!r.ok) {
    console.error(`✗ ${s.archivo}: HTTP ${r.status} ${(await r.text()).slice(0, 200)}`);
    continue;
  }
  const mp3 = path.join(carpeta, `${s.archivo}.mp3`);
  fs.writeFileSync(mp3, Buffer.from(await r.arrayBuffer()));
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "44100", "-af", "loudnorm=I=-18:TP=-2", path.join(carpeta, `${s.archivo}.wav`)]);
  fs.unlinkSync(mp3);
  console.log(`✓ ${s.archivo}.wav (${s.seg} s)`);
}

// Catálogo legible de TODOS los sonidos de la plantilla.
const viejo = path.join(carpeta, "CATALOGO.md");
const texto = fs.existsSync(viejo) ? fs.readFileSync(viejo, "utf8") : "";
const filaVieja = (n) => texto.split("\n").find((l) => l.startsWith(`| \`${n}\` |`)); // conserva lo ya descrito a mano
const filas = fs.readdirSync(carpeta).filter((f) => f.endsWith(".wav")).sort().map((f) => {
  const n = f.replace(/\.wav$/, "");
  const el = lista.find((s) => s.archivo === n);
  const seg = Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path.join(carpeta, f)]).toString()).toFixed(1);
  return el ? `| \`${n}\` | ${el.es} | ${seg} s | ElevenLabs (efectos) | ${el.texto} |` : filaVieja(n) ?? `| \`${n}\` | efecto general | ${seg} s | sintético | — |`;
});
fs.writeFileSync(
  path.join(carpeta, "CATALOGO.md"),
  `# Catálogo de sonidos (\`<Sfx archivo="nombre" …/>\`)\n\nGenerado por \`scripts/sfx-elevenlabs.mjs\`. Para sumar uno: agregarlo a \`scripts/datos/sfx-elevenlabs.json\` y correr el script (gasta créditos: pedir OK antes).\n\n| nombre | qué suena | duración | origen | pedido (prompt) |\n|---|---|---|---|---|\n${filas.join("\n")}\n`,
);
console.log(`catálogo: ${filas.length} sonidos`);
