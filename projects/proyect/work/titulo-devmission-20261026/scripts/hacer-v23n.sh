#!/bin/bash
# v23n (25/11/2026), sobre v23m: voces de los peruchos al azar (20 %), siempre en la última muerte de la oleada, y su
# texto subiendo sobre quien murió (v23n.py, textos en fuentes/peruchos/textos-v23n.txt). Sólo cambia el j.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v23n-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
echo "06bee0a36c6332c9d359aee2ee49c1a766b628b36df7fa783c9939eddc042b5f  TerrainDev-Titulo-v23m.w3x" | sha256sum -c --quiet || exit 1
echo "08c82ce0f72a6490c2ecfc1569b7fd9d95c74384a65eba4b87db3897cb185871  TerrainDev-Titulo-v23m-prueba.w3x" | sha256sum -c --quiet || exit 1
for par in "v23m v23n normal" "v23m-prueba v23n-prueba prueba"; do
  set -- $par; v=$1; N=$2; m=$3
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23n.py $v/war3map.j $N/war3map.j $a || exit 1
  python3 -I scripts/v23n.py $v/war3map.j $P/dos.j $a > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = set(x['Name'] for x in d['Differences'])
assert difieren - {'(attributes)', '(listfile)'} == {'war3map.j'}, difieren
assert d['OnlyInA'] == [] and d['OnlyInB'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', sorted(difieren))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23n v23n-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
