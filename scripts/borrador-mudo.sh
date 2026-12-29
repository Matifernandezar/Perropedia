#!/bin/bash
# Borrador mudo rápido (720×1280): video en tramos paralelos + pista de efectos aparte, sin pintar la imagen.
# Uso:  bash scripts/borrador-mudo.sh <id-del-video> [salida.mp4] [tramos a rehacer: 0 3 …]
#   Sin tramos: hace todo. Con tramos: rehace solo esos (si el cambio cae en esa parte) y vuelve a unir.
#   Antes hacen falta los marcadores y `node scripts/sincronizar.mjs <id>` (guía qa-rapido.md).
set -e
cd "$(dirname "$0")/.."
ID=$1; OUT=${2:-out/borradores/$1.mp4}; shift; [ $# -gt 0 ] && shift
[ -n "$ID" ] && [ -d "producciones/$ID" ] || { echo "No existe producciones/$ID"; exit 1; }
N=${N:-12}; PAR=${PAR:-4}; W=out/borradores/$ID-tramos; CLI=node_modules/@remotion/cli/remotion-cli.js
mkdir -p "$W" "$(dirname "$OUT")"
filtro() { grep -v -i "undici\|trace-warn\|docker\|memory\|cgroup" || true; }
node scripts/props-borrador.mjs "$ID" "$W/props.json" 2>&1 | filtro
rm -rf "$W/bundle" "$W/bundle-audio"
node $CLI bundle src/index.ts --out-dir="$W/bundle" --public-dir="producciones/$ID/recursos" --log=error 2>&1 | filtro
T=$(node $CLI compositions "$W/bundle" --props="$W/props.json" 2>/dev/null | awk '/^VideoNutricion /{print $4}')
[ -n "$T" ] || { echo "No pude leer la duración"; exit 1; }
P=$(( (T + N - 1) / N ))
if [ $# -gt 0 ]; then TRAMOS="$*"; else TRAMOS=$(seq 0 $((N - 1))); rm -f "$W"/v*.mp4; fi
# Audio: misma composición con la imagen oculta (no pinta nada, tarda segundos).
cp -r "$W/bundle" "$W/bundle-audio"
sed -i 's#</head>#<style>body>div{display:none!important}</style></head>#' "$W/bundle-audio/index.html"
node $CLI render "$W/bundle-audio" VideoNutricion "$W/audio.wav" --codec=wav --concurrency=2 --log=error --props="$W/props.json" 2>&1 | filtro
tramo() {
  a=$(($1 * P)); b=$(((($1 + 1)) * P - 1)); [ $b -ge "$T" ] && b=$((T - 1))
  node $CLI render "$W/bundle" VideoNutricion "$W/v$1.mp4" --frames=$a-$b --muted --codec=h264 --crf=21 --scale=0.6666666666666666 --concurrency=1 --offthreadvideo-cache-size-in-bytes=536870912 --log=error --props="$W/props.json" > "$W/v$1.log" 2>&1 \
    && echo "tramo $1 listo ($a–$b)" || { echo "tramo $1 FALLÓ: ver $W/v$1.log"; return 255; }
}
export -f tramo; export W T P CLI
echo $TRAMOS | tr ' ' '\n' | xargs -P "$PAR" -I{} bash -c 'tramo {}'
for i in $(seq 0 $((N - 1))); do echo "file 'v$i.mp4'"; done > "$W/lista.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$W/lista.txt" -i "$W/audio.wav" -c:v copy -c:a aac -b:a 160k -shortest "$OUT"
echo "Borrador: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s)"
