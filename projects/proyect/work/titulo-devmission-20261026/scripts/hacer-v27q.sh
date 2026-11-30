#!/bin/bash
# v27q (29/11/2026), sobre v27p: vida de jefe +35 % por jugador y +100 por wave; Q (5 rayos) y W de Ivan cada 0,5 s
# (v27q.py, objetos_v27q.py). Cambian j y w3a. Seis variantes; LAN y 4 rehacen map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27q-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
6fb03a05595c11aa72237e6cf8c4a1013a7d6ed05505e7f118100bdfbd4b105f  TerrainDev-Titulo-v27p-intro-original.w3x
b35d4c01a8c701aae338fb317b5e6af6556c693d36420ec7bdaa3c22140a1823  TerrainDev-Titulo-v27p-jugadores-registro.w3x
e68eb7c46c13920f7a6a9a9bd885942e9f2cff7428e54da36c16236c010c6700  TerrainDev-Titulo-v27p-jugadores.w3x
dde5c8937455feafa2b576757eae8568fb2a998d7baf4e413bab98ddde691b54  TerrainDev-Titulo-v27p-lan.w3x
e5fb3c24d62e6e9f156ab45f47eeaa924a87c16e9e9fd58c36c89fc12090bd15  TerrainDev-Titulo-v27p-prueba.w3x
75a8a526e8e393fb4d7c79790070421b487d1b42965beb818cbac02bacd62dac  TerrainDev-Titulo-v27p.w3x
SUMS
# Objetos: iguales en las seis bases; se hacen una vez.
for f in war3map.w3a; do
  $W extract TerrainDev-Titulo-v27p.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v27p-intro-original v27p-prueba v27p-lan v27p-jugadores v27p-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v27q.py $P/war3map.w3a $P/w3a || exit 1
python3 -I scripts/objetos_v27q.py $P/war3map.w3a $P/w3a2 > /dev/null || exit 1
for f in w3a; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3a $P/w3a >> $P/lista.tsv
for par in "v27p v27q" "v27p-intro-original v27q-intro-original" "v27p-prueba v27q-prueba" "v27p-lan v27q-lan" \
           "v27p-jugadores v27q-jugadores" "v27p-jugadores-registro v27q-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27q.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27q.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.w3a'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27q-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27q-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27q-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27q-lan/map.cfg
mkdir -p $P/jrx v27q-4j; $W mpq extract-all TerrainDev-Titulo-v27q-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27q-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27q-4j/map.cfg
[ "$(diff $P/4j.cfg v27q-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27q-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27q v27q-intro-original v27q-prueba v27q-jugadores v27q-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
