#!/bin/bash
# v30e (03/12/2026): sobre v30d, ajustes visuales (v30e.py) y cuadro de charla con el diseño del diálogo de llegada
# (charla_v30e.py desde UI\Dialogue\FrameOpenBlue.blp del propio mapa). Cambian j, wts y war3mapImported\CharlaCaja.blp.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PYP=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
P=/tmp/claude-1000/v30e-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30d.w3x; N=v30e; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
echo "f2de283ffda506ecad47a15e4fabdfed67fc2a4c40308ed3d4746b64f2684dc0  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j v30d/war3map.j || { echo "la base no coincide con v30d/war3map.j"; exit 1; }
$W extract $B war3map.wts -o $P/war3map.wts > /dev/null || exit 1
$W extract $B "UI\\Dialogue\\FrameOpenBlue.blp" -o $P/FrameOpenBlue.blp > /dev/null || exit 1
$PYP -I scripts/charla_v30e.py $P/FrameOpenBlue.blp charla-v30e > /dev/null || exit 1
python3 -I scripts/v30e.py v30d/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v30e.py v30d/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
python3 -I scripts/nombre_version.py $P/war3map.wts $P/$N.wts $N || exit 1
cur=$B; k=0
add() { k=$((k+1)); $W mpq add $cur "$1" --file "$2" -o $P/c$k.w3x > /dev/null || exit 1; cur=$P/c$k.w3x; }
add war3map.j $N/war3map.j; add war3map.wts $P/$N.wts; add "war3mapImported\\CharlaCaja.blp" charla-v30e/CharlaCaja.blp
{ head -c 512 $B; tail -c +513 $cur; } > $O
for par in "war3map.j $N/war3map.j" "war3map.wts $P/$N.wts" "war3mapImported\\CharlaCaja.blp charla-v30e/CharlaCaja.blp"; do
  set -- $par; $W extract $O "$1" -o $P/re > /dev/null && cmp -s $P/re $2 || { echo "$N: reextracción de $1 distinta"; exit 1; }
done
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3mapImported\\\\CharlaCaja.blp'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, wts y CharlaCaja.blp')" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
