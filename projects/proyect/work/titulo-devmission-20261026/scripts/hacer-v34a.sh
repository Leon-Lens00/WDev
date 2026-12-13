#!/bin/bash
# v34a (07/12/2026), sobre v33z: nebulosa creada mirando a 0 (estaba de canto), portal 1,45 en la selección y 1,70
# centrado en el menú, esfera 300 px. Sólo cambia el j (scripts/v34a.py) y el nombre. Sólo la variante normal.
# Uso: hacer-v34a.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v34a-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v33z.w3x; O=TerrainDev-Titulo-v34a.w3x; V=v34a
echo "2dfc7326144c2e815bbe8a050b87c6fa9e91fe1d214460bd77371909c0a0b895  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/v33z.j > /dev/null && cmp -s $P/v33z.j v33z/war3map.j || { echo "v33z: j distinto"; exit 1; }
python3 -I scripts/v34a.py v33z/war3map.j $P/a.j || exit 1
python3 -I scripts/v34a.py v33z/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a.j $V/war3map.j
bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
$W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
$W mpq add $B war3map.j --file $V/war3map.j -o $P/c1.w3x > /dev/null || exit 1
$W mpq add $P/c1.w3x war3map.wts --file $P/$V.wts -o $P/c2.w3x > /dev/null || exit 1
{ head -c 512 $B; tail -c +513 $P/c2.w3x; } > $O
$W extract $O war3map.j -o $P/re.j > /dev/null && cmp -s $P/re.j $V/war3map.j || { echo "reextracción del j distinta"; exit 1; }
$W extract $O war3map.wts -o $P/re.wts > /dev/null && cmp -s $P/re.wts $P/$V.wts || { echo "reextracción del wts distinta"; exit 1; }
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'},sorted(dif)
assert d['OnlyInA']==[] and d['OnlyInB']==[],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian', sorted(dif))" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
