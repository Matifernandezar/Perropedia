#!/bin/bash
# Pasa las tomas renderizadas (PNG) a clips MP4 de 1080×1920 para usar con <ClipReal> / <Toma>.
# Uso: bash montar.sh <carpeta-de-tomas> <carpeta-recursos> <toma> [k]
#   k = 1: tal cual (bucles). k = 2, 4…: k cuadros de clip por cada uno renderizado (los intermedios se calculan por
#   movimiento): cámara lenta sin saltos. Acepta tomas a medias (--paso 2) y mezcladas (--completar a-b): cada tramo se
#   interpola con los cuadros que tiene y el clip queda siempre del mismo largo.
#   CRF=24 bash montar.sh …: clips más livianos (el pelo de cerca pesa mucho y no se nota la diferencia).
set -e
D=$(realpath "$1/$3"); OUT=$2/3d-$3.mp4; K=${4:-1}; T=$(mktemp -d); trap 'rm -r "$T"' EXIT
LISTA=($(ls "$D" | grep -E '^[0-9]{4}\.png$' | cut -c1-4)); N=${#LISTA[@]}
P=$((10#${LISTA[0]})); U=$((10#${LISTA[$((N-1))]}))
FINAL="scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:3:3:0"
CODEC="-c:v libx264 -preset slow -crf ${CRF:-18} -g 12 -bf 0 -pix_fmt yuv420p -movflags +faststart -an"
if [ "$K" = 1 ]; then
  # todos los cuadros, o --paso 2 (lo que falta se calcula por movimiento; los tramos rápidos, con todos: ver rapidos.py --faltan).
  # Nunca más de un cuadro calculado seguido.
  for i in $(seq 1 $((N-1))); do
    [ $((10#${LISTA[$i]} - 10#${LISTA[$((i-1))]})) -le 2 ] || { echo "$3: faltan cuadros después del ${LISTA[$((i-1))]}"; exit 1; }
  done
fi
if [ "$K" = 1 ] && [ $((U-P+1)) = "$N" ]; then
  ffmpeg -y -loglevel error -framerate 30 -start_number $P -i "$D/%04d.png" -vf "$FINAL" -r 30 $CODEC "$OUT"
else
  # tramos de paso parejo; cada uno termina en el cuadro con el que empieza el siguiente
  S=0; I=0
  while [ $I -lt $((N-1)) ]; do
    PASO=$((10#${LISTA[$((I+1))]} - 10#${LISTA[$I]})); J=$I
    while [ $J -lt $((N-1)) ] && [ $((10#${LISTA[$((J+1))]} - 10#${LISTA[$J]})) = $PASO ]; do J=$((J+1)); done
    mkdir "$T/$S"; C=0
    for x in $(seq $I $J); do ln -s "$D/${LISTA[$x]}.png" "$T/$S/$(printf %04d $C).png"; C=$((C+1)); done
    TOT=$(( (J-I)*PASO*K )); [ $J = $((N-1)) ] && TOT=$((TOT+1))
    MODO="minterpolate=fps=$((30*K*PASO)):mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none"
    # REALES=1: donde están todos los cuadros no se interpola, se repiten (movimientos muy rápidos sin «fantasmas»)
    # (con k = 1 siempre: no hay nada que calcular)
    { [ "$K" = 1 ] || [ "$REALES" = 1 ]; } && [ $PASO = 1 ] && MODO="fps=$((30*K))"
    # duplica el último cuadro para que minterpolate no se coma el final
    echo "ffmpeg -y -loglevel error -framerate 30 -i $T/$S/%04d.png -vf tpad=stop_mode=clone:stop=2,$MODO,setpts=N/30/TB -r 30 -frames:v $TOT -c:v libx264 -preset ultrafast -qp 4 -pix_fmt yuv444p $T/$S.mkv" >> "$T/tareas"
    echo "file '$T/$S.mkv'" >> "$T/partes"; S=$((S+1)); I=$J
  done
  xargs -P 2 -I{} sh -c "{}" < "$T/tareas"
  ffmpeg -y -loglevel error -f concat -safe 0 -i "$T/partes" -vf "$FINAL,setpts=N/30/TB" -r 30 $CODEC "$OUT"
fi
echo "$3: $N imágenes, ${S:-1} tramo(s) → $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$OUT") cuadros, $(du -h "$OUT" | cut -f1)"
