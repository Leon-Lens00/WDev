#!/bin/bash
# v29j (01/12/2026), sobre v29i: Q con el doble de área de golpe, W lenta y larga con abanico de 15°, pingüino
# final de la R a 4000, voces -20 %, música +15 % (v29j.py); descripciones (objetos_v29j.py).
#
# Sólo 2 mapas (normal y -prueba) desde v29h; cómo rehacer las demás variantes: cabecera de hacer-v29g.sh (partir de
# las de v29f y aplicar en orden v29g.py, v29h.py, v29i.py y v29j.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29j-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
PARES=${PARES:-"v29i v29j|v29i-prueba v29j-prueba"}
sha256sum -c --quiet <<SUMS || exit 1
5091d1a18fb318a15774d80f65ba5794e166e772eb7ac62256db04b9291126e7  TerrainDev-Titulo-v29i.w3x
285df88975d3e05afce5e43906dccf673725364dddc0f1279bade66c8dedc6bc  TerrainDev-Titulo-v29i-prueba.w3x
SUMS
$W extract TerrainDev-Titulo-v29i.w3x war3map.w3a -o $P/base/w3a > /dev/null || exit 1
$W extract TerrainDev-Titulo-v29i-prueba.w3x war3map.w3a -o $P/otro > /dev/null && cmp -s $P/otro $P/base/w3a || { echo "prueba: w3a distinto"; exit 1; }
python3 -I scripts/objetos_v29j.py $P/base/w3a $P/w3a || exit 1
python3 -I scripts/objetos_v29j.py $P/base/w3a $P/w3a2 > /dev/null && cmp -s $P/w3a $P/w3a2 || { echo "w3a distinto en dos pasadas"; exit 1; }
printf '%s\t%s\n' war3map.w3a $P/w3a > $P/lista.tsv
IFS='|' read -ra LISTA <<< "$PARES"
for par in "${LISTA[@]}"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29j.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29j.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
print('difieren j y w3a')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
