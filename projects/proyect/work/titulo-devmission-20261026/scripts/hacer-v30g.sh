#!/bin/bash
# v30g (03/12/2026): sobre v30f, diálogos de llegada con todos los personajes (v30g.py; guiones en dialogo_v30g,
# regenerados aquí con story.mjs del dialogue-system y comparados con los guardados). Cambian j y wts.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PYP=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
P=/tmp/claude-1000/v30g-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30f.w3x; N=v30g; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
echo "90338ed488daeac2628b5b20ff520a63550df7d87af19a2206b72565921b8365  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j v30f/war3map.j || { echo "la base no coincide con v30f/war3map.j"; exit 1; }
$W extract $B war3map.wts -o $P/war3map.wts > /dev/null || exit 1
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v30g
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v30g.py $DR > /dev/null || exit 1
cmp -s $DR/v30g-paginas.json $DLG/v30g-paginas.json || { echo "páginas distintas de las guardadas"; exit 1; }
for k in 1 2 3; do
  cmp -s $DR/v30g-$k.json $DLG/v30g-$k.json || { echo "guion $k distinto del guardado"; exit 1; }
  (cd $DR && node tools/story.mjs --input $DR/v30g-$k.json) | tail -1
  cmp -s $DR/src/DialogueData.j $DLG/DialogueData-$k.j || { echo "DialogueData $k distinto del guardado"; exit 1; }
  cmp -s $DR/src/DialogueProjection.j scripts/dialogo_v25x/DialogueProjection.j || { echo "proyección $k distinta de v25x"; exit 1; }
done
DJ="$DLG scripts/dialogo_v25x/DialogueData.j scripts/v26m.py"
python3 -I scripts/v30g.py v30f/war3map.j $N/war3map.j $DJ || exit 1
python3 -I scripts/v30g.py v30f/war3map.j $P/dos.j $DJ > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
python3 -I scripts/nombre_version.py $P/war3map.wts $P/$N.wts $N || exit 1
cur=$B; k=0
add() { k=$((k+1)); $W mpq add $cur "$1" --file "$2" -o $P/c$k.w3x > /dev/null || exit 1; cur=$P/c$k.w3x; }
add war3map.j $N/war3map.j; add war3map.wts $P/$N.wts
{ head -c 512 $B; tail -c +513 $cur; } > $O
for par in "war3map.j $N/war3map.j" "war3map.wts $P/$N.wts"; do
  set -- $par; $W extract $O "$1" -o $P/re > /dev/null && cmp -s $P/re $2 || { echo "$N: reextracción de $1 distinta"; exit 1; }
done
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j y wts')" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
