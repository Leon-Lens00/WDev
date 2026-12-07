#!/bin/bash
# v29u (01/12/2026), sobre v29t: nubes de sangre que se reparten, más rápidas, ×2 y con el rayo saliendo de la nube.
# Cambian j (v29u.py) y wts.
#
# Sólo 2 mapas (normal y -prueba); cómo rehacer las demás variantes: cabecera de hacer-v29g.sh.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29u-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
PARES=${PARES:-"v29t v29u|v29t-prueba v29u-prueba"}
sha256sum -c --quiet <<SUMS || exit 1
471cb3f49f9adf847f35c20bbde3eba8d1c2288ef93ba91770f2798c5feed943  TerrainDev-Titulo-v29t.w3x
02e2bc1462bd3f0f490dfded077c4bae6cc439fa1b9eb2ab50e7f2310cfc7360  TerrainDev-Titulo-v29t-prueba.w3x
SUMS
for f in war3map.w3a; do
  $W extract TerrainDev-Titulo-v29t.w3x "$f" -o $P/base/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v29t-prueba.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$f || { echo "prueba: $f distinto"; exit 1; }
done
B0=$P/base
: > $P/lista.tsv
IFS='|' read -ra LISTA <<< "$PARES"
for par in "${LISTA[@]}"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29u.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29u.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W extract $B war3map.wts -o $P/$Bv.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/$Bv.wts $P/$N.wts $N || exit 1
  cp $P/lista.tsv $P/lista-$N.tsv; printf '%s\t%s\n' war3map.wts $P/$N.wts >> $P/lista-$N.tsv
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista-$N.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < $P/lista-$N.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j y wts')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
