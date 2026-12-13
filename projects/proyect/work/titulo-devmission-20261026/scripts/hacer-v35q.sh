#!/bin/bash
# v35q (09/12/2026), sobre v35p (y v35p-8, v35p-pistas; v35q-lan sale de v35p): música 105, supervivientes por
# tramo, menú 120 s, LISTO 3 veces, barras ocultas en el menú, jefes inmunes, portales en la Torre, jefes a la mitad
# (v35q.py). Sin cambios de objetos. Con armar, también v35q-lan/map.cfg para ydhost.
# Uso: hacer-v35q.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/s/070402625144/scratchpad/v35q-hacer
case $P in /tmp/claude-1000/s/070402625144/scratchpad/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
for par in v35p:v35q:8cfddd5cde88c1a80036a4a7b905fb863e1ce006db21d2b498c3b27249b15674 v35p-8:v35q-8:3608cb999ed5f0d4f088c646b7d37bc0b70d142915a0da7cd25eb8bf13f8a10d v35p-pistas:v35q-pistas:6ad9d68f05661a6e183d75f1eaece7f3b5c7324085e5a3d8984c371340deac6e v35p:v35q-lan:8cfddd5cde88c1a80036a4a7b905fb863e1ce006db21d2b498c3b27249b15674; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v35q.py $A/war3map.j $P/a.j | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v35q.py $A/war3map.j $P/b.j > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  { printf "war3map.j\t%s\nwar3map.wts\t%s\n" "$V/war3map.j" "$P/$V.wts"
  } > $P/lista.tsv
  cur=$B; k=0
  while IFS=$'\t' read -r r f; do
    k=$((k+1)); $W mpq add $cur "$r" --file "$f" -o $P/c$k.w3x > /dev/null || exit 1
    case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/c$k.w3x
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $cur; } > $O; rm -f -- $cur
  while IFS=$'\t' read -r r f; do
    $W extract $O "$r" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "reextracción de $r distinta"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
esp={'war3map.j','war3map.wts'}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==0,(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
if [ "$1" = armar ]; then
  Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
  rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v35q-lan.w3x -o $P/lanx > /dev/null || exit 1
  python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v35q-lan.w3x $P/lanx \
    $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v35q-lan/map.cfg || exit 1
  echo "v35q-lan: map.cfg $(wc -c < v35q-lan/map.cfg) bytes"
fi
rm -rf -- $P
echo salida 0
