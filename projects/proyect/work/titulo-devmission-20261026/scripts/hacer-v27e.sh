#!/bin/bash
# v27e (28/11/2026), sobre v27e: plan v27e (5 waves, dos jefes con portales, sobrecarga, cuchillo, cartas por tipo, presentación de
# dos jefes, técnicas de Tauren y Cairne) con v27e.py (+ v27e_b..e). Sólo el j. Seis variantes y auto4b; LAN y 4 rehacen map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27e-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
724eba93da309819f0bdf8b25cfb44db114592ee40b53f63f61154eebe967669  TerrainDev-Titulo-v27d.w3x
1966def801e32ce2f91c4ad63f37bb6299cb675525ae8710a24c1c36289300f6  TerrainDev-Titulo-v27d-intro-original.w3x
fdc786f677c1873e32eed1845254c41e91e58ab0050c9a88e9d0793b94c1384b  TerrainDev-Titulo-v27d-prueba.w3x
718f40965fad9ca2c3314fae8eca53dce8ef8c2e864f97508993b03777deea74  TerrainDev-Titulo-v27d-lan.w3x
e81dd063b83dec3aa38e62f348c9b8d86cbc7457e63c266fd54192260df81fec  TerrainDev-Titulo-v27d-jugadores.w3x
8509fa5fecb57bf2a163ea15cd94b18b1626da0ad2ec5863c12d250b07627717  TerrainDev-Titulo-v27d-jugadores-registro.w3x
SUMS
for par in "v27d v27e -" "v27d-intro-original v27e-intro-original -" "v27d-prueba v27e-prueba -" "v27d-lan v27e-lan -" \
           "v27d-jugadores v27e-jugadores -" "v27d-jugadores-registro v27e-jugadores-registro -"; do
  set -- $par; Bv=$1; N=$2; OP=$3; [ "$OP" = - ] && OP=
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27e.py $Bv/war3map.j $N/war3map.j $OP > /dev/null || exit 1
  python3 -I scripts/v27e.py $Bv/war3map.j $P/dos.j $OP > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27e-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27e-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27e-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27e-lan/map.cfg
mkdir -p $P/jrx v27e-4j; $W mpq extract-all TerrainDev-Titulo-v27e-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27e-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27e-4j/map.cfg
[ "$(diff $P/4j.cfg v27e-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27e-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27e v27e-intro-original v27e-prueba v27e-jugadores v27e-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
# auto4b sobre v27e-jugadores-registro (auto4b_v27e.py): sin calentar, balas infinitas, todos automáticos.
B=TerrainDev-Titulo-v27e-jugadores-registro.w3x; N=v27e-auto4b; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
$W extract $B war3map.j -o $P/a4base.j > /dev/null && cmp -s $P/a4base.j v27e-jugadores-registro/war3map.j || { echo "base distinta"; exit 1; }
python3 -I scripts/auto4b_v27e.py v27e-jugadores-registro/war3map.j $N/war3map.j > /dev/null || exit 1
python3 -I scripts/auto4b_v27e.py v27e-jugadores-registro/war3map.j $P/a4dos.j > /dev/null && cmp -s $P/a4dos.j $N/war3map.j || { echo "dos pasadas distintas"; exit 1; }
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
