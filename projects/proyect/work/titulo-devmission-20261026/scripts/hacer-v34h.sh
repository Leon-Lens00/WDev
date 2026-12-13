#!/bin/bash
# v34h (08/12/2026), sobre v34g: suelo negro abajo (vuelve SelSuelo.mdx de v34c-modelos), sin aro rosa, paso 1,8 veces
# más rápido. j: scripts/v34h.py. Además la prueba v34h-8 (los 8 huecos con personaje: v34h.py --prueba8).
# Uso: hacer-v34h.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v34h-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v34g.w3x
echo "1b354b3545ec2d927c9e1534ff69aa58e72f108cf08f95f3725d0180567555e9  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j v34g/war3map.j || { echo "v34g: j distinto"; exit 1; }
SU=v34c-modelos/SelSuelo.mdx
$W extract TerrainDev-Titulo-v34c.w3x 'war3mapImported\SelSuelo.mdx' -o $P/su > /dev/null && cmp -s $P/su $SU || { echo "SelSuelo de v34c distinto"; exit 1; }
$W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
for V in v34h v34h-8; do
  OP=; [ $V = v34h-8 ] && OP=--prueba8
  python3 -I scripts/v34h.py v34g/war3map.j $P/a.j $OP || exit 1
  python3 -I scripts/v34h.py v34g/war3map.j $P/b.j $OP > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
  [ "$1" = armar ] || continue
  O=TerrainDev-Titulo-$V.w3x
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3mapImported\\\\SelSuelo.mdx\t%s\n" "$V/war3map.j" "$P/$V.wts" "$SU" > $P/lista.tsv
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
assert dif=={'war3map.j','war3map.wts','war3mapimported\\\\selsuelo.mdx'},sorted(dif)
assert d['OnlyInA']==[] and d['OnlyInB']==[]
print('$V: cambian', sorted(dif))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
