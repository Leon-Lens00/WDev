#!/bin/bash
# v34f (07/12/2026), sobre v34e: la cámara sube centrada en el portal. j: scripts/v34f.py. Sólo la variante normal.
# Uso: hacer-v34f.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v34f-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v34e.w3x; O=TerrainDev-Titulo-v34f.w3x; V=v34f
echo "62011e650d9f3633ae3e1e948cc5f1d44a65bfc8e38a324514d7da32720863a3  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j v34e/war3map.j || { echo "v34e: j distinto"; exit 1; }
python3 -I scripts/v34f.py v34e/war3map.j $P/a.j || exit 1
python3 -I scripts/v34f.py v34e/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a.j $V/war3map.j
bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
$W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
$W mpq add $B war3map.j --file $V/war3map.j -o $P/c1.w3x > /dev/null || exit 1
$W mpq add $P/c1.w3x war3map.wts --file $P/$V.wts -o $P/c2.w3x > /dev/null || exit 1
{ head -c 512 $B; tail -c +513 $P/c2.w3x; } > $O
$W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "reextracción del j distinta"; exit 1; }
$W extract $O war3map.wts -o $P/re > /dev/null && cmp -s $P/re $P/$V.wts || { echo "reextracción del wts distinta"; exit 1; }
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'},sorted(dif)
assert d['OnlyInA']==[] and d['OnlyInB']==[]
print('$V: cambian', sorted(dif))" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
