#!/bin/bash
# v34d (07/12/2026), sobre v34c: hora 12 en la selección y el menú; portal sin rastro al subir. j: scripts/v34d.py;
# portal: scripts/portal_v34d.py desde BlueShimmeringPortal.mdx de ~/Documentos/Shimmering Portals.zip (sólo lectura):
# cambia SelPortal.mdx, entra SelPortalQ.mdx; objetos: scripts/objetos_v34d.py ('usG1'). Sólo la variante normal.
# Uso: hacer-v34d.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v34d-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v34c.w3x; O=TerrainDev-Titulo-v34d.w3x; V=v34d
echo "9583e193ece3074ecd67abb0929dec0e9ae57bd9c7c24ca96c32e55c0481a002  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/v34c.j > /dev/null && cmp -s $P/v34c.j v34c/war3map.j || { echo "v34c: j distinto"; exit 1; }
Z="/home/snz/Documentos/Shimmering Portals.zip"
echo "$(sha256sum "$Z" | cut -c1-64)" > $P/zip.sha
mkdir -p $P/zip && unzip -q -o "$Z" -d $P/zip || exit 1
[ "$(sha256sum "$Z" | cut -c1-64)" = "$(cat $P/zip.sha)" ] || { echo "el zip cambió"; exit 1; }
OR="$P/zip/Shimmering Portals/BlueShimmeringPortal.mdx"
$W extract $B 'war3mapImported\SelPortal.mdx' -o $P/antes.mdx > /dev/null && cmp -s $P/antes.mdx "$OR" || { echo "SelPortal del mapa no es el original"; exit 1; }
N=v34d-modelos; mkdir -p $N
python3 -I scripts/portal_v34d.py "$OR" $N > /dev/null || exit 1
python3 -I scripts/portal_v34d.py "$OR" $P/m > /dev/null || exit 1
for f in SelPortal.mdx SelPortalQ.mdx; do cmp -s $N/$f $P/m/$f || { echo "$f: dos pasadas distintas"; exit 1; }; done
[ "$(cmp -l "$OR" $N/SelPortal.mdx | wc -l)" = 10 ] && [ "$(cmp -l "$OR" $N/SelPortalQ.mdx | wc -l)" = 16 ] || { echo "bytes cambiados inesperados"; exit 1; }
python3 -I scripts/v34d.py v34c/war3map.j $P/a.j || exit 1
python3 -I scripts/v34d.py v34c/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a.j $V/war3map.j
bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
for x in wts w3u imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
python3 -I scripts/objetos_v34d.py $P/in.w3u $P/$V.w3u $P/in.imp $P/$V.imp > /dev/null || exit 1
python3 -I scripts/objetos_v34d.py $P/in.w3u $P/$V-2.w3u $P/in.imp $P/$V-2.imp > /dev/null || exit 1
cmp -s $P/$V.w3u $P/$V-2.w3u && cmp -s $P/$V.imp $P/$V-2.imp || { echo "objetos distintos en dos pasadas"; exit 1; }
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
{ printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3u\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3u" "$P/$V.imp"
  for f in SelPortal.mdx SelPortalQ.mdx; do printf "war3mapImported\\\\%s\t%s\n" $f "$N/$f"; done; } > $P/lista.tsv
cur=$B; k=0
while IFS=$'\t' read -r r f; do
  k=$((k+1)); $W mpq add $cur "$r" --file "$f" -o $P/c$k.w3x > /dev/null || exit 1
  case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/c$k.w3x
done < $P/lista.tsv
{ head -c 512 $B; tail -c +513 $cur; } > $O
while IFS=$'\t' read -r r f; do
  $W extract $O "$r" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "reextracción de $r distinta"; exit 1; }
done < $P/lista.tsv
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3map.w3u','war3map.imp','war3mapimported\\\\selportal.mdx'},sorted(dif)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and nuevos==['war3mapimported\\\\selportalq.mdx'],(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entra', nuevos)" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
