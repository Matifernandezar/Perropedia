#!/bin/bash
# Renderiza y monta las tomas de un episodio en calidad final. Se puede cortar y relanzar: saltea los cuadros hechos.
# Uso: PY=~/bl/bin/python bash episodio.sh <módulo> <carpeta-de-cuadros> <recursos/3d> <vuelta> "toma:modo:k …"
#   vuelta 1 = todas a medio paso (lo que falta se calcula): clips en calidad final para armar el borrador en la mitad del tiempo.
#   vuelta 2 = completa y vuelve a montar: modo «todos» = cada cuadro; «rapidos» = solo donde algo se mueve rápido.
#   k 2 = tomas pensadas a 15 cuadros por segundo (van completas desde la vuelta 1).
cd "$(dirname "$0")"; M=$1; D=$2; OUT=$3; V=$4; mkdir -p "$D" "$OUT"; PY=${PY:-python3}
r() { timeout 6900 "$PY" rodaje.py "$M" "$D" "$T" --escala 90 --spp 6 --dens 0.7 --hilos 2 "$@" 2>&1 | grep -v CUEW | tail -1; }
for x in $5; do
  IFS=: read -r T MODO K <<< "$x"
  [ -e "$D/$T.v$V" ] && continue
  [ "$V" = 2 ] && [ "$K" = 2 ] && continue
  P=1; [ "$V" = 1 ] && [ "$K" = 1 ] && P=2
  if [ "$V" = 2 ] && [ "$MODO" = rapidos ]; then
    F=$("$PY" rapidos.py "$D" --faltan "$T")
    for k in 0 1; do
      G=$(tr , '\n' <<< "$F" | awk -v r=$k 'NF && NR%2==r' | paste -sd,)
      [ -z "$G" ] || r --cuadros "$G" &
    done; wait
  else
    for p in 0/2 1/2; do r --paso $P --parte $p & done; wait
  fi
  CRF=${CRF:-22} bash montar.sh "$D" "$OUT" "$T" "$K" && touch "$D/$T.v$V" && echo "$(date +%H:%M) $T vuelta $V"
done
echo FIN
