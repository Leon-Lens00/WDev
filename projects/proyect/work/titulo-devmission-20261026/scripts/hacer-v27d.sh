#!/bin/bash
# v27d (28/11/2026), sobre v27c: curación de enemigos sin fuga de eventos y registro a 3000 líneas (v27d.py). Sólo el j. Seis variantes; la LAN y la de 4 rehacen su map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27d-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
066b9fd77728b5928a7cc83fad4b031a7cdbbc66706233fa7ea27f78a6ef0be7  TerrainDev-Titulo-v27c.w3x
01c8984875b386d1c717fa2a02dbbf8f433a3acaa6b8412cc0927122c0b754db  TerrainDev-Titulo-v27c-intro-original.w3x
4a2178b058ee3f8887801ab661a409e2f467478de26571e97ac9e4393afd5b8f  TerrainDev-Titulo-v27c-prueba.w3x
a61c1d8f90a4006a80ccd41a7c439f8a730c02ff1165f6c51bc74db34bc01e2a  TerrainDev-Titulo-v27c-lan.w3x
e647e74d830367ce666ac5e4bcae53dcffad0bd6df0549c9c4e7460e310f5d4a  TerrainDev-Titulo-v27c-jugadores.w3x
47f0bf5317c34a7c24a14f966bf0be09ea4f561ca288471d67fa3824bcdf7f6c  TerrainDev-Titulo-v27c-jugadores-registro.w3x
SUMS
for par in "v27c v27d -" "v27c-intro-original v27d-intro-original -" "v27c-prueba v27d-prueba -" "v27c-lan v27d-lan -" \
           "v27c-jugadores v27d-jugadores -" "v27c-jugadores-registro v27d-jugadores-registro -"; do
  set -- $par; Bv=$1; N=$2; OP=$3; [ "$OP" = - ] && OP=
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27d.py $Bv/war3map.j $N/war3map.j $OP > /dev/null || exit 1
  python3 -I scripts/v27d.py $Bv/war3map.j $P/dos.j $OP > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27d-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27d-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27d-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27d-lan/map.cfg
mkdir -p $P/jrx v27d-4j; $W mpq extract-all TerrainDev-Titulo-v27d-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27d-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27d-4j/map.cfg
[ "$(diff $P/4j.cfg v27d-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27d-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27d v27d-intro-original v27d-prueba v27d-jugadores v27d-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
