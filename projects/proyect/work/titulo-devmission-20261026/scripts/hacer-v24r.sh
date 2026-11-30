#!/bin/bash
# v24r (26/11/2026), sobre v24q: 7 tiers en armas (índice c*7, 7 armas T7, T6 naranja y T7 rojo) y mutaciones a
# 7 niveles. j: v24r.py (+ prueba_v24r.py en la -prueba). Imports nuevos: 9 balas naranjas de efectos_v24r.cjs.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24r-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
795d3e452795a2cdad5736851b633f4d6c5fc6357a2e3a7665e00c3297e980d0  TerrainDev-Titulo-v24q.w3x
8bebff5882f62122bfaa7ebebfa2e05a082a054f862476f08678796457ee463d  TerrainDev-Titulo-v24q-intro-original.w3x
bf86cfe4a2d007f07a3489f944c8b1d8f850f0908978445a7e1eb60114537226  TerrainDev-Titulo-v24q-prueba.w3x
SUMS
# Balas naranjas a partir de los miembros del mapa v24q (las tres variantes llevan los mismos modelos).
$W mpq extract-all TerrainDev-Titulo-v24q.w3x -o $P/x > /dev/null || exit 1
D=modelos-v24r
case $D in modelos-v24r) [ -d $D ] && rm -rf -- $D;; esac
node scripts/efectos_v24r.cjs $P/x $D > /dev/null || exit 1
: > $P/lista.tsv
for f in "DaemonicArrow/Daemonic Arrow Orange.mdx" "DaemonicArrow/RoyalGlow Orange.blp" "DaemonicArrow/Purple_Star Orange.blp" \
         "ChainGrenade/Chain Grenade Orange.mdx" "war3mapImported/InterceptorShellNaranja.mdx" \
         BalaLigera/Sub_Orange.mdx BalaLigera/Fus_Orange.mdx BalaLigera/Fra_Orange.mdx BalaLigera/Esc_Orange.mdx; do
  [ -f "$D/$f" ] || { echo "falta $D/$f"; exit 1; }
  printf '%s\t%s\n' "${f//\//\\}" "$D/$f" >> $P/lista.tsv
done
hacer_j() { python3 -I scripts/v24r.py $1 $P/r.j > /dev/null || return 1
  case $3 in *-prueba) python3 -I scripts/prueba_v24r.py $P/r.j $2 ;; *) cp $P/r.j $2 ;; esac; }
for par in "v24q v24r" "v24q-intro-original v24r-intro-original" "v24q-prueba v24r-prueba"; do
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
  python3 -I - $P/$N-diff.json $P/lista.tsv <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
nuevos = {l.split('\t')[0] for l in open(sys.argv[2], encoding='utf-8').read().splitlines()}
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j'}, difieren
assert d['OnlyInA'] == [] and set(d['OnlyInB']) == nuevos, (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren, '| nuevos', len(nuevos))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v24r v24r-intro-original v24r-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
