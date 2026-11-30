#!/bin/bash
# v24g (25/11/2026), sobre v24f: niveles y tiers en Mutación Evo y cartas del jugador, iconos de mutaciones y
# desventajas que no bloquean la suerte (v24g.py, objetos_v24g.py, iconos_mut_v24g.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PYP=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24g-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/in
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
8a1619d63abc2db4d925073d83570518afb5d8c1d1a2274f762d9578d420487a  TerrainDev-Titulo-v24f.w3x
14e9ad31099e13dafe2daa56f5ebda4f431bc8bf85b4648a0a788fb8955cd564  TerrainDev-Titulo-v24f-intro-original.w3x
SUMS
for f in war3map.w3b; do
  $W extract TerrainDev-Titulo-v24f.w3x $f -o $P/in/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v24f-intro-original.w3x $f -o $P/io > /dev/null && cmp -s $P/in/$f $P/io || { echo "$f distinto entre las bases"; exit 1; }
done
python3 -I scripts/objetos_v24g.py $P/in $P/obj || exit 1
python3 -I scripts/objetos_v24g.py $P/in $P/obj2 > /dev/null && cmp -s $P/obj/war3map.w3b $P/obj2/war3map.w3b || { echo "objetos distintos en dos pasadas"; exit 1; }
# Cada BTN de los iconos tiene que estar en los MPQ del juego (1.27b).
G=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII
python3 -I -c "import sys; sys.path.insert(0, 'scripts'); from iconos_mut_v24g import ICONOS; print('\n'.join(n for _, n in ICONOS))" | while read n; do
  ok=0; for m in War3Patch.mpq War3x.mpq war3.mpq; do $W extract $G/$m "ReplaceableTextures\\CommandButtons\\BTN$n.blp" -o $P/btn > /dev/null 2>&1 && { ok=1; break; }; done
  [ $ok = 1 ] || { echo "falta BTN$n en el juego"; exit 1; }
done || exit 1
for par in "v24g v24f" "v24g-intro-original v24f-intro-original"; do
  set -- $par; N=$1; Bv=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v24g.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v24g.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  for par2 in "war3map.j:$N/war3map.j" "war3map.w3b:$P/obj/war3map.w3b"; do
    n=${par2%%:*}; f=${par2#*:}
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  for par2 in "war3map.j:$N/war3map.j" "war3map.w3b:$P/obj/war3map.w3b"; do
    n=${par2%%:*}; f=${par2#*:}
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción de $n distinta"; exit 1; }
  done
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3b'}, difieren
assert d['OnlyInA'] == [] and d['OnlyInB'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren)
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v24g v24g-intro-original; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
