#!/bin/bash
# v23f (23/11/2026), tras jugar v23d: Mutación Evo sin niveles (2 por grupo en cada paso, la de unidad también a élites
# y jefe, la de élite también al jefe, 6 de jefe nuevas y 2 de élite) y Tauren: área jugable real (la arena de la
# ciudad quedaba fuera y cortaba Embestida, Roca y Bombardeo), con aturdir en el golpe de la Q y ralentizar en la R.
# Sólo cambia el j: v23f.py.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v23f-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
for par in "v23e 99b4fcfda520baccd50d4530df8f30c004acaf06eaefb924aa9c792ad464df2f v23f normal" \
           "v23e-prueba 1c6d355496a67a5f8630b6e12a6612c8f37371cc602b247b521e66eefc65ce33 v23f-prueba prueba"; do
  set -- $par; v=$1; H=$2; N=$3; m=$4
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23f.py $v/war3map.j $N/war3map.j $a || exit 1
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O > $P/$N-diff.txt
  printf '%s\n' '(attributes)' '(listfile)' war3map.j > $P/permitidos.txt
  D=$(sed -n '/^payloads that differ/,/^$/p' $P/$N-diff.txt | tail -n +2 | awk 'NF{print $1}')
  X=$(echo "$D" | grep -vxFf $P/permitidos.txt | grep .)
  [ -z "$X" ] || { echo "$N: cambió algo más: $X"; exit 1; }
  sed -n '/^only in [AB]/,/^$/p' $P/$N-diff.txt | grep -v '^only in' | grep -q . && { echo "$N: miembros añadidos o perdidos"; exit 1; }
  echo "$N: difieren $(echo "$D" | grep -c .): $(echo $D)"
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23f v23f-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
