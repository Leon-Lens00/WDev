#!/bin/bash
# v28r (30/11/2026), sobre v28q: Raising Heart al doble de escala y área, Renacer cada 30 s (v28r.py). Sólo cambia el j.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28r-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
94da1312451493e89983703bb3517f0e1095109dae8acedd111113acf165a865  TerrainDev-Titulo-v28q.w3x
d47c9584bdd3c7a7dda983957d32637aa8fe71e6968da40792b162f8a09b0d03  TerrainDev-Titulo-v28q-intro-original.w3x
692ebfbbfd64a8c9137b30b1e068472c17bb7f40482a732956e0d021da0135e2  TerrainDev-Titulo-v28q-prueba.w3x
b591702639d783c817957f03de386aeff856d700d9e2efd0c3b5102383f238ef  TerrainDev-Titulo-v28q-lan.w3x
b7fd8fc133f762b4321076d2186c98dab09e43c2eb57fc575c4c292011c42916  TerrainDev-Titulo-v28q-jugadores.w3x
6fc3ba4c5836831186d1114fedc1ce8958ed5d52953f0c055f4491019da8111b  TerrainDev-Titulo-v28q-jugadores-registro.w3x
SUMS
: > $P/lista.tsv
for par in "v28q v28r" "v28q-intro-original v28r-intro-original" "v28q-prueba v28r-prueba" "v28q-lan v28r-lan" \
           "v28q-jugadores v28r-jugadores" "v28q-jugadores-registro v28r-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28r.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28r.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difiere sólo el j')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28r-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28r-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28r-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28r-lan/map.cfg
mkdir -p $P/jrx v28r-4j; $W mpq extract-all TerrainDev-Titulo-v28r-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28r-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28r-4j/map.cfg
[ "$(diff $P/4j.cfg v28r-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28r-4j/map.cfg
mkdir -p v28r-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28r-2j/map.cfg
[ "$(diff $P/4j.cfg v28r-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28r-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28r-4jb/map.cfg
[ "$(diff $P/4j.cfg v28r-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28r v28r-intro-original v28r-prueba v28r-jugadores v28r-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
