#!/bin/bash
# Renderiza y monta los clips de la biblioteca (tomas_perro.py), de los más útiles a los menos. Se puede cortar y relanzar: saltea lo hecho.
# Uso: PY=~/bl/bin/python bash biblioteca.sh <carpeta-de-cuadros> [toma …]
#   Formato de la lista: toma:paso:k (paso 2 = la mitad de los cuadros, para movimientos lentos, completando solo los tramos rápidos; k 2 = tomas a 15 por segundo)
cd "$(dirname "$0")"; D=$1; shift; OUT=../../producciones/_biblioteca/3d; mkdir -p "$D" "$OUT"; PY=${PY:-python3}
LISTA="parque_trota:1:1 living_ladea:2:1 cola_amistosa:1:1 patio_ladra:1:1 cola_miedo:2:1 cola_alerta:1:1 parque_juego:1:1 cara_grunido:1:1 cara_ballena:2:1
patio_sacude:1:1 consultorio_pata:2:1 living_bosteza:2:1 familia:1:2 maqueta_hocicos:1:2 juguetes:1:2 consultorio_mesa:1:2 cara_relame:1:1 vereda_paseo:1:1
living_panza:2:1 patio_bebe:1:1 vereda_olfatea:2:1 parque_retrato:1:1"
for x in $LISTA; do
  IFS=: read -r T P K <<< "$x"
  [ $# = 0 ] || [[ " $* " == *" $T "* ]] || continue
  [ -s "$OUT/3d-$T.mp4" ] && continue
  for p in 0/2 1/2; do
    DENS=0.7 timeout 6900 "$PY" rodaje.py tomas_perro "$D" "$T" --escala 90 --spp 6 --dens 0.7 --hilos 2 --paso "$P" --parte $p 2>&1 | grep -v CUEW | tail -1 &
  done; wait
  # a medio paso, los tramos rápidos se completan con cuadros reales (si no, la pata o las orejas quedan «fantasma»)
  if [ "$P" = 2 ]; then
    F=$("$PY" rapidos.py "$D" --faltan "$T")
    for r in 0 1; do
      G=$(tr , '\n' <<< "$F" | awk -v r=$r 'NF && NR%2==r' | paste -sd,)
      [ -z "$G" ] || timeout 6900 "$PY" rodaje.py tomas_perro "$D" "$T" --escala 90 --spp 6 --dens 0.7 --hilos 2 --cuadros "$G" 2>&1 | grep -v CUEW | tail -1 &
    done; wait
  fi
  CRF=${CRF:-22} bash montar.sh "$D" "$OUT" "$T" "$K"
done
echo FIN
