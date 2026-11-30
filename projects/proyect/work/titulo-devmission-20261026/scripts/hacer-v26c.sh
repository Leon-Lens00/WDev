#!/bin/bash
# v26c (27/11/2026), sobre v26b: cliffs deformes en la zona militar de Toys (toys_cliffs_v26c.py, sólo war3map.w3e).
# El j es el de v26b; en la -prueba sólo cambia el nombre del registro (prueba_v26c.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26c-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
1c086332e075ecb9ed85ff5064cc5caeba669236f4b229d2b8da7a15c97789bf  TerrainDev-Titulo-v26b.w3x
8205a93d06d4db8b90f44983cddb01c1d67f9295ae23a2bd0764bfd2094fb524  TerrainDev-Titulo-v26b-intro-original.w3x
ff43d507ca03f66d47fb596253feec4873ada54211ded5f25b924a1bfbbb6056  TerrainDev-Titulo-v26b-prueba.w3x
SUMS
# --- terreno: el mismo w3e en las tres bases; dos pasadas iguales ---
$W extract TerrainDev-Titulo-v26b.w3x war3map.w3e -o $P/base.w3e > /dev/null || exit 1
for Bv in v26b-intro-original v26b-prueba; do
  $W extract TerrainDev-Titulo-$Bv.w3x war3map.w3e -o $P/otro.w3e > /dev/null && cmp -s $P/base.w3e $P/otro.w3e || { echo "w3e distinto en $Bv"; exit 1; }
done
python3 -I scripts/toys_cliffs_v26c.py $P/base.w3e $P/war3map.w3e || exit 1
python3 -I scripts/toys_cliffs_v26c.py $P/base.w3e $P/dos.w3e > /dev/null && cmp -s $P/war3map.w3e $P/dos.w3e || { echo "w3e distinto en dos pasadas"; exit 1; }
mkdir -p v26c; cp $P/war3map.w3e v26c/war3map.w3e
for par in "v26b v26c" "v26b-intro-original v26c-intro-original" "v26b-prueba v26c-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  case $N in
    *-prueba) python3 -I scripts/prueba_v26c.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
              python3 -I scripts/prueba_v26c.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
              ESP="war3map.j war3map.w3e" ;;
    *) cp $Bv/war3map.j $N/war3map.j; ESP="war3map.w3e" ;;
  esac
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  for m in $ESP; do
    case $m in war3map.j) f=$N/war3map.j;; *) f=$P/war3map.w3e;; esac
    $W mpq add $P/c0.w3x $m --file $f -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  done
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W extract $O war3map.w3e -o $P/re > /dev/null && cmp -s $P/re $P/war3map.w3e || { echo "$N: reextracción del w3e distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json $ESP <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == set(sys.argv[2:]), difieren
assert d['OnlyInB'] == [] and d['OnlyInA'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren)
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26c v26c-intro-original v26c-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
