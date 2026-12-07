#!/bin/bash
# v28v (01/12/2026), sobre v28u: Invoker con W Tornado, E Deafening Blast, EMP pasivo que cura, Blast en círculo,
# 5 anillos en la R y marca visible del Sun Strike (v28v.py); botones y cartas DL0Y, DL0Z (objetos_v28v.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28v-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
54379e47e0d959d0d0eb94077e454139bd8f4b72f8e16b9788d3d7a4db663add  TerrainDev-Titulo-v28u.w3x
fae70a77e655b7597af03055646809d90c5c55fd2dbc7d62672ba24f2761a4ad  TerrainDev-Titulo-v28u-intro-original.w3x
1162211006938335aee277b949a0cff4481ac08a1dd71e35a7cde6190ea9d59a  TerrainDev-Titulo-v28u-prueba.w3x
725f5037ce977a503519ca4fcf69dac126733b9b25b6741de743f49d4b4c78ce  TerrainDev-Titulo-v28u-lan.w3x
a8d74083b3a19eb8fd963547ef4e81eef6a6804dfc9900a9dee67c5df328af16  TerrainDev-Titulo-v28u-jugadores.w3x
6ce9b41ce31d31f29a785a4a20140a53fd8296d4495c7216b019d40069f2b708  TerrainDev-Titulo-v28u-jugadores-registro.w3x
SUMS
for f in w3a w3b; do
  $W extract TerrainDev-Titulo-v28u.w3x war3map.$f -o $P/${f}0 > /dev/null || exit 1
  for v in v28u-intro-original v28u-prueba v28u-lan v28u-jugadores v28u-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x war3map.$f -o $P/otro > /dev/null && cmp -s $P/otro $P/${f}0 || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v28v.py $P/w3a0 $P/w3b0 $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v28v.py $P/w3a0 $P/w3b0 $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
for par in "v28u v28v" "v28u-intro-original v28v-intro-original" "v28u-prueba v28v-prueba" "v28u-lan v28v-lan" \
           "v28u-jugadores v28v-jugadores" "v28u-jugadores-registro v28v-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28v.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28v.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  $W mpq add $P/c0.w3x war3map.w3a --file $P/w3a -o $P/c2.w3x > /dev/null || exit 1
  $W mpq add $P/c2.w3x war3map.w3b --file $P/w3b -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  for f in w3a w3b; do $W extract $O war3map.$f -o $P/re > /dev/null && cmp -s $P/re $P/$f || { echo "$N: reextracción del $f distinta"; exit 1; }; done
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.w3a','war3map.w3b'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a y w3b')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28v-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28v-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28v-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28v-lan/map.cfg
mkdir -p $P/jrx v28v-4j; $W mpq extract-all TerrainDev-Titulo-v28v-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28v-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28v-4j/map.cfg
[ "$(diff $P/4j.cfg v28v-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28v-4j/map.cfg
mkdir -p v28v-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28v-2j/map.cfg
[ "$(diff $P/4j.cfg v28v-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28v-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28v-4jb/map.cfg
[ "$(diff $P/4j.cfg v28v-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28v v28v-intro-original v28v-prueba v28v-jugadores v28v-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
