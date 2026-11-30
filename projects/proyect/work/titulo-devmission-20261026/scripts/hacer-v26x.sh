#!/bin/bash
# v26x (28/11/2026), sobre v26w: llamadas del jefe a 30 cada 25-30 s y título "Mapa N - Wave T" en Rush (v26x.py). Sólo el j. Seis variantes; la LAN y la de 4 rehacen su map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26x-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
59bcb1d1900d48ab33d82a3e385a3a08773ec24632d64d5be266e448cb232044  TerrainDev-Titulo-v26w-intro-original.w3x
9c060f8b022c177ed49659269ed035a68ea6f341ee702d7696f504e75d56d0e1  TerrainDev-Titulo-v26w-jugadores-registro.w3x
da78476fdfafbe452c12d37688354b87e83a9033bdad39e9adad50d949483802  TerrainDev-Titulo-v26w-jugadores.w3x
9718f71e0a0a58f0b8d1c064ff597e35170e084d790ce2c0690687184fc27ea1  TerrainDev-Titulo-v26w-lan.w3x
5fd8ffd11faca9d2b7c7ca453e2d84a258410da5b5ae275c9ff330ab52642b4d  TerrainDev-Titulo-v26w-prueba.w3x
de65fd06534d514d65f0fd7d18756cd1597444bf527976f94de06fd64465048e  TerrainDev-Titulo-v26w.w3x
SUMS
for par in "v26w v26x -" "v26w-intro-original v26x-intro-original -" "v26w-prueba v26x-prueba -" "v26w-lan v26x-lan -" \
           "v26w-jugadores v26x-jugadores -" "v26w-jugadores-registro v26x-jugadores-registro -"; do
  set -- $par; Bv=$1; N=$2; OP=$3; [ "$OP" = - ] && OP=
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v26x.py $Bv/war3map.j $N/war3map.j $OP > /dev/null || exit 1
  python3 -I scripts/v26x.py $Bv/war3map.j $P/dos.j $OP > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v26x-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v26x-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v26x-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v26x-lan/map.cfg
mkdir -p $P/jrx v26x-4j; $W mpq extract-all TerrainDev-Titulo-v26x-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v26x-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v26x-4j/map.cfg
[ "$(diff $P/4j.cfg v26x-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v26x-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26x v26x-intro-original v26x-prueba v26x-jugadores v26x-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
