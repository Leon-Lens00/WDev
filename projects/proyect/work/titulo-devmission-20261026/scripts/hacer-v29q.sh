#!/bin/bash
# v29q (01/12/2026), sobre v29p: Lob rehecho (sangrado, frenesí, técnicas desatadas). Cambian el j (v29q.py),
# w3a y w3b (objetos_v29q.py: puentes y cartas de Lob) y el nombre con la versión.
#
# Sólo 2 mapas (normal y -prueba); cómo rehacer las demás variantes: cabecera de hacer-v29g.sh.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29q-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
PARES=${PARES:-"v29p v29q|v29p-prueba v29q-prueba"}
sha256sum -c --quiet <<SUMS || exit 1
5f1d87031b412194a33923991939eecebf28182586b86dd09f38d219fa5f19ba  TerrainDev-Titulo-v29p.w3x
1eceb18f7791143dbd13fdcc86c5e103fd348bf87c892572ff8d3f1f6ee6452f  TerrainDev-Titulo-v29p-prueba.w3x
SUMS
# Objetos (iguales en las dos): puentes y cartas de Lob.
for f in w3a w3b; do $W extract TerrainDev-Titulo-v29p.w3x war3map.$f -o $P/base/war3map.$f > /dev/null || exit 1; done
python3 -I scripts/objetos_v29q.py $P/base/war3map.w3a $P/base/war3map.w3b $P/war3map.w3a $P/war3map.w3b || exit 1
python3 -I scripts/objetos_v29q.py $P/base/war3map.w3a $P/base/war3map.w3b $P/dos.w3a $P/dos.w3b > /dev/null && cmp -s $P/dos.w3a $P/war3map.w3a && cmp -s $P/dos.w3b $P/war3map.w3b || { echo "objetos distintos en dos pasadas"; exit 1; }
printf '%s\t%s\n' war3map.w3a $P/war3map.w3a war3map.w3b $P/war3map.w3b > $P/lista.tsv
IFS='|' read -ra LISTA <<< "$PARES"
for par in "${LISTA[@]}"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29q.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29q.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.wts','war3map.w3a','war3map.w3b'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, wts, w3a y w3b')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
