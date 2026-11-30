#!/bin/bash
# v27m (29/11/2026), sobre v27l: vida de Rush por tier, voces de los pingüinos y YetixGemi con los jefes (v27m.py,
# pinguinos_v27m.sh). Cambian j e imp; dos mp3 nuevos. Seis variantes; LAN y 4 rehacen map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27m-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
7a16cd01612d27f2f0b5e534591bc4b19e420052b9996cf12e6d7848e5f15792  TerrainDev-Titulo-v27l-intro-original.w3x
e33a5308816d3a6dfd7b929a8c3adae98f7cf57d51356b8fb6a4ec84f0179b62  TerrainDev-Titulo-v27l-jugadores-registro.w3x
d5b29b7c3942ebef3525e7d43460586910401b4891d2fa71e2cd806a3a093e8d  TerrainDev-Titulo-v27l-jugadores.w3x
03808be78777701153e8dc2c0f3dd13c6b294624e7f3f47f68a0e24e80acda79  TerrainDev-Titulo-v27l-lan.w3x
be8dff29835e7d868873ea39900bb48320c99015161f4167503936bbbdbdcc55  TerrainDev-Titulo-v27l-prueba.w3x
f8dbffc77ec5041418bb736e150947f7fff7c619f53e6adc71f7cb7c5be487ff  TerrainDev-Titulo-v27l.w3x
SUMS
# Objetos: iguales en las seis bases; se hacen una vez.
for f in war3map.imp; do
  $W extract TerrainDev-Titulo-v27l.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v27l-intro-original v27l-prueba v27l-lan v27l-jugadores v27l-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
bash scripts/pinguinos_v27m.sh $P/pin > $P/pin.log || exit 1
cat $P/pin.log
: > $P/nuevos.tsv
for n in 1 2; do printf '%s\t%s\n' "war3mapImported\\PinguVoz$n.mp3" $P/pin/PinguVoz$n.mp3 >> $P/nuevos.tsv; done
python3 -I scripts/imp_v21e.py $P/war3map.imp $P/imp $P/nuevos.tsv || exit 1
python3 -I scripts/imp_v21e.py $P/war3map.imp $P/imp2 $P/nuevos.tsv > /dev/null || exit 1
for f in imp; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
: > $P/lista.tsv
printf '%s\t%s\n' war3map.imp $P/imp >> $P/lista.tsv
cat $P/nuevos.tsv >> $P/lista.tsv
for par in "v27l v27m" "v27l-intro-original v27m-intro-original" "v27l-prueba v27m-prueba" "v27l-lan v27m-lan" \
           "v27l-jugadores v27m-jugadores" "v27l-jugadores-registro v27m-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27m.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27m.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.imp'} and d['OnlyInA']==[] and set(d['OnlyInB'])=={'war3mapImported\\\\PinguVoz1.mp3','war3mapImported\\\\PinguVoz2.mp3'},(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, imp; nuevos 2 mp3')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27m-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27m-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27m-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27m-lan/map.cfg
mkdir -p $P/jrx v27m-4j; $W mpq extract-all TerrainDev-Titulo-v27m-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27m-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27m-4j/map.cfg
[ "$(diff $P/4j.cfg v27m-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27m-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27m v27m-intro-original v27m-prueba v27m-jugadores v27m-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
