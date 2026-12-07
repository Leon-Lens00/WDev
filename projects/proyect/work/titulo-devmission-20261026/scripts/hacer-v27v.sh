#!/bin/bash
# v27v (30/11/2026), sobre v27u: suelo de balas vaciado por escenario y claves 0/2 de DevWave_HT al morir (v27v.py).
# Sólo cambia el war3map.j de cada una de las seis variantes.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v27v-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
b244346a707a25b19b3c8028dad1aeb9e8c8ecd56c8db4c5ddf2a2be90be6238  TerrainDev-Titulo-v27u.w3x
6d8ceada809cdcb8a3fc71843a931c6aa53c0367f083c6a82ffc65b4075df0f1  TerrainDev-Titulo-v27u-intro-original.w3x
2df2a6287af51034a1e61bfb472ff569c10ff7c403a8412a32bdca4242eed043  TerrainDev-Titulo-v27u-prueba.w3x
833190a70d76bfff8cc61cbc4cab40c2e80c5dfc53490924d2598e7487e49eba  TerrainDev-Titulo-v27u-lan.w3x
c04b3425b9e866f5d5e9aa3b2a9d151f52f49805fec035063f13e2d92f0d79a9  TerrainDev-Titulo-v27u-jugadores.w3x
15f0f667d1bd33ad86be8c01157c7e02e031d412b4b27844877705822d20bc7e  TerrainDev-Titulo-v27u-jugadores-registro.w3x
SUMS
for par in "v27u v27v" "v27u-intro-original v27v-intro-original" "v27u-prueba v27v-prueba" "v27u-lan v27v-lan" \
           "v27u-jugadores v27v-jugadores" "v27u-jugadores-registro v27v-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27v.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v27v.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  $W mpq rebuild $P/c0.w3x -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('frente a $Bv: sólo cambia el j')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27v-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27v-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27v-lan/map.cfg || exit 1
mkdir -p $P/jrx v27v-4j; $W mpq extract-all TerrainDev-Titulo-v27v-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27v-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27v-4j/map.cfg
[ "$(diff $P/4j.cfg v27v-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
mkdir -p v27v-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27v-2j/map.cfg
[ "$(diff $P/4j.cfg v27v-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v27v-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27v-4jb/map.cfg
[ "$(diff $P/4j.cfg v27v-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27v v27v-intro-original v27v-prueba v27v-jugadores v27v-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
