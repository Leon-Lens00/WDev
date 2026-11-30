#!/bin/bash
# v24c (25/11/2026), sobre v24b: mutaciones rebajadas (comunes ×0,5, élites y jefe ×0,25, curación a un cuarto) y
# selección de escenario (Swamped Temple, la ciudad, Gold Port) en lugar de la de jefe (v24c.py, objetos_v24c.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24c-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
14d6a6e2f93bcd385e060f2be120b0a680a4e759ff08219b0f4d0b037ec46215  TerrainDev-Titulo-v24b.w3x
a6bf82c3e8eb5480fb721dcf3f4e0febaa45c7e29b88f81bac386fb33ebb4dc7  TerrainDev-Titulo-v24b-intro-original.w3x
SUMS
$W extract TerrainDev-Titulo-v24b.w3x war3map.w3b -o $P/war3map.w3b > /dev/null || exit 1
$W extract TerrainDev-Titulo-v24b-intro-original.w3x war3map.w3b -o $P/w3b-io > /dev/null && cmp -s $P/war3map.w3b $P/w3b-io || { echo "w3b distinto entre las bases"; exit 1; }
python3 -I scripts/objetos_v24c.py $P/war3map.w3b $P/w3b-nuevo || exit 1
python3 -I scripts/objetos_v24c.py $P/war3map.w3b $P/w3b-dos > /dev/null && cmp -s $P/w3b-nuevo $P/w3b-dos || { echo "w3b distinto en dos pasadas"; exit 1; }
for par in "v24c v24b" "v24c-intro-original v24b-intro-original"; do
  set -- $par; N=$1; Bv=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v24c.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v24c.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  $W mpq add $P/c0.w3x war3map.w3b --file $P/w3b-nuevo -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W extract $O war3map.w3b -o $P/re > /dev/null && cmp -s $P/re $P/w3b-nuevo || { echo "$N: reextracción del w3b distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3b'}, difieren
assert d['OnlyInB'] == [] and d['OnlyInA'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren)
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v24c v24c-intro-original; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
