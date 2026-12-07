#!/bin/bash
# v28w (01/12/2026), sobre v28v: Lanzamiento en círculo según la técnica (Q 7 meteoritos, W 7 tornados, E anillo)
# (v28w.py). Sólo cambia war3map.j.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28w-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
9abd8e5e4a45978cdec80ac808f41c166ca7c2bc8b7829ca407728dd30668a96  TerrainDev-Titulo-v28v.w3x
5423976bc17f40910059cffb7e4580b7e8ea144cbd8f8f0c3b52c82673b8c4e9  TerrainDev-Titulo-v28v-intro-original.w3x
ffabd4810326038d35221ddcd8a7a3dfe316ca81b1f54504ea2981d59a3ddf8f  TerrainDev-Titulo-v28v-prueba.w3x
e82d617321b8c274f4dd4d110f4c1a95c4ebbaec3dd282fc474a9fa26eeeda43  TerrainDev-Titulo-v28v-lan.w3x
2f18a240657f0ed9bc78b2818ba6d468a9c62341caa079356a8f6d97ab3b2989  TerrainDev-Titulo-v28v-jugadores.w3x
c85d8f7f70b05284ba47713ed17f10f005d5d01364588b79719ed6732352f9d6  TerrainDev-Titulo-v28v-jugadores-registro.w3x
SUMS
for par in "v28v v28w" "v28v-intro-original v28w-intro-original" "v28v-prueba v28w-prueba" "v28v-lan v28w-lan" \
           "v28v-jugadores v28w-jugadores" "v28v-jugadores-registro v28w-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28w.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28w.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difiere sólo el j')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28w-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28w-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28w-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28w-lan/map.cfg
mkdir -p $P/jrx v28w-4j; $W mpq extract-all TerrainDev-Titulo-v28w-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28w-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28w-4j/map.cfg
[ "$(diff $P/4j.cfg v28w-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28w-4j/map.cfg
mkdir -p v28w-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28w-2j/map.cfg
[ "$(diff $P/4j.cfg v28w-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28w-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28w-4jb/map.cfg
[ "$(diff $P/4j.cfg v28w-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28w v28w-intro-original v28w-prueba v28w-jugadores v28w-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
