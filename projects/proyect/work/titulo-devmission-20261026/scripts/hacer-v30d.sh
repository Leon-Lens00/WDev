#!/bin/bash
# v30d (03/12/2026): sobre v30c, charla tras cada pareja de jefes (v30d.py, textura charla_v30d.py 'DCH0') y voces del
# Capitán para el Soldado. Cambian j, wts, w3b e imp; se añade war3mapImported\CharlaCaja.blp.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PYP=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
P=/tmp/claude-1000/v30d-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30c.w3x; N=v30d; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
echo "1ba4de1f3ffd25d8ef5b6da786ae455afb3e02bc9d75ee88451e6fbba3873891  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j v30c/war3map.j || { echo "la base no coincide con v30c/war3map.j"; exit 1; }
for f in war3map.wts war3map.w3b war3map.imp; do $W extract $B $f -o $P/$f > /dev/null || exit 1; done
$PYP -I scripts/charla_v30d.py charla-v30d > /dev/null || exit 1
python3 -I scripts/v30d.py v30c/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v30d.py v30c/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
python3 -I scripts/nombre_version.py $P/war3map.wts $P/$N.wts $N || exit 1
mkdir -p $P/obj; python3 -I scripts/objetos_v18f.py $P $P/obj charla-v30d > /dev/null || exit 1
cp $P/obj/war3map.w3b $P/obj/war3map.imp $N/
cur=$B; k=0
add() { k=$((k+1)); $W mpq add $cur "$1" --file "$2" -o $P/c$k.w3x > /dev/null || exit 1; cur=$P/c$k.w3x; }
add war3map.j $N/war3map.j; add war3map.wts $P/$N.wts; add war3map.w3b $N/war3map.w3b; add war3map.imp $N/war3map.imp
add "war3mapImported\\CharlaCaja.blp" charla-v30d/CharlaCaja.blp
{ head -c 512 $B; tail -c +513 $cur; } > $O
for par in "war3map.j $N/war3map.j" "war3map.wts $P/$N.wts" "war3map.w3b $N/war3map.w3b" "war3map.imp $N/war3map.imp" "war3mapImported\\CharlaCaja.blp charla-v30d/CharlaCaja.blp"; do
  set -- $par; $W extract $O "$1" -o $P/re > /dev/null && cmp -s $P/re $2 || { echo "$N: reextracción de $1 distinta"; exit 1; }
done
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3map.w3b','war3map.imp'} and d['OnlyInA']==[] and d['OnlyInB']==['war3mapImported\\\\CharlaCaja.blp'],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, wts, w3b e imp; nuevo CharlaCaja.blp')" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
