#!/bin/bash
# v30c (03/12/2026): sobre v30b-motor, 3 waves por mapa, 4 mejoras por wave, pantalla de listos y entrada con
# teletransporte (v30c.py). Cambian j y wts.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v30c-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30b-motor.w3x
echo "45573334b7d5dde037268d89b374e0e65723cbfa064f36da4ccd9056b424fc12  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j v30b-motor/war3map.j || { echo "la base no coincide con v30b-motor/war3map.j"; exit 1; }
$W extract $B war3map.wts -o $P/base.wts > /dev/null || exit 1
for N in v30c; do
  O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  python3 -I scripts/v30c.py v30b-motor/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v30c.py v30b-motor/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  python3 -I scripts/nombre_version.py $P/base.wts $P/$N.wts $N || exit 1
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  $W mpq add $P/c0.w3x war3map.wts --file $P/$N.wts -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W extract $O war3map.wts -o $P/re > /dev/null && cmp -s $P/re $P/$N.wts || { echo "$N: reextracción del wts distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j y wts')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
