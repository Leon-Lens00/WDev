#!/bin/bash
# v35r (09/12/2026), sobre v35q (y v35q-8, v35q-pistas, v35q-lan): Torre con 10 jefes de TD Dark Citadel en una wave
# de cada tramo (v35r.py; objetos e iconos en objetos_v35r.py). Con armar, también v35r-lan/map.cfg para ydhost.
# Uso: hacer-v35r.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/s/070402625144/scratchpad/v35r-hacer
case $P in /tmp/claude-1000/s/070402625144/scratchpad/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
for par in v35q:v35r:9bbe92d6aefbe4d870b4a19b00059e3a592b31af976180a7227be487e8e1e560 v35q-8:v35r-8:860a863e765acceb7516dd5aad5f28781caeca8a87eb1e150db9a87a302cb3ca v35q-pistas:v35r-pistas:727db6b41adc885b1ed73134756c8bfbabf56850dece7e799ceca778e54a8053 v35q-lan:v35r-lan:cb6bd57a6bb4c02dd49f020dbbf32565d31f63d005387c8738f7416be29abab4; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v35r.py $A/war3map.j $P/a.j | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v35r.py $A/war3map.j $P/b.j > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  $W extract $B war3map.w3u -o $P/in.w3u > /dev/null || exit 1
  $W extract $B "UI\\HealthBarsHorizontal\\JefeIconoRazaD0.mdx" -o $P/ico.mdx > /dev/null || exit 1
  rm -rf -- $P/mdx $P/mdxb
  python3 -I scripts/objetos_v35r.py $P/in.w3u $P/$V.w3u $P/ico.mdx $P/mdx | sed "s/^/$V: /" || exit 1
  python3 -I scripts/objetos_v35r.py $P/in.w3u $P/b.w3u $P/ico.mdx $P/mdxb > /dev/null && cmp -s $P/$V.w3u $P/b.w3u && diff -rq $P/mdx $P/mdxb > /dev/null || { echo "$V: objetos distintos en dos pasadas"; exit 1; }
  { printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3u\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3u"
    for k in 0 1 2 3 4 5 6 7 8 9; do printf "UI\\HealthBarsHorizontal\\JefeIconoRazaT%s.mdx\t%s\n" $k "$P/mdx/JefeIconoRazaT$k.mdx"; done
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
esp={'war3map.j','war3map.wts','war3map.w3u'}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==10 and all('jefeiconorazat' in x for x in nuevos),(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
if [ "$1" = armar ]; then
  Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
  rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v35r-lan.w3x -o $P/lanx > /dev/null || exit 1
  python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v35r-lan.w3x $P/lanx \
    $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v35r-lan/map.cfg || exit 1
  echo "v35r-lan: map.cfg $(wc -c < v35r-lan/map.cfg) bytes"
fi
rm -rf -- $P
echo salida 0
