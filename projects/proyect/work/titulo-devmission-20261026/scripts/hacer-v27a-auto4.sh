#!/bin/bash
# v27a-auto4 (28/11/2026), sobre v27a-jugadores-registro: técnicas automáticas en los jugadores 2-8 para la prueba de
# memoria con 4 en LAN (auto4_v27a.py). Sólo el j; rehace el map.cfg de 4 (huecos rojo, verde azulado, amarillo, rosa).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27a-auto4-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
echo "8233f9b137de0de9c2f862ad821d72c6ceb5ca49591311cc734f75be9c0a127b  TerrainDev-Titulo-v27a-jugadores-registro.w3x" | sha256sum -c --quiet || exit 1
B=TerrainDev-Titulo-v27a-jugadores-registro.w3x; N=v27a-auto4; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
$W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j v27a-jugadores-registro/war3map.j || { echo "base distinta"; exit 1; }
python3 -I scripts/auto4_v27a.py v27a-jugadores-registro/war3map.j $N/war3map.j > /dev/null || exit 1
python3 -I scripts/auto4_v27a.py v27a-jugadores-registro/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "dos pasadas distintas"; exit 1; }
bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
$W mpq add $B war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null || exit 1
{ head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
[ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "cabecera"; exit 1; }
$W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "reextracción distinta"; exit 1; }
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB']);print('difiere sólo war3map.j')" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/x; $W mpq extract-all $O -o $P/x > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py $O $P/x $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > $N/map.cfg
[ "$(diff $P/4j.cfg $N/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' $N/map.cfg
