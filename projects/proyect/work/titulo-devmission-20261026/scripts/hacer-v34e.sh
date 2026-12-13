#!/bin/bash
# v34e (07/12/2026), sobre v34d: efectos y sonido de la antigua selección de jefes al elegir mundo. j: scripts/v34e.py;
# vuelven del v32m (sólo lectura; BossSoulBeam.mdx sigue en el mapa): BossSpark.mdx, 5 texturas de las chispas y SecodIntoEfect.mp3
# (scripts/imports_v34e.py los anota en war3map.imp). Sólo la variante normal. Uso: hacer-v34e.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v34e-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/f
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v34d.w3x; O=TerrainDev-Titulo-v34e.w3x; V=v34e; S=TerrainDev-Titulo-v32m.w3x
echo "2f50fdfeb65760be5a6df63caf0226332dfea360718e0ddbac993420f610d76f  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/v34d.j > /dev/null && cmp -s $P/v34d.j v34d/war3map.j || { echo "v34d: j distinto"; exit 1; }
R="BossSpark.mdx flaresimple02_bw.blp elecsparks_bw_2x2.blp dust3.blp Zap2x4.blp shockwave_bw.blp SecodIntoEfect.mp3"
for f in $R; do
  $W extract $B "war3mapImported\\$f" -o $P/x > /dev/null 2>&1 && { echo "$f ya está en $B"; exit 1; }
  $W extract $S "war3mapImported\\$f" -o $P/f/$f > /dev/null || { echo "falta $f en $S"; exit 1; }
done
python3 -I scripts/v34e.py v34d/war3map.j $P/a.j || exit 1
python3 -I scripts/v34e.py v34d/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a.j $V/war3map.j
bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
for x in wts imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
RUTAS=$(for f in $R; do printf 'war3mapImported\\%s ' $f; done)
python3 -I scripts/imports_v34e.py $P/in.imp $P/$V.imp $RUTAS > /dev/null || exit 1
python3 -I scripts/imports_v34e.py $P/in.imp $P/$V-2.imp $RUTAS > /dev/null && cmp -s $P/$V.imp $P/$V-2.imp || { echo "imp distinto"; exit 1; }
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
{ printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.imp"
  for f in $R; do printf "war3mapImported\\\\%s\t%s\n" $f "$P/f/$f"; done; } > $P/lista.tsv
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
assert dif=={'war3map.j','war3map.wts','war3map.imp'},sorted(dif)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==7,(d['OnlyInA'],nuevos)
print('$V: cambian', sorted(dif), 'y entran', len(nuevos))" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
