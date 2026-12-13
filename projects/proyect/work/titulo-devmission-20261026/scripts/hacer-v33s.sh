#!/bin/bash
# v33s (07/12/2026), sobre v33r: la selección se ve (fuera el filtro negro del arranque, hora 12 y visión).
# j: scripts/v33s.py. Cambian j y wts. Sólo la variante normal (Leon). Uso: hacer-v33s.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33s-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
echo "6997d0c2743c6583b26f492695a34f054ad5b7560f17852c3ba17f17ce4fda46  TerrainDev-Titulo-v33r.w3x" | sha256sum -c --quiet || exit 1
$W extract TerrainDev-Titulo-v33r.w3x war3map.j -o $P/v33r.j > /dev/null && cmp -s $P/v33r.j v33r/war3map.j || { echo "v33r: j distinto"; exit 1; }
python3 -I scripts/v33s.py v33r/war3map.j $P/a.j || exit 1
python3 -I scripts/v33s.py v33r/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p v33s; cp $P/a.j v33s/war3map.j
bash -c "$PJ v33s/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "v33s: pJASS correcto" || { echo "v33s: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
B=TerrainDev-Titulo-v33r.w3x; O=TerrainDev-Titulo-v33s.w3x; V=v33s
$W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
$W mpq add $B war3map.j --file $V/war3map.j -o $P/c1.w3x > /dev/null || exit 1
$W mpq add $P/c1.w3x war3map.wts --file $P/$V.wts -o $P/c2.w3x > /dev/null || exit 1
{ head -c 512 $B; tail -c +513 $P/c2.w3x; } > $O
for par in "war3map.j $V/war3map.j" "war3map.wts $P/$V.wts"; do
  set -- $par; $W extract $O "$1" -o $P/re > /dev/null && cmp -s $P/re $2 || { echo "reextracción de $1 distinta"; exit 1; }
done
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if (n if isinstance(n,str) else n.get('Name','')).lower()!='(attributes)'],(d['OnlyInA'],d['OnlyInB'])
print('v33s: cambian j y wts')" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
