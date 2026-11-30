#!/bin/bash
# v24k (25/11/2026), sobre v24j: auditoría de cartas, mutaciones y economía (docs/planes/devmission-mejoras-v24k.md)
# más los extras de Leon: alcance de armas en tiers bajos, rifle y escopeta un 50 % más rápidos, alcance de enemigos a
# distancia (sobre todo el jefe) y refuerzos del jefe 2, 3, 5, 6, 8... sin depender de los jugadores.
# j: v24k.py; w3u: objetos_v24k.py. Sólo cambian war3map.j y war3map.w3u.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24k-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1 $P/a $P/b
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
4f30b841ca0dffe7905e9b73a1695b6732ae5bd717e714972d7f8f66f4994c5d  TerrainDev-Titulo-v24j.w3x
864f2917cc43c82f56d76164655e7972fddb43518e4964895aabf4efa11a36f9  TerrainDev-Titulo-v24j-intro-original.w3x
SUMS
$W extract TerrainDev-Titulo-v24j.w3x war3map.w3u -o $P/b0/war3map.w3u > /dev/null || exit 1
$W extract TerrainDev-Titulo-v24j-intro-original.w3x war3map.w3u -o $P/b1/war3map.w3u > /dev/null || exit 1
cmp -s $P/b0/war3map.w3u $P/b1/war3map.w3u || { echo "w3u distinto entre bases"; exit 1; }
for d in a b; do
  python3 -I scripts/objetos_v24k.py $T/classic-assets/Units $P/b0/war3map.w3u $P/$d/war3map.w3u > $P/$d/objetos.txt || exit 1
done
cmp -s $P/a/war3map.w3u $P/b/war3map.w3u || { echo "w3u distinto en dos pasadas"; exit 1; }
head -1 $P/a/objetos.txt
for par in "v24j v24k" "v24j-intro-original v24k-intro-original"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v24k.py $Bv/war3map.j $N/war3map.j > $P/$N-armas.txt || exit 1
  python3 -I scripts/v24k.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  $W mpq add $P/c0.w3x war3map.w3u --file $P/a/war3map.w3u -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W extract $O war3map.w3u -o $P/re > /dev/null && cmp -s $P/re $P/a/war3map.w3u || { echo "$N: reextracción del w3u distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3u'}, difieren
assert d['OnlyInB'] == [] and d['OnlyInA'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren)
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
cp $P/a/objetos.txt v24k/alcance-enemigos-v24k.txt; cp $P/v24k-armas.txt v24k/armas-v24k.txt
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v24k v24k-intro-original; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
