#!/bin/bash
# v26y (28/11/2026), sobre v26x: sonidos reutilizados por archivo (memoria) y registro de handles cada 60 s (v26y.py). Sólo el j. Seis variantes; la LAN y la de 4 rehacen su map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26y-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
e0fbcdef3c539e489741a0c45020583ef94e8c8c5a6df4aeb9d995e72503334a  TerrainDev-Titulo-v26x-intro-original.w3x
185a4d8f517d5cb4010e41a3698633f7c4fe2b6e8d32d41c005ce3efd8bc04f9  TerrainDev-Titulo-v26x-jugadores-registro.w3x
ac6765d7d03577743180b9a2cb565cdf786ecf08b85caeeade30128279e7861b  TerrainDev-Titulo-v26x-jugadores.w3x
88dc3a9732c51aabe8e13616c90a08e4fa5b59f4036fba12a9a698f1a238d508  TerrainDev-Titulo-v26x-lan.w3x
6c7e83d2dbb8e2f00259085128a8812e86e7f11d4c272a6e5b76fb11c138625b  TerrainDev-Titulo-v26x-prueba.w3x
8bc81aa555ac3acec9adde333e58850dd46618b1e08ef2f999aa4119a31ba04f  TerrainDev-Titulo-v26x.w3x
SUMS
for par in "v26x v26y -" "v26x-intro-original v26y-intro-original -" "v26x-prueba v26y-prueba -" "v26x-lan v26y-lan -" \
           "v26x-jugadores v26y-jugadores -" "v26x-jugadores-registro v26y-jugadores-registro -"; do
  set -- $par; Bv=$1; N=$2; OP=$3; [ "$OP" = - ] && OP=
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v26y.py $Bv/war3map.j $N/war3map.j $OP > /dev/null || exit 1
  python3 -I scripts/v26y.py $Bv/war3map.j $P/dos.j $OP > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v26y-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v26y-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v26y-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v26y-lan/map.cfg
mkdir -p $P/jrx v26y-4j; $W mpq extract-all TerrainDev-Titulo-v26y-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v26y-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v26y-4j/map.cfg
[ "$(diff $P/4j.cfg v26y-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v26y-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26y v26y-intro-original v26y-prueba v26y-jugadores v26y-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
