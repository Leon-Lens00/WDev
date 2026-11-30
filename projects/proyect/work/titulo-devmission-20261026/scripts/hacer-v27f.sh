#!/bin/bash
# v27f (28/11/2026), sobre v27e: portales lanzados, pasiva del Tauren con espíritu de la R, tótem de la W grande y
# barras de jefe a 0,6 (v27f.py). Sólo el j. Seis variantes y auto4b; LAN y 4 rehacen map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27f-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
299abca7e5a698a568df9139ab66f372ef02a407c341d2639b210fe0c2821278  TerrainDev-Titulo-v27e.w3x
f4276d9d6807909f9e8caf8fee04b407909b2c55565e862ae221da4c29fe9f41  TerrainDev-Titulo-v27e-intro-original.w3x
e190dbd296e606d6d9d1b6c97e19e7a6c9eff32bbeb5b2928639f3c6c7cfe6b3  TerrainDev-Titulo-v27e-prueba.w3x
ce9ace2d419273386d525e560ef03c25176b715c3bbd5d928bc59a51080106df  TerrainDev-Titulo-v27e-lan.w3x
3e966f7dd0fc47baad60704151734ce3c74cf22de089fbd164aedaa845b1d74b  TerrainDev-Titulo-v27e-jugadores.w3x
f110c99fbc8e84c37b8c82613744a8aeacd5e7d2ffdd334c8a3f59998c1ea25e  TerrainDev-Titulo-v27e-jugadores-registro.w3x
SUMS
for par in "v27e v27f -" "v27e-intro-original v27f-intro-original -" "v27e-prueba v27f-prueba -" "v27e-lan v27f-lan -" \
           "v27e-jugadores v27f-jugadores -" "v27e-jugadores-registro v27f-jugadores-registro -"; do
  set -- $par; Bv=$1; N=$2; OP=$3; [ "$OP" = - ] && OP=
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27f.py $Bv/war3map.j $N/war3map.j $OP > /dev/null || exit 1
  python3 -I scripts/v27f.py $Bv/war3map.j $P/dos.j $OP > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB']);print('difiere sólo war3map.j')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27f-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27f-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27f-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27f-lan/map.cfg
mkdir -p $P/jrx v27f-4j; $W mpq extract-all TerrainDev-Titulo-v27f-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27f-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27f-4j/map.cfg
[ "$(diff $P/4j.cfg v27f-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27f-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27f v27f-intro-original v27f-prueba v27f-jugadores v27f-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
# auto4b sobre v27f-jugadores-registro (auto4b_v27f.py): sin calentar, balas infinitas, todos automáticos.
B=TerrainDev-Titulo-v27f-jugadores-registro.w3x; N=v27f-auto4b; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
$W extract $B war3map.j -o $P/a4base.j > /dev/null && cmp -s $P/a4base.j v27f-jugadores-registro/war3map.j || { echo "base distinta"; exit 1; }
python3 -I scripts/auto4b_v27f.py v27f-jugadores-registro/war3map.j $N/war3map.j > /dev/null || exit 1
python3 -I scripts/auto4b_v27f.py v27f-jugadores-registro/war3map.j $P/a4dos.j > /dev/null && cmp -s $P/a4dos.j $N/war3map.j || { echo "dos pasadas distintas"; exit 1; }
bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
$W mpq add $B war3map.j --file $N/war3map.j -o $P/a4c1.w3x > /dev/null || exit 1
{ head -c 512 $B; tail -c +513 $P/a4c1.w3x; } > $O
[ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "cabecera"; exit 1; }
$W extract $O war3map.j -o $P/a4re > /dev/null && cmp -s $P/a4re $N/war3map.j || { echo "reextracción distinta"; exit 1; }
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB']);print('difiere sólo war3map.j')" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/a4x; $W mpq extract-all $O -o $P/a4x > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py $O $P/a4x $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/a4.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/a4.cfg > $N/map.cfg
[ "$(diff $P/a4.cfg $N/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' $N/map.cfg
