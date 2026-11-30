#!/bin/bash
# v25g (26/11/2026), sobre v25f: Rush Mode, fases 2-4 (pantallas, tienda 3+3 con bonificaciones T1-T7, mejoras y técnicas a 7).
# j: v25g.py (+ prueba_v25g.py en la -prueba). Sólo cambia war3map.j.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v25g-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
05916a76111a0416e86c8ddd1902b5c67c03b8423ff3504f299361efbbb617d1  TerrainDev-Titulo-v25f.w3x
4c35d9561428bffb541caa954630c75cc18ff24bf94e142777bf9b0620e983a6  TerrainDev-Titulo-v25f-intro-original.w3x
db8f391f2fc1c8f87dfee5283f6c7a2bc267a2bef3adb094f81b2dc136c04dd9  TerrainDev-Titulo-v25f-prueba.w3x
SUMS
: > $P/lista.tsv
hacer_j() { python3 -I scripts/v25g.py $1 $P/s.j > /dev/null || return 1
  case $3 in *-prueba) python3 -I scripts/prueba_v25g.py $P/s.j $2 ;; *) cp $P/s.j $2 ;; esac; }
for par in "v25f v25g" "v25f-intro-original v25g-intro-original" "v25f-prueba v25g-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  E=$Bv/war3map.j
  hacer_j $E $N/war3map.j $N || exit 1
  hacer_j $E $P/dos.j $N > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j'}, difieren
assert d['OnlyInB'] == [] and d['OnlyInA'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren)
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v25g v25g-intro-original v25g-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
