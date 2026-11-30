#!/bin/bash
# v25z (27/11/2026), sobre v25y: doodads del juego con luz de la Ciudadela en adelante reemplazados por copias sin
# luz con su misma ruta (doodads_v25z.cjs): faro LanternPost de Cityscape, muro con farol, CrystalShield y Lightningbolt.
# El j sólo cambia la etiqueta del registro en -prueba (v25z.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v25z-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
93917cc38e679f68d3b428e68fe9b2a717d53fc1a53893650655c830b09da81e  TerrainDev-Titulo-v25y.w3x
dd85f6764a19613e05fbb20a344ec5483583c01f310d528e27d52e3c65c19b4a  TerrainDev-Titulo-v25y-intro-original.w3x
de9fb40ceb490554d26221062e85b42f718b43e22fbff002c335855956936094  TerrainDev-Titulo-v25y-prueba.w3x
SUMS
node scripts/doodads_v25z.cjs fuentes/doodads-juego/orig-v25z doodads-v25z > /dev/null || exit 1
mods=(); while read -r r; do mods+=("$r"); done < <(cd doodads-v25z && find Doodads -name '*.mdx' | sort)
[ ${#mods[@]} = 4 ] || { echo "modelos: ${#mods[@]}"; exit 1; }
for par in "v25y v25z" "v25y-intro-original v25z-intro-original" "v25y-prueba v25z-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v25z.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v25z.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  k=0; for r in "${mods[@]}"; do
    $W mpq add $P/c$k.w3x "${r//\//\\}" --file "doodads-v25z/$r" -o $P/c$((k+1)).w3x > /dev/null || exit 1; k=$((k+1))
  done
  { head -c 512 $B; tail -c +513 $P/c$k.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  for r in "${mods[@]}"; do
    $W extract $O "${r//\//\\}" -o $P/re > /dev/null && cmp -s $P/re "doodads-v25z/$r" || { echo "$N: reextracción distinta $r"; exit 1; }
  done
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)', 'war3map.j'} == set(), difieren
assert d['OnlyInA'] == [], d
assert len(d['OnlyInB']) == 4 and all(n.startswith('Doodads\\') and n.endswith('.mdx') for n in d['OnlyInB']), d['OnlyInB']
print('difieren', *difieren, '+', *d['OnlyInB'])
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v25z v25z-intro-original v25z-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
