#!/bin/bash
# v23i (24/11/2026): Gold Port como arena de la partida, al este de la ciudad (mapa de 352 × 272). Terreno con
# goldport_pegar.py sobre el de v23h; puntos de Leon en puntos/guardado-goldport-1532 (v23i.py). Enemigos sin cambios.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v23i-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/t0 $P/t1
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
G=puntos/guardado-goldport-1532
[ "$(sha256sum $G/GoldPort-Puntos.w3x | cut -c1-16)" = ee86efce465e4dfd ] || { echo "guardado de Leon distinto"; exit 1; }
[ "$(sha256sum fuentes/goldport/GoldPort2.8.2.w3x | cut -c1-16)" = 8e1d6aa51b4d5722 ] || { echo "Gold Port distinto"; exit 1; }
TER="war3map.w3e war3map.wpm war3map.shd war3map.doo war3map.w3i"
for f in $TER; do
  $W extract TerrainDev-Titulo-v23h.w3x $f -o $P/t0/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v23h-prueba.w3x $f -o $P/t1/$f > /dev/null || exit 1
  cmp -s $P/t0/$f $P/t1/$f || { echo "$f distinto entre bases"; exit 1; }
done
mkdir -p v23i/terreno
python3 -I scripts/goldport_pegar.py $P/t0 fuentes/goldport/x $P/t0/war3map.w3i v23i/terreno || exit 1
for par in "v23h 0485eca836ed0f04591af40f149c83d5ad20090cc45b4c0a69e6110981567407 v23i normal" \
           "v23h-prueba 34814dbf7b2d5eb426e982b6feeac39b3283dbd9646e8dcfab41c3fa5328ff69 v23i-prueba prueba"; do
  set -- $par; v=$1; H=$2; N=$3; m=$4
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23i.py $v/war3map.j $N/war3map.j $G/war3mapUnits.doo $a || exit 1
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  for f in $TER; do
    $W mpq add $P/c0.w3x $f --file v23i/terreno/$f -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  done
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  for f in $TER; do
    $W extract $O $f -o $P/re > /dev/null && cmp -s $P/re v23i/terreno/$f || { echo "$N: reextracción de $f distinta"; exit 1; }
  done
  $W mpq bytes-diff $B $O > $P/$N-diff.txt
  printf '%s\n' '(attributes)' '(listfile)' war3map.j $TER > $P/permitidos.txt
  D=$(sed -n '/^payloads that differ/,/^$/p' $P/$N-diff.txt | tail -n +2 | awk 'NF{print $1}')
  X=$(echo "$D" | grep -vxFf $P/permitidos.txt | grep .)
  [ -z "$X" ] || { echo "$N: cambió algo más: $X"; exit 1; }
  sed -n '/^only in [AB]/,/^$/p' $P/$N-diff.txt | grep -v '^only in' | grep -q . && { echo "$N: miembros añadidos o perdidos"; exit 1; }
  echo "$N: difieren $(echo "$D" | grep -c .): $(echo $D)"
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23i v23i-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
