#!/bin/bash
# v22x (23/11/2026): la partida en la ciudad de pattack130, al norte de Swamped. Normal sobre v22w; prueba sobre v22w-prueba.
# Cambian el j (v22x.py) y el terreno (terreno_v22x.py: w3e, wpm, shd, doo, w3i) desde puntos/guardado-ciudad-1048.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad/v22x-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
G=puntos/guardado-ciudad-1048
[ "$(sha256sum $G/Ciudad-Recortado.w3x | cut -c1-16)" = 9fc7c547843c40e8 ] || { echo "guardado de Leon distinto"; exit 1; }
TER="war3map.w3e war3map.wpm war3map.shd war3map.doo war3map.w3i"
# Terreno: de v22w (normal; los dos mapas comparten terreno) + guardado de Leon.
mkdir -p $P/b22w $P/p14g v22x/terreno
for f in $TER; do $W extract TerrainDev-Titulo-v22w.w3x $f -o $P/b22w/$f > /dev/null || exit 1; done
$W extract puntos/Swamped-Puntos-v14g.w3x war3map.w3e -o $P/p14g/war3map.w3e > /dev/null || exit 1
python3 -I scripts/terreno_v22x.py $P/b22w $G $P/p14g v22x/terreno || exit 1
for par in "v22w 03a41396c52cdad1677960eb910398cb6f18e8d90e05fef8cff1662df61a7f13 v22x normal" \
           "v22w-prueba 1ed96c6d46bcc5cd759e72abf50c4a54467587c7fda6a628f27d15fbf73f2c0f v22x-prueba prueba"; do
  set -- $par; v=$1; H=$2; N=$3; m=$4
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  for f in $TER; do
    $W extract $B $f -o $P/$f > /dev/null && cmp -s $P/$f $P/b22w/$f || { echo "$v: $f no es el de v22w"; exit 1; }
  done
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v22x.py $v/war3map.j $N/war3map.j $G/war3mapUnits.doo $a > /dev/null || exit 1
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x; i=0
  for f in war3map.j $TER; do
    [ $f = war3map.j ] && src=$N/war3map.j || src=v22x/terreno/$f
    $W mpq add $P/c$i.w3x $f --file $src -o $P/c$((i+1)).w3x > /dev/null || exit 1; i=$((i+1))
  done
  { head -c 512 $B; tail -c +513 $P/c$i.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  for f in war3map.j $TER; do
    [ $f = war3map.j ] && src=$N/war3map.j || src=v22x/terreno/$f
    $W extract $O $f -o $P/re > /dev/null && cmp -s $P/re $src || { echo "$N: reextracción de $f distinta"; exit 1; }
  done
  $W mpq bytes-diff $B $O > $P/$N-diff.txt
  D=$(sed -n '/^payloads that differ/,/^$/p' $P/$N-diff.txt | tail -n +2 | awk 'NF{print $1}' | sort | tr '\n' ' ')
  echo "$N: difieren $D"
  X=$(echo "$D" | tr ' ' '\n' | grep -vxE '\(attributes\)|\(listfile\)|war3map\.(j|w3e|wpm|shd|doo|w3i)|')
  [ -z "$X" ] || { echo "$N: cambió algo más: $X"; cat $P/$N-diff.txt; exit 1; }
  grep -i 'only in' $P/$N-diff.txt
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
# copias en WOE (Maps/Test), comprobadas byte a byte
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v22x v22x-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
